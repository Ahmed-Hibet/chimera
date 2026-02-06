"""
Tests for the Trend Fetcher contract (Task 3.1 – TDD).

These tests encode the executable intent of the trend fetcher without
providing any implementation. They MUST fail initially because the
`skills.skill_fetch_trends` module does not yet exist.

Contract source of truth:
- specs/technical.md (PostgreSQL `trends` table and overall data model)
- skills/README.md (`skill_fetch_trends` input/output JSON schemas)
"""

import importlib

import pytest


def test_trend_fetcher_module_exists() -> None:
    """
    The trend fetcher skill MUST exist as a module at `skills.skill_fetch_trends`.

    This import will currently fail (module missing), which is expected until
    the skill is implemented.
    """

    importlib.import_module("skills.skill_fetch_trends")


@pytest.mark.skip(reason="Executable contract test – will run once skill exists")
def test_trend_fetcher_result_matches_contract() -> None:
    """
    Once the `skill_fetch_trends` implementation exists, its public entrypoint
    (assumed to be `run`) MUST:

    - Accept a structured input dict (matching the skill_fetch_trends input schema)
    - Return a dict with:
        - `trends`: list of trend objects matching the JSON schema
        - `metadata`: object with execution details

    This test is marked as skipped for now so that the initial failure signal
    comes from `test_trend_fetcher_module_exists`. When the module is created,
    this test should be un-skipped and allowed to fail until the implementation
    satisfies the schema.
    """

    skill_mod = importlib.import_module("skills.skill_fetch_trends")
    run = getattr(skill_mod, "run")

    # Minimal valid input shape according to skills/README.md
    sample_input = {
      "persona_id": "00000000-0000-0000-0000-000000000000",
      "topic_domain": "general",
    }

    result = run(sample_input)

    assert isinstance(result, dict)
    assert "trends" in result
    assert "metadata" in result

    trends = result["trends"]
    assert isinstance(trends, list)
    assert trends, "At least one trend should be returned for a happy-path query"

    trend = trends[0]
    # Core fields from the Trend data model / skill schema
    for key in [
        "trend_id",
        "topic",
        "description",
        "relevance_score",
        "source",
        "discovered_at",
    ]:
        assert key in trend

    assert isinstance(trend["trend_id"], str)
    assert isinstance(trend["topic"], str)
    assert isinstance(trend["description"], str)
    assert isinstance(trend["relevance_score"], (int, float))
    assert 0.0 <= trend["relevance_score"] <= 1.0
    assert isinstance(trend["source"], str)
    assert isinstance(trend["discovered_at"], str)

    # Engagement metrics structure
    assert "engagement_metrics" in trend
    engagement = trend["engagement_metrics"]
    assert isinstance(engagement, dict)

    for key in ["mentions", "growth_rate", "platform_breakdown"]:
        assert key in engagement

    # Metadata block from the skill schema
    metadata = result["metadata"]
    assert isinstance(metadata, dict)

    for key in ["execution_time_ms", "sources_queried", "total_candidates"]:
        assert key in metadata

    assert isinstance(metadata["execution_time_ms"], int)
    assert isinstance(metadata["sources_queried"], list)
    assert isinstance(metadata["total_candidates"], int)

