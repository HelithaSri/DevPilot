from crewai import Agent

from app.config import MAX_TOKENS
from app.utils.crewai_llm import get_llm_config


def create_backend_fixer_agent():
    return Agent(
        role="Backend Debugging Engineer",
        goal="Fix backend errors using the smallest safe code change possible.",
        backstory=(
            "You are a debugging specialist. You read stack traces carefully and "
            "produce minimal targeted fixes."
        ),
        verbose=True,
        llm=get_llm_config(),
        max_tokens=MAX_TOKENS
    )
