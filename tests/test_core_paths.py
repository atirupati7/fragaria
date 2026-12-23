import asyncio
import json
import sqlite3
from unittest.mock import AsyncMock

import pytest
import yaml

from fragaria import FragariaCore


@pytest.fixture
def core(tmp_path):
    config = {
        "llm_provider": "openai",
        "openai_api_key": "test",
        "model_config": {"openai": {
            name: name for name in
            ("classify", "generate", "analyze", "combine", "evaluate", "adapt")
        }},
        "database": {"path": str(tmp_path / "paths.db")},
    }
    path = tmp_path / "config.yaml"
    path.write_text(yaml.safe_dump(config))
    instance = FragariaCore(str(path))
    yield instance
    instance.client.close()


@pytest.mark.parametrize("stored_count", [0, 1, 3])
@pytest.mark.parametrize("generated_count", [3, 5])
def test_reasoning_runs_three_paths_and_generates_only_missing_slots(
    core, monkeypatch, stored_count, generated_count
):
    with sqlite3.connect(core._get_db_path()) as connection:
        connection.executemany(
            "INSERT INTO cot_paths VALUES (?, ?, ?, ?)",
            [("test problem", f"stored-{i}", 7.0, 1)
             for i in range(stored_count)],
        )
    ran = []
    prompts = []

    async def fake_api(model, system_prompt, user_prompt):
        prompts.append((model, user_prompt))
        if model == "classify":
            return json.dumps({"problem_type": "test problem"})
        if model == "generate":
            # Model output can exceed the requested number of approaches.
            return json.dumps({"approaches": [
                {"method": f"new-{i}"} for i in range(generated_count)
            ]})
        if model == "adapt":
            path = user_prompt.split("Original approach: ", 1)[1]
            return path.split("\n\nCurrent problem:", 1)[0]
        if model == "combine":
            return json.dumps({"results": {
                method: f"answer-{method}" for method in ran
            }})
        if model == "evaluate":
            return json.dumps({method: 7.0 for method in ran})
        raise AssertionError(f"Unexpected model call: {model}")

    async def fake_run(session, text, path, problem_type, system_prompt):
        ran.append(path["method"])
        return {"method": path, "result": "test answer"}

    monkeypatch.setattr(core, "call_openai_api", fake_api)
    monkeypatch.setattr(core, "run_cot_path", fake_run)
    generate = AsyncMock(wraps=core.generate_cot_paths)
    monkeypatch.setattr(core, "generate_cot_paths", generate)

    result = asyncio.run(core.parallel_cot_reasoning("test input"))

    assert len(ran) == 3
    assert set(ran) == (
        {f"stored-{i}" for i in range(stored_count)}
        | {f"new-{i}" for i in range(3 - stored_count)}
    )
    assert result["problem_type"] == "test problem"
    assert set(result["all_results"]) == set(ran)
    if stored_count < 3:
        generate.assert_awaited_once_with("test input", "test problem", n=3 - stored_count)
        generation_prompts = [prompt for model, prompt in prompts if model == "generate"]
        assert len(generation_prompts) == 1
        assert f"list of {3 - stored_count} different" in generation_prompts[0]
    else:
        generate.assert_not_awaited()
    with sqlite3.connect(core._get_db_path()) as connection:
        rows = connection.execute("SELECT method, uses FROM cot_paths").fetchall()
    assert dict(rows) == {
        method: 2 if method.startswith("stored-") else 1 for method in ran
    }
