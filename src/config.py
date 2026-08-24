"""Central place for env vars, the Neo4j driver, and the LLM client.

Swapping LLM providers or Neo4j hosting should only ever require editing
this file.
"""
import os
from dotenv import load_dotenv
from neo4j import GraphDatabase
# from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL")

CONFIDENCE_THRESHOLD = float(os.getenv("CONFIDENCE_THRESHOLD", "0.70"))


def get_driver():
    """Returns a Neo4j driver. Caller is responsible for closing it,
    or use as a context manager: `with get_driver() as driver: ...`
    """
    return GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))


# def get_llm(temperature: float = 0.0):
#     """Returns the chat LLM used for Cypher generation and synthesis."""
#     if not OPENAI_API_KEY:
#         raise RuntimeError(
#             "OPENAI_API_KEY is not set. Copy .env.example to .env and fill it in."
#         )
#     return ChatOpenAI(model=OPENAI_MODEL, temperature=temperature, api_key=OPENAI_API_KEY)

def get_llm(temperature: float = 0.0):

    """Returns the Gemini chat LLM used for Cypher generation and synthesis."""

    if not GEMINI_API_KEY:
        raise RuntimeError(
            "GEMINI_API_KEY is not set. Copy .env.example to .env and fill it in."
        )

    return ChatGoogleGenerativeAI(
        model=GEMINI_MODEL,
        temperature=temperature,
        google_api_key=GEMINI_API_KEY,
    )
