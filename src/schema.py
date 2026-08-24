"""The graph ontology, described in plain text so it can be injected
directly into the LLM's Cypher-generation prompt.

Keep this in sync with scripts/setup_graph.py (constraints/indexes) and
src/ingestion.py (the actual MERGE statements).
"""

GRAPH_SCHEMA = """
Nodes:
- Employee {id: STRING, name: STRING, title: STRING, fte_available: FLOAT}
- Skill {name: STRING}
- Project {name: STRING}
- Department {name: STRING}

Relationships:
- (:Employee)-[:HAS_SKILL {level: INTEGER (1-5)}]->(:Skill)
- (:Employee)-[:WORKED_ON {rating: INTEGER (1-5)}]->(:Project)
- (:Project)-[:REQUIRES]->(:Skill)
- (:Employee)-[:BELONGS_TO]->(:Department)
"""
