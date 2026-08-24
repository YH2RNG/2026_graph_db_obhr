"""Pandas DataFrame -> Neo4j ingestion using idempotent UNWIND + MERGE.

Re-running any of these functions is safe: MERGE means existing
nodes/relationships are matched rather than duplicated.
"""
import pandas as pd

QUERY_EMPLOYEES = """
UNWIND $batch AS row
MERGE (e:Employee {id: row.emp_id})
ON CREATE SET e.name = row.name,
              e.title = row.title,
              e.fte_available = toFloat(row.fte_available)
ON MATCH SET  e.name = row.name,
              e.title = row.title,
              e.fte_available = toFloat(row.fte_available)
"""

QUERY_SKILLS = """
UNWIND $batch AS row
MATCH (e:Employee {id: row.emp_id})
MERGE (s:Skill {name: row.skill_name})
MERGE (e)-[r:HAS_SKILL]->(s)
ON CREATE SET r.level = toInteger(row.proficiency)
ON MATCH SET  r.level = toInteger(row.proficiency)
"""

QUERY_DEPARTMENTS = """
UNWIND $batch AS row
MATCH (e:Employee {id: row.emp_id})
MERGE (d:Department {name: row.department})
MERGE (e)-[:BELONGS_TO]->(d)
"""

QUERY_PROJECTS = """
UNWIND $batch AS row
MERGE (p:Project {name: row.project_name})
WITH p, row
UNWIND row.required_skills AS skill_name
MERGE (s:Skill {name: skill_name})
MERGE (p)-[:REQUIRES]->(s)
"""

QUERY_WORKED_ON = """
UNWIND $batch AS row
MATCH (e:Employee {id: row.emp_id})
MATCH (p:Project {name: row.project_name})
MERGE (e)-[r:WORKED_ON]->(p)
ON CREATE SET r.rating = toInteger(row.rating)
ON MATCH SET  r.rating = toInteger(row.rating)
"""


def _run(driver, cypher_query: str, dataframe: pd.DataFrame):
    records = dataframe.to_dict(orient="records")
    with driver.session() as session:
        session.run(cypher_query, {"batch": records})


def ingest_employees(driver, df: pd.DataFrame):
    _run(driver, QUERY_EMPLOYEES, df)


def ingest_skills(driver, df: pd.DataFrame):
    _run(driver, QUERY_SKILLS, df)


def ingest_departments(driver, df: pd.DataFrame):
    _run(driver, QUERY_DEPARTMENTS, df)


def ingest_projects(driver, df: pd.DataFrame):
    """`df` must have a `required_skills` column of lists (or comma-separated
    strings, which will be split automatically).
    """
    df = df.copy()
    if df["required_skills"].apply(lambda v: isinstance(v, str)).any():
        df["required_skills"] = df["required_skills"].apply(
            lambda v: [s.strip() for s in v.split(",")] if isinstance(v, str) else v
        )
    _run(driver, QUERY_PROJECTS, df)


def ingest_worked_on(driver, df: pd.DataFrame):
    _run(driver, QUERY_WORKED_ON, df)
