"""Unit tests for the agent pipeline using mocked Neo4j driver + LLM,
so tests run without a live database or API key.
"""
import sys
import os
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.agent import run_hr_graph_agent, clean_llm_cypher


def make_mock_driver(records):
    """Builds a mock driver whose session().run() yields the given records."""
    mock_record_objs = [MagicMock(data=lambda r=r: r) for r in records]

    mock_session = MagicMock()
    mock_session.run.return_value = mock_record_objs
    mock_session.__enter__.return_value = mock_session
    mock_session.__exit__.return_value = False

    mock_driver = MagicMock()
    mock_driver.session.return_value = mock_session
    return mock_driver


class _FakeResponse:
    def __init__(self, content):
        self.content = content


class _FakeLLM:
    """A minimal stand-in for a chat LLM.

    `PROMPT | llm` (LCEL) coerces a plain callable into a `RunnableLambda`
    and invokes it via `__call__`, not `.invoke()` — so this needs to be a
    real callable rather than a MagicMock with `.invoke` mocked.
    """

    def __init__(self, responses):
        self._responses = iter(responses)

    def __call__(self, *_args, **_kwargs):
        return next(self._responses)


def make_mock_llm(cypher_text: str, final_text: str):
    """Returns a fake LLM that yields the Cypher-generation response on the
    first call and the synthesis/upskill response on the second call.
    """
    return _FakeLLM([_FakeResponse(cypher_text), _FakeResponse(final_text)])


def test_clean_llm_cypher_strips_markdown_fences():
    raw = "```cypher\nMATCH (n) RETURN n\n```"
    assert clean_llm_cypher(raw) == "MATCH (n) RETURN n"


def test_high_confidence_path_returns_recommendation():
    driver = make_mock_driver([{"name": "Alice Chen", "match_score": 0.92}])
    llm = make_mock_llm(
        cypher_text="MATCH (e:Employee) RETURN e.name AS name, 0.92 AS match_score",
        final_text="Recommended team: Alice Chen.",
    )

    result = run_hr_graph_agent(
        driver=driver,
        llm=llm,
        user_query="Need a churn model built",
        required_skills=["Python", "Machine Learning"],
        dept_name="Analytics",
        confidence_threshold=0.70,
        verbose=False,
    )

    assert "Recommended team" in result


def test_low_confidence_path_returns_upskilling_plan():
    driver = make_mock_driver([{"name": "Hassan Ali", "match_score": 0.30}])
    llm = make_mock_llm(
        cypher_text="MATCH (e:Employee) RETURN e.name AS name, 0.30 AS match_score",
        final_text="Upskilling plan: train Hassan Ali on Machine Learning.",
    )

    result = run_hr_graph_agent(
        driver=driver,
        llm=llm,
        user_query="Need a churn model built",
        required_skills=["Python", "Machine Learning"],
        dept_name="Analytics",
        confidence_threshold=0.70,
        verbose=False,
    )

    assert "Upskilling plan" in result


def test_empty_result_set_triggers_upskilling_mode():
    driver = make_mock_driver([])
    llm = make_mock_llm(
        cypher_text="MATCH (e:Employee) WHERE false RETURN e",
        final_text="Upskilling plan: no direct matches found.",
    )

    result = run_hr_graph_agent(
        driver=driver,
        llm=llm,
        user_query="Need a niche skill nobody has",
        required_skills=["Quantum Computing"],
        dept_name="Engineering",
        verbose=False,
    )

    assert "Upskilling plan" in result
