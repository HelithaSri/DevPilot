from pathlib import Path
from app.pipeline.state import RunState
from app.utils.files import ensure_dir, write_json


def save_run_state(state: RunState) -> None:
    run_dir = ensure_dir(f"outputs/{state.project_name}/{state.run_id}")
    write_json(str(run_dir / "run_state.json"), state.model_dump())
