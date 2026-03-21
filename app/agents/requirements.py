from crewai import Agent

from app.config import MAX_TOKENS
from app.utils.crewai_llm import get_llm_config


def create_requirements_agent():
    return Agent(
        role="Requirements Writer",
        goal="Write clear software requirements for developers and QA.",
        backstory=(
            "You are a product analyst who writes structured technical requirements "
            "for software projects."
        ),
        verbose=True,
        llm=get_llm_config(),
        max_tokens=MAX_TOKENS
    )
