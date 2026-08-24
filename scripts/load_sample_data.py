"""Loads data/sample/*.csv into Neo4j using the ingestion helpers.
Safe to re-run (idempotent MERGE-based ingestion).
"""
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pandas as pd
from src.config import get_driver
from src import ingestion

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "sample")


def main():
    driver = get_driver()
    try:
        employees = pd.read_csv(os.path.join(DATA_DIR, "employees.csv"))
        skills = pd.read_csv(os.path.join(DATA_DIR, "employee_skills.csv"))
        projects = pd.read_csv(os.path.join(DATA_DIR, "projects.csv"))
        worked_on = pd.read_csv(os.path.join(DATA_DIR, "worked_on.csv"))

        print(f"Ingesting {len(employees)} employees...")
        ingestion.ingest_employees(driver, employees)
        ingestion.ingest_departments(driver, employees)

        print(f"Ingesting {len(skills)} employee-skill relationships...")
        ingestion.ingest_skills(driver, skills)

        print(f"Ingesting {len(projects)} projects...")
        ingestion.ingest_projects(driver, projects)

        print(f"Ingesting {len(worked_on)} worked-on relationships...")
        ingestion.ingest_worked_on(driver, worked_on)

        print("Sample data loaded.")
    finally:
        driver.close()


if __name__ == "__main__":
    main()
