from crewai import Task, Crew
from app.pipeline.state import RunState
from app.pipeline.events import log_event, set_status, set_step
from app.pipeline.gates import validate_requirements
from app.storage.cost_tracker import update_costs
from app.storage.run_store import save_run_state

from app.agents.planner import create_planner_agent
from app.agents.requirements import create_requirements_agent
from app.agents.architect import create_architect_agent


def run_v2_flow(state: RunState) -> RunState:
    set_status(state, "running")

    planner = create_planner_agent()
    requirements_agent = create_requirements_agent()
    architect = create_architect_agent()

    set_step(state, "planning")
    planning_task = Task(
        description=(
            f"Project name: {state.project_name}\n"
            f"Description: {state.description}\n"
            f"Frontend: {state.frontend_stack}\n"
            f"Backend: {state.backend_stack}\n\n"
            "Create a project plan with:\n"
            "1. Scope\n"
            "2. Main features\n"
            "3. Risks\n"
            "4. Milestones\n"
            "5. Recommended folder structure\n"
        ),
        expected_output="A markdown project plan.",
        agent=planner
    )

    set_step(state, "requirements")
    requirements_task = Task(
        description=(
            f"Write software requirements for this project.\n\n"
            f"Project name: {state.project_name}\n"
            f"Description: {state.description}\n"
            f"Frontend: {state.frontend_stack}\n"
            f"Backend: {state.backend_stack}\n\n"
            "The output MUST include these sections:\n"
            "- Overview\n"
            "- Features\n"
            "- API\n"
            "- Data Model\n"
            "- Validation\n"
            "- Edge Cases\n"
        ),
        expected_output="A structured markdown requirements document.",
        agent=requirements_agent,
        context=[planning_task]
    )

    set_step(state, "architecture")
    architecture_task = Task(
        description=(
            "Review the requirements and create a technical architecture document "
            "covering modules, APIs, responsibilities, and technical constraints."
        ),
        expected_output="A markdown architecture document.",
        agent=architect,
        context=[requirements_task]
    )

    if state.status == "completed_phase_1":
        print("[PHASE 2] Code generation started...")
        from app.pipeline.phase2 import run_phase_2
        state = run_phase_2(state)

    crew = Crew(
    agents=[planner, requirements_agent, architect],
    tasks=[planning_task, requirements_task, architecture_task],
    verbose=True
)

    result = crew.kickoff()
    esult_text = str(result)

    state.requirements_markdown = str(requirements_task.output) if requirements_task.output else ""
    state.architecture_markdown = str(architecture_task.output) if architecture_task.output else ""

    if not state.requirements_markdown:
        state.requirements_markdown = result_text

    ok, reason = validate_requirements(state.requirements_markdown)

    if not ok:
        state.errors.append(reason)
        log_event(state, f"Requirements gate failed: {reason}")
        set_status(state, "failed")
    else:
        log_event(state, "Requirements gate passed.")
        set_status(state, "completed_phase_1")

        # ✅ NOW CALL PHASE 2 HERE
        print("[PHASE 2] Code generation started...")
        from app.pipeline.phase2 import run_phase_2
        state = run_phase_2(state)

    update_costs(state)
    save_run_state(state)

    return state