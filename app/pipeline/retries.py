from app.pipeline.state import RunState


def can_retry(state: RunState, step_name: str, limit: int) -> bool:
    current = state.retry_counts.get(step_name, 0)
    return current < limit


def mark_retry(state: RunState, step_name: str) -> None:
    state.retry_counts[step_name] = state.retry_counts.get(step_name, 0) + 1
