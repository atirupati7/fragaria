from pathlib import Path
import tomllib

import fragaria


def test_package_version_matches_project_metadata():
    project = Path(__file__).resolve().parents[1] / "pyproject.toml"
    metadata = tomllib.loads(project.read_text(encoding="utf-8"))
    assert fragaria.__version__ == metadata["tool"]["poetry"]["version"]
