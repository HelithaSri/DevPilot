import os
from openai import OpenAI
import anthropic

from app.config import MAX_TOKENS, MODEL_PROVIDER, MODEL_NAME


def call_llm(prompt: str) -> str:
    """
    Unified LLM caller.
    Supports OpenRouter (free) and Anthropic (paid).
    """

    if MODEL_PROVIDER == "openrouter":
        client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=os.getenv("OPENROUTER_API_KEY"),
        )

        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=MAX_TOKENS,
        )

        return response.choices[0].message.content

    elif MODEL_PROVIDER == "anthropic":
        client = anthropic.Anthropic(
            api_key=os.getenv("ANTHROPIC_API_KEY")
        )

        response = client.messages.create(
            model=MODEL_NAME,
            max_tokens=2000,
            messages=[
                {"role": "user", "content": prompt}
            ],
        )

        return response.content[0].text

    else:
        raise ValueError(f"Unsupported MODEL_PROVIDER: {MODEL_PROVIDER}")