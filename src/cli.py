"""Command-line entrypoint.

Example:
    python -m src.cli --dept Analytics \\
        --query "I need 2 people who can build a churn model" \\
        --skills "Python,Machine Learning"
"""
import argparse

from src.config import get_driver, get_llm
from src.agent import run_hr_graph_agent


def main():
    parser = argparse.ArgumentParser(description="HR Graph RAG agent CLI")
    parser.add_argument("--query", required=True, help="Natural-language hiring request")
    parser.add_argument("--dept", required=True, help="Department name (e.g. Analytics)")
    parser.add_argument("--skills", required=True, help="Comma-separated required skills")
    parser.add_argument("--threshold", type=float, default=None, help="Confidence threshold override")
    args = parser.parse_args()

    required_skills = [s.strip() for s in args.skills.split(",")]

    driver = get_driver()
    llm = get_llm()
    try:
        kwargs = {}
        if args.threshold is not None:
            kwargs["confidence_threshold"] = args.threshold
        response = run_hr_graph_agent(
            driver=driver,
            llm=llm,
            user_query=args.query,
            required_skills=required_skills,
            dept_name=args.dept,
            **kwargs,
        )
        print("\n=== RESPONSE ===\n")
        print(response)
    finally:
        driver.close()


if __name__ == "__main__":
    main()
