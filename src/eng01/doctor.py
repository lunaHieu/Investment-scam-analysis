"""Print local readiness without exposing passwords or claiming model readiness."""

import json

from eng01.infrastructure.postgres import check_database
from eng01.infrastructure.config import Settings


def main():
    print(json.dumps({"database": check_database(Settings()), "model_ready": False,
                     "rule_detectors_ready": False, "llm_enabled": False}, indent=2))


if __name__ == "__main__":
    main()
