"""
Skills interface tests (Task 3.1 – TDD).

These tests define the Python-level interface contract for the three core
Chimera skills, based on:

- `skills/README.md` JSON schemas
- `specs/technical.md` data models and API contracts

IMPORTANT:
- Tests MUST fail initially because the skill modules do not exist yet.
- No application logic is implemented; we only describe the expected shape.
"""

import importlib
import inspect

import pytest


SKILL_MODULES = [
    "skills.skill_fetch_trends",
    "skills.skill_generate_video",
    "skills.skill_publish_content",
]


@pytest.mark.parametrize("module_name", SKILL_MODULES)
def test_skill_module_exists(module_name: str) -> None:
    """
    Each core skill MUST exist as a Python module under `skills.`.

    This import is expected to fail for now, making the tests red until
    the corresponding skill modules are created.
    """

    importlib.import_module(module_name)


@pytest.mark.skip(reason="Interface contract test – enable once skill modules exist")
@pytest.mark.parametrize("module_name", SKILL_MODULES)
def test_skill_run_accepts_dict_and_returns_dict(module_name: str) -> None:
    """
    Once implemented, each skill module MUST expose a `run` callable that:

    - Accepts a single positional argument: a structured `dict` payload
      (matching the skill's input JSON schema).
    - Returns a `dict` result (matching the skill's output JSON schema).

    This test encodes the shared Python-level interface across all skills.
    """

    mod = importlib.import_module(module_name)
    run = getattr(mod, "run")

    assert callable(run)

    sig = inspect.signature(run)
    # Expect exactly one required positional parameter (the input payload dict).
    params = list(sig.parameters.values())
    assert len(params) == 1
    assert params[0].kind in (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)

    sample_input: dict = {}  # Type-shape only; concrete fields are covered by contract-specific tests.
    result = run(sample_input)

    assert isinstance(result, dict)

