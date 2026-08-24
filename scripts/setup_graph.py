"""Creates uniqueness constraints (which also create backing indexes) for
the HR talent graph. Safe to re-run.
"""
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.config import get_driver

CONSTRAINTS = [
    "CREATE CONSTRAINT employee_id IF NOT EXISTS FOR (e:Employee) REQUIRE e.id IS UNIQUE",
    "CREATE CONSTRAINT skill_name IF NOT EXISTS FOR (s:Skill) REQUIRE s.name IS UNIQUE",
    "CREATE CONSTRAINT project_name IF NOT EXISTS FOR (p:Project) REQUIRE p.name IS UNIQUE",
    "CREATE CONSTRAINT department_name IF NOT EXISTS FOR (d:Department) REQUIRE d.name IS UNIQUE",
]


def main():
    driver = get_driver()
    try:
        with driver.session() as session:
            for stmt in CONSTRAINTS:
                print(f"Running: {stmt}")
                session.run(stmt)
        print("Graph constraints ready.")
    finally:
        driver.close()


if __name__ == "__main__":
    main()
