import yaml
import sys
from pathlib import Path

from app.pipeline.state import RunState
from app.pipeline.flow import run_v2_flow


def load_project_config(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def main():
    if len(sys.argv) < 2:
        print("Usage: python run.py projects/demo-flask.yaml")
        sys.exit(1)

    config_path = sys.argv[1]
    if not Path(config_path).exists():
        print(f"Config file not found: {config_path}")
        sys.exit(1)

    config = load_project_config(config_path)

    state = RunState(
        project_name=config["project_name"],
        description=config["description"],
        frontend_stack=config["frontend"]["stack"],
        backend_stack=config["backend"]["stack"]
    )

    final_state = run_v2_flow(state)

    print("\n=== FINAL STATUS ===")
    print(final_state.status)
    print(f"Run ID: {final_state.run_id}")
    print(f"Errors: {final_state.errors}")


if __name__ == "__main__":
    main()