from langchain_core.prompts import PromptTemplate

DEPT_CYPHER_PROMPT = PromptTemplate(
    input_variables=["schema", "question", "dept_name", "dept_rules"],
    template="""
You are an expert Cypher developer for the {dept_name} department talent graph.

Department Rules:
{dept_rules}

Graph Schema:
{schema}

User Request: {question}

Generate a raw Cypher query reflecting BOTH the request AND department rules.
Return ONLY raw Cypher - no markdown blocks, no triple backticks.

Cypher Query:
""",
)

UPSKILL_PROMPT = PromptTemplate(
    input_variables=["question", "required_skills", "candidates", "department"],
    template="""
You are an Agentic HR Business Partner for the {department} department.

SITUATION: No single employee fully satisfies all required project skills at the required proficiency.

User Request: {question}
Target Required Skills: {required_skills}
Closest Candidates Identified: {candidates}

Your Task:
1. Identify the top 2-3 "nearest match" candidates who have partial skill coverage and available FTE.
2. Perform a precise Skill Gap Analysis: Detail missing or underdeveloped skills for each candidate.
3. Formulate an actionable Upskilling & Training Plan to bridge these exact gaps quickly.

Response:
""",
)

SYNTHESIS_PROMPT = PromptTemplate(
    input_variables=["question", "context", "department"],
    template="""
You are an AI HR Business Partner assistant for the {department} department.

User Request: {question}
Graph Data Retrieved: {context}

Provide a structured recommendation report covering:
1. Recommended Task Force Team (names, roles, available FTE capacity, matched skills).
2. Justification for why this combination satisfies the project requirements.
3. Any risks or capacity constraints.

Response:
""",
)
