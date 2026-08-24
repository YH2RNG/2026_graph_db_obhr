"""Department-specific business rules injected into the Cypher-generation
prompt. Add a new department by adding one entry here — no other code
changes required.
"""

DEPARTMENT_RULES = {
    "Analytics": """
    Department Rules for Analytics:
    - Weight 'HAS_SKILL.level' significantly higher (80% weight on technical level).
    - Favor employees who have worked on past projects with a rating >= 4.
    - Minimum capacity required is 0.3 FTE.
    """,
    "Underwriting": """
    Department Rules for Underwriting:
    - Domain experience in 'Underwriting Domain' or 'Claims' is MANDATORY.
    - Capacity is strictly enforced: fte_available MUST be >= 0.5.
    - Prioritize candidates with cross-functional experience.
    """,
    "Engineering": """
    Department Rules for Engineering:
    - Favor breadth of skills (candidates with >= 3 matching tech stack skills).
    - Match skills dynamically using case-insensitive search.
    """,
}

DEFAULT_RULES = "Default Rules: Match skills by level and FTE capacity."


def get_rules(department: str) -> str:
    return DEPARTMENT_RULES.get(department, DEFAULT_RULES)
