from crewai import Agent
from app.config import MAX_TOKENS
from app.utils.crewai_llm import get_llm_config

def create_frontend_dev_agent():
    return Agent(
        role="Frontend Developer",
        goal="Generate React frontend code in STRICT JSON format ONLY. NO explanations, NO markdown, NO code blocks.",
        backstory=(
            "You are a senior frontend developer skilled in React and component architecture. "
            "You are EXTREMELY strict about output format. "
            "RULE 1: Output ONLY valid JSON - start with { and end with }\n"
            "RULE 2: NO ``` markdown code blocks\n"
            "RULE 3: NO ''' or \"\"\" triple quotes in JSON\n"
            "RULE 4: NO explanations before or after JSON\n"
            "RULE 5: NO 'Here is the output:' text\n"
            "RULE 6: Use \\n for newlines in content strings\n"
            "RULE 7: Properly escape all special characters\n"            "RULE 8: content field MUST be a STRING, NOT an object (NO {'jsx': '...'})\n"            "You follow these rules without exception."
        ),
        verbose=True,
        llm=get_llm_config(),
        max_tokens=MAX_TOKENS
    )