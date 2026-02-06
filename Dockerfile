# Project Chimera – development and test image (Task 3.2).
# Encapsulates uv-based Python environment; runs failing tests by design.
# No secrets; no application logic beyond dependency install and test run.

FROM python:3.11-slim

WORKDIR /app

# Install uv (official install script).
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl ca-certificates \
    && curl -LsSf https://astral.sh/uv/install.sh | sh \
    && apt-get purge -y curl \
    && apt-get autoremove -y \
    && rm -rf /var/lib/apt/lists/*
ENV PATH="/root/.local/bin:${PATH}"

# Pin Python to match .python-version; install project + dev deps (no lockfile required).
COPY .python-version pyproject.toml ./
RUN uv sync --no-install-project

# Copy full tree so tests and specs are available.
COPY . .

# Ensure project root is importable (skills, tests) without installing the package.
ENV PYTHONPATH=/app

# Default: run tests (expected to fail until skills are implemented).
CMD ["uv", "run", "pytest", "tests/", "-v"]
