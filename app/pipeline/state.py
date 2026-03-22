from pydantic import BaseModel, Field
from typing import Dict, List, Optional
from datetime import datetime
import uuid


class RunState(BaseModel):
    run_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())

    project_name: str
    description: str
    frontend_stack: str
    backend_stack: str

    status: str = "initialized"
    current_step: str = "start"

    requirements_markdown: str = ""
    architecture_markdown: str = ""

    backend_code_summary: str = ""
    qa_test_summary: str = ""

    # ✅ ADD THESE ↓↓↓
    code_output: str = ""  # raw LLM output (for debugging)
    files_generated: int = 0  # number of files written

    backend_output_dir: str = ""
    frontend_output_dir: str = ""
    tests_output_dir: str = ""

    backend_build_ok: bool = False
    tests_ok: bool = False

    retry_counts: Dict[str, int] = Field(default_factory=dict)
    errors: List[str] = Field(default_factory=list)
    logs: List[str] = Field(default_factory=list)

    input_tokens: int = 0
    output_tokens: int = 0
    total_cost_usd: float = 0.0

    artifacts: Dict[str, str] = Field(default_factory=dict)