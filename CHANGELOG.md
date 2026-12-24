# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed

- The chat endpoint accepts `fragaria-dev`, lists models at `/v1/models`, and returns the answer text in `message.content` (#11).
- `fragaria.__version__` matches the published version; removed the stale in-package `setup.py` (#12).
- A new problem type now runs 3 reasoning paths instead of 9 (#7).

## [0.1.2] - 2025-08-28

### Changed

- The Python package and import name are now `fragaria` (previously misspelt `fargaria`); this is the first version published to PyPI as `fragaria`.

## [0.1.1] - 2025-08-28

### Changed

- `config.yaml` is looked up in the package directory first, then in the current working directory.
- `FragariaCore` and `analyze_problem` are exported from the package.

### Fixed

- Clear errors when the configuration file is missing or an LLM provider's API key is still the placeholder; the API server starts and returns HTTP 500 instead of crashing at import.

## [0.1.0] - 2025-08-28

### Added

- Chain of Thought reasoning with OpenAI, Groq and Together.ai as LLM providers.
- Reinforcement-learning (multi-armed bandit) selection of reasoning strategies, with SQLite-based scoring.
- FastAPI web service with OpenAPI docs and CORS support.
- Command-line interface and Python library API.
- YAML configuration for providers and RL parameters.

[Unreleased]: https://github.com/sarkar-dipankar/fragaria/compare/0.1.2...HEAD
[0.1.2]: https://github.com/sarkar-dipankar/fragaria/compare/0.1.1...0.1.2
[0.1.1]: https://github.com/sarkar-dipankar/fragaria/compare/0.1.0...0.1.1
[0.1.0]: https://github.com/sarkar-dipankar/fragaria/releases/tag/0.1.0
