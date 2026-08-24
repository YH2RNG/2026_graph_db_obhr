# HR Graph RAG — Agentic Task Force Assembly & Skill Gap Analysis

An agentic Graph RAG system that lets hiring managers describe a project in
plain English and get back either:

1. A **recommended task force** (names, roles, FTE capacity, matched skills), or
2. If no one is a strong enough match, an **upskilling plan** — nearest-match
   candidates plus the specific skill gaps and training needed to close them.

It's built on **Neo4j** (talent graph), an **LLM Cypher-generation layer**
that's aware of department-specific business rules, and a confidence-threshold
router that decides between "recommend now" and "recommend + upskill."

```
Hiring Manager Prompt
        │
        ▼
Department Rule Injection (Analytics / Underwriting / Engineering / ...)
        │
        ▼
LLM → Cypher translation
        │
        ▼
Neo4j execution + match scoring
        │
   ┌────┴────┐
 score>=τ   score<τ
   │            │
Team Rec   Upskilling Plan
```

## Repo layout

```
hr-graph-rag/
├── src/
│   ├── config.py            # env vars, Neo4j + LLM client setup
│   ├── schema.py             # graph ontology as a Python constant
│   ├── department_rules.py   # per-department business rules
│   ├── prompts.py            # LangChain PromptTemplates
│   ├── ingestion.py           # Pandas → Neo4j UNWIND+MERGE loaders
│   ├── agent.py               # the agentic pipeline (run_hr_graph_agent)
│   └── cli.py                 # `python -m src.cli` entrypoint
├── scripts/
│   ├── setup_graph.py         # creates constraints/indexes
│   └── load_sample_data.py    # loads data/sample/*.csv into Neo4j
├── data/sample/               # tiny synthetic dataset to try things out
├── tests/
│   └── test_agent.py          # unit tests with a mocked driver/LLM
├── docker-compose.yml         # local Neo4j instance
├── requirements.txt
├── .env.example
└── .gitignore
```

## Quickstart

```bash
git clone https://github.com/<you>/hr-graph-rag.git
cd hr-graph-rag
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env          # then fill in NEO4J_PASSWORD, OPENAI_API_KEY

docker compose up -d          # starts Neo4j on bolt://localhost:7687

python scripts/setup_graph.py         # constraints + indexes
python scripts/load_sample_data.py    # loads sample employees/skills/projects

python -m src.cli --dept Analytics --query "I need 2 people who can build a churn model" --skills "Python,Machine Learning"
```

## Design notes

- **Idempotent ingestion**: all loaders use `UNWIND $batch AS row MERGE (...)`
  so re-running a load is safe and doesn't duplicate nodes/edges.
- **Department routing**: business rules (weighting, mandatory domains, FTE
  floors) live in `department_rules.py` as plain strings injected into the
  Cypher-generation prompt — add a new department by adding one dict entry.
- **Confidence threshold**: `run_hr_graph_agent(..., confidence_threshold=0.70)`
  controls when the agent falls back to upskilling mode instead of returning
  a weak recommendation.
- **Swap the LLM**: `src/config.py` is the only place the model is
  instantiated — change it to Anthropic, Azure OpenAI, etc. without touching
  the pipeline logic.

## Roadmap ideas (good first issues)

- [ ] Replace hand-rolled match scoring with a proper composite scoring
      Cypher function (`apoc.coll.sum`-based weighted score).
- [ ] Add a lightweight FastAPI wrapper around `run_hr_graph_agent`.
- [ ] Add Cypher query validation/sandboxing before execution (LLM-generated
      Cypher should never run with write privileges).
- [ ] Streamlit or React front-end for hiring managers.
- [ ] Swap Neo4j for Memgraph via the same Bolt driver to compare latency.

## License

MIT — see `LICENSE`.
