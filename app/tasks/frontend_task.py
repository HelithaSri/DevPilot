from crewai import Task

frontend_task = Task(
    description="""
Generate a React frontend for the todo app.

Include:
- App.jsx
- API integration
- Basic UI

Return JSON format:
{
  "files": [
    {"path": "frontend/src/App.jsx", "content": "..."}
  ]
}
""",
    expected_output="Valid JSON"
)