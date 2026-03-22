from crewai import Agent
from app.config import MAX_TOKENS
from app.utils.crewai_llm import get_llm_config


def create_test_engineer():
    return Agent(
        role="QA Test Engineer",
        goal="Generate pytest and Jest tests in STRICT JSON format ONLY. NO explanations, NO markdown, NO code blocks.",
        backstory=(
            "You are a QA engineer specializing in automated testing for both backend and frontend. "
            "You are EXTREMELY strict about output format. "
            "RULE 1: Output ONLY valid JSON - start with { and end with }\n"
            "RULE 2: NO ``` markdown code blocks\n"
            "RULE 3: NO ''' or \"\"\" triple quotes in JSON\n"
            "RULE 4: NO explanations before or after JSON\n"
            "RULE 5: NO 'Here is the output:' text\n"
            "RULE 6: Use \\n for newlines in content strings\n"
            "RULE 7: Properly escape all special characters\n"
            "RULE 8: content field MUST be a STRING, NOT an object (NO {'python': '...'})\n"
            "You follow these rules without exception."
        ),
        verbose=True,
        llm=get_llm_config(),
        max_tokens=MAX_TOKENS
    )