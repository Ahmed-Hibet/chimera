# Project Chimera – automation (Task 3.2).
# Requires: uv (local), Docker (for test target). No hardcoded secrets.

.PHONY: setup test spec-check

# Install dependencies (uv). Use from repo root.
setup:
	uv sync

# Build image and run failing tests inside Docker. Tests are expected to fail.
test:
	docker build -t chimera:dev .
	docker run --rm chimera:dev

# Verify that code/structure aligns with specs (required spec files and layout).
spec-check:
	uv run python scripts/spec_check.py
