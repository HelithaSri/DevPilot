from datetime import datetime
from app.pipeline.state import RunState


def log_event(state: RunState, message: str) -> None:
    timestamp = datetime.utcnow().isoformat()
    line = f"[{timestamp}] {message}"
    state.logs.append(line)
    print(line)


def set_step(state: RunState, step: str) -> None:
    state.current_step = step
    log_event(state, f"STEP -> {step}")


def set_status(state: RunState, status: str) -> None:
    state.status = status
    log_event(state, f"STATUS -> {status}")
