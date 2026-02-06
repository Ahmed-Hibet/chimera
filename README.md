# Chimera

Autonomous influencer infrastructure (spec-driven, MCP-only integrations).

## Python environment (uv)

This repo uses `uv` for fast, reproducible Python environments.

### Prereqs

- Install `uv`: see the official installer at `https://docs.astral.sh/uv/`
- Windows PowerShell recommended

### Setup (Windows)

From the repo root:

```powershell
uv python install 3.11
uv venv --python 3.11
uv sync
```

Notes:

- Python is pinned via `.python-version`.
- `uv sync` installs project + dev dependencies from `pyproject.toml`.
- Commit `uv.lock` after your first successful `uv lock`/`uv sync` so installs are reproducible.

### Common commands

```powershell
# Run tests
uv run pytest

# Lint + format
uv run ruff check .
uv run ruff format .

# Type-check
uv run mypy .
```

### Updating dependencies

```powershell
# Add a runtime dependency
uv add <package>

# Add a dev dependency
uv add --dev <package>

# Update the lockfile
uv lock
```
