from app.config import MODEL_NAME, OPENAI_API_BASE


def get_llm_config():
    # return {
    #     "model": MODEL_NAME,
    #     "base_url": OPENAI_API_BASE,
    #     "api_key": None  # pulled from env (OPENAI_API_KEY)
    # }
    return MODEL_NAME