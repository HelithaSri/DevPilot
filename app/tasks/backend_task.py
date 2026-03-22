from crewai import Task

backend_task = Task(
    description="""
Generate a complete Flask backend for the todo app.

Requirements:
- Use Flask
- Use SQLite
- Use SQLAlchemy ORM
- Include:
    - app.py
    - models.py
    - routes.py
    - requirements.txt

Return output in this EXACT JSON format:

{
  "files": [
    {"path": "app.py", "content": "..."},
    {"path": "models.py", "content": "..."}
  ]
}
""",
    expected_output="Valid JSON with file paths and contents"
)