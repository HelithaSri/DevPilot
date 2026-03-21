from crewai import Agent

from app.config import MAX_TOKENS
from app.utils.crewai_llm import get_llm_config


def create_backend_dev_agent():
    return Agent(
        role="Backend Developer",
        goal="Generate backend application code that matches the requirements and architecture.",
        backstory=(
            "You are a senior backend developer who writes production-style APIs with "
            "clear routes, validation, and clean structure."
        ),
        verbose=True,
        llm=get_llm_config(),
        max_tokens=MAX_TOKENS
    )
