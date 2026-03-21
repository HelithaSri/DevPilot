from crewai import Agent

from app.config import MAX_TOKENS
from app.utils.crewai_llm import get_llm_config


def create_qa_agent():
    return Agent(
        role="QA Engineer",
        goal="Write useful test cases and test code for the generated backend.",
        backstory=(
            "You are a QA engineer focused on backend API testing, happy-path coverage, "
            "edge cases, and regression prevention."
        ),
        verbose=True,
        llm=get_llm_config(),
        max_tokens=MAX_TOKENS
    )
