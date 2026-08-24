"""The agentic HR Graph RAG pipeline: NL question -> Cypher -> Neo4j ->
confidence-threshold routing -> recommendation or upskilling plan.
"""
from src.schema import GRAPH_SCHEMA
from src.department_rules import get_rules
from src.prompts import DEPT_CYPHER_PROMPT, UPSKILL_PROMPT, SYNTHESIS_PROMPT
from src.config import CONFIDENCE_THRESHOLD


from typing import Optional

def execute_cypher(driver, query: str, params: Optional[dict] = None):
    with driver.session() as session:
        result = session.run(query, params or {})
        return [record.data() for record in result]


def clean_llm_cypher(raw_cypher: str) -> str:
    return raw_cypher.replace("```cypher", "").replace("```", "").strip()


def run_hr_graph_agent(
    driver,
    llm,
    user_query: str,
    required_skills: list,
    dept_name: str,
    confidence_threshold: float = CONFIDENCE_THRESHOLD,
    verbose: bool = True,
) -> str:
    """End-to-end Agentic Graph RAG pipeline.

    Args:
        driver: a live Neo4j driver (see src.config.get_driver).
        llm: a chat LLM (see src.config.get_llm).
        user_query: the hiring manager's natural-language request.
        required_skills: skills the project needs, used for the upskilling
            fallback prompt.
        dept_name: department key into src.department_rules.DEPARTMENT_RULES.
        confidence_threshold: match_score cutoff between "recommend" and
            "upskill" modes.
        verbose: print the generated Cypher and routing decision.

    Returns:
        The LLM's final natural-language response (recommendation or
        upskilling plan).
    """
    dept_rules = get_rules(dept_name)

    # Step 1: Translation Layer (LLM + Department Context -> Cypher)
    cypher_chain = DEPT_CYPHER_PROMPT | llm
    raw_cypher = cypher_chain.invoke(
        {
            "schema": GRAPH_SCHEMA,
            "question": user_query,
            "dept_name": dept_name,
            "dept_rules": dept_rules,
        }
    ).content.strip()

    clean_cypher = clean_llm_cypher(raw_cypher)
    if verbose:
        print(f"--- Generated Cypher ({dept_name}) ---\n{clean_cypher}\n" + "-" * 40)

    # Step 2: Query Graph Database
    try:
        candidates = execute_cypher(driver, clean_cypher)
    except Exception as e:
        return f"Error executing Cypher query: {e}"

    # Step 3: Confidence Evaluation & Branching
    top_score = candidates[0].get("match_score", 0.0) if candidates else 0.0

    if candidates and top_score >= confidence_threshold:
        if verbose:
            print(f"✅ High confidence ({top_score:.2f} >= {confidence_threshold}). Generating recommendation...")
        synthesis_chain = SYNTHESIS_PROMPT | llm
        return synthesis_chain.invoke(
            {"question": user_query, "context": str(candidates), "department": dept_name}
        ).content

    if verbose:
        print(f"⚠️ Low confidence ({top_score:.2f} < {confidence_threshold}). Triggering upskilling mode...")
    upskill_chain = UPSKILL_PROMPT | llm
    return upskill_chain.invoke(
        {
            "question": user_query,
            "required_skills": str(required_skills),
            "candidates": str(candidates[:3]),
            "department": dept_name,
        }
    ).content
