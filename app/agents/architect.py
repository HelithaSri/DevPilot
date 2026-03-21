from crewai import Agent

from app.config import MAX_TOKENS
from app.utils.crewai_llm import get_llm_config


def create_architect_agent():
    return Agent(
        role="Software Architect",
        goal="Review requirements and produce a clean technical architecture.",
        backstory=(
            "You are a backend and systems architect. You define APIs, structure, modules, "
            "and technical constraints."
        ),
        verbose=True,
        llm=get_llm_config(),
        max_tokens=MAX_TOKENS
    )
