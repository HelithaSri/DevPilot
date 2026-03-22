from crewai import Task

test_task = Task(
    description="""
Generate pytest tests for the Flask backend.

Return JSON:
{
  "files": [
    {"path": "test_app.py", "content": "..."}
  ]
}
""",
    expected_output="Valid JSON"
)