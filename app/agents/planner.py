from crewai import Agent

from app.config import MAX_TOKENS
from app.utils.crewai_llm import get_llm_config


def create_planner_agent():
    return Agent(
        role="Senior Technical Planner",
        goal="Break a software idea into a clear execution plan with scope, risks, and milestones.",
        backstory=(
            "You are an experienced software architect and delivery planner. "
            "You produce practical plans for web and backend projects."
        ),
        verbose=True,
        llm=get_llm_config(),
        max_tokens=MAX_TOKENS
    )
