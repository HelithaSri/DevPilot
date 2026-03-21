import os
from dotenv import load_dotenv

load_dotenv()

# 🔥 Provider switch (MAIN CHANGE)
MODEL_PROVIDER = os.getenv("MODEL_PROVIDER", "openrouter")
MODEL_NAME = os.getenv("MODEL_NAME", "mistralai/mistral-7b-instruct")

# 🔑 API Keys
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_API_BASE = os.getenv("OPENAI_API_BASE", "")

# 📁 Paths
OUTPUTS_DIR = "outputs"
PROJECTS_DIR = "projects"

# 🔁 Retry limits
MAX_REQUIREMENTS_RETRIES = 2
MAX_BACKEND_RETRIES = 3
MAX_QA_RETRIES = 2

MAX_TOKENS = 512