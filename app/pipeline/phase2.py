from crewai import Task, Crew
import json
import re

from app.utils.file_writer import write_file

from app.agents.backend_engineer import create_backend_dev_agent
from app.agents.frontend_engineer import create_frontend_dev_agent
from app.agents.test_engineer import create_test_engineer


# -------------------------
# Helper: Extract JSON safely (ROBUST)
# -------------------------
def extract_json(text: str):
    import json
    import re

    try:
        # Step 0: Remove markdown code blocks
        text = re.sub(r'```(?:json)?\s*\n?', '', text, flags=re.IGNORECASE)
        
        # Step 1: Find the JSON object by finding { and }
        start_idx = text.find('{')
        if start_idx == -1:
            raise ValueError("No JSON object found")
        
        # Step 2: Extract from { to the matching }
        brace_count = 0
        in_string = False
        escaped = False
        end_idx = start_idx
        
        for i in range(start_idx, len(text)):
            char = text[i]
            
            # Handle escape sequences
            if char == '\\' and in_string and not escaped:
                escaped = True
                continue
            
            # Handle string boundaries
            if char == '"' and not escaped:
                in_string = not in_string
            elif char == '{' and not in_string:
                brace_count += 1
            elif char == '}' and not in_string:
                brace_count -= 1
                if brace_count == 0:
                    end_idx = i + 1
                    break
            
            escaped = False
        
        json_text = text[start_idx:end_idx]
        
        # Step 3: Clean up malformed JSON by processing line by line
        # The issue: LLMs produce raw code strings with unescaped newlines and quotes
        # We need to identify the "content" fields and fix their escaping
        
        lines = json_text.split('\n')
        fixed_lines = []
        in_content = False
        content_lines = []
        
        for line in lines:
            # Check if this line starts a "content": " section
            if '"content": "' in line and not in_content:
                # This is the start of a content field
                in_content = True
                # Extract everything after "content": " 
                before_content = line[:line.find('"content": "') + len('"content": "')]
                after_content = line[line.find('"content": "') + len('"content": "'):]
                
                # Start collecting content
                if after_content.rstrip().endswith('"'):
                    # Single-line content field
                    fixed_lines.append(line)
                    in_content = False
                else:
                    content_lines = [before_content + after_content]
            elif in_content:
                # We're in a multi-line content field
                if '"}' in line or '"},' in line:
                    # This is the end of the content field
                    content_lines.append(line[:line.find('"}')])
                    
                    # Join all content lines and properly escape them
                    raw_content = '\n'.join(content_lines[1:] if len(content_lines) > 1 else content_lines)
                    
                    # Re-escape the content
                    escaped_content = raw_content.replace('\\', '\\\\')  # backslashes first
                    escaped_content = escaped_content.replace('"', '\\"')  # quotes
                    escaped_content = escaped_content.replace('\n', '\\n')  # newlines
                    
                    # Reconstruct the line
                    fixed_lines.append(content_lines[0].rstrip() + escaped_content + '"}')
                    if '"},' in line:
                        fixed_lines[-1] = fixed_lines[-1].rstrip('}') + '},'
                    
                    in_content = False
                    content_lines = []
                else:
                    # Append to content
                    content_lines.append(line)
            else:
                fixed_lines.append(line)
        
        json_text = '\n'.join(fixed_lines)
        
        # Step 4: Try to parse
        decoder = json.JSONDecoder()
        obj, _ = decoder.raw_decode(json_text)
        return obj

    except Exception as e:
        print("❌ JSON parse failed")
        print("---- RAW OUTPUT PREVIEW ----")
        if 'json_text' in locals():
            print(json_text[:2000])
        else:
            print(text[:2000])
        print("----------------------------")
        raise e

# -------------------------
# Save generated files
# -------------------------
def save_output(project_name, run_id, result):
    base_path = f"outputs/{project_name}/{run_id}"

    try:
        result_text = result.raw
        data = extract_json(result_text)

        # ✅ Support BOTH formats
        if isinstance(data, list):
            files = data
        else:
            files = data.get("files", [])

        saved_count = 0
        for file in files:
            try:
                # Clean up file content
                content = file.get("content", "")
                file_path = file.get("path", "unknown")
                
                # 🔴 CRITICAL: Handle nested content objects
                # If content is a dict/object (e.g., {"python": "...", "jsx": "..."})
                # extract the actual code string
                if isinstance(content, dict):
                    print(f"DEBUG: Content is dict for {file_path}, keys: {list(content.keys())}")
                    # Get first value (usually there's only one language key)
                    if content:
                        content = next(iter(content.values()))
                        print(f"DEBUG: Extracted string from dict, length: {len(content) if isinstance(content, str) else type(content)}")
                
                if isinstance(content, str):
                    # 🔴 CRITICAL FIX: Remove wrapped braces that agents add
                    # Pattern: content starts with { and ends with }
                    if content.strip().startswith('{') and content.strip().endswith('}'):
                        print(f"DEBUG: Detected brace-wrapped content in {file_path}")
                        # Try to parse as JSON object first - if it fails, it's code wrapped in braces
                        try:
                            import json as json_lib
                            json_obj = json_lib.loads(content)
                            # If we got here, it's actually valid JSON object - keep it
                            print(f"DEBUG: {file_path} is valid JSON object, keeping as-is")
                        except json.JSONDecodeError:
                            # Not valid JSON - it's code wrapped in braces, so strip them
                            print(f"DEBUG: {file_path} is code wrapped in braces, stripping...")
                            inner_content = content.strip()[1:-1].strip()  # Remove outer { }
                            # Also remove any trailing } that might be part of the wrapping
                            if inner_content.endswith('\n}'):
                                inner_content = inner_content[:-2].rstrip()
                            content = inner_content
                    
                    # Handle triple-quoted strings that somehow made it through
                    if '"""' in content:
                        # Extract content between triple quotes
                        match = re.search(r'"""(.*?)"""', content, re.DOTALL)
                        if match:
                            content = match.group(1).strip()
                    
                    # If content starts and ends with quotes and contains escaped content
                    if content.startswith('"') and content.endswith('"'):
                        try:
                            import json as json_lib
                            content = json_lib.loads(content)
                        except:
                            # If unescaping fails, remove outer quotes
                            content = content[1:-1]
                
                print(f"SAVE: {file_path} ({len(content) if isinstance(content, str) else '?'} bytes)")
                write_file(base_path, file_path, content)
                saved_count += 1
            except Exception as e:
                print(f"⚠️  Failed to save {file.get('path', 'unknown')}: {e}")
                import traceback
                traceback.print_exc()
                continue

        print(f"✅ Files saved to {base_path} ({saved_count} files)")
        return saved_count

    except Exception as e:
        print("❌ Error saving files:", e)
        import traceback
        traceback.print_exc()
        return 0


# -------------------------
# Phase 2 Execution
# -------------------------
def run_phase_2(state):
    project_name = state.project_name or "demo"

    # -------------------------
    # Create Agents
    # -------------------------
    backend_agent = create_backend_dev_agent()
    frontend_agent = create_frontend_dev_agent()
    test_agent = create_test_engineer()

    # -------------------------
    # Backend Task
    # -------------------------
    backend_task = Task(
        description=(
            f"Build backend API for project: {project_name}\n\n"
            f"Requirements:\n{state.requirements_markdown}\n\n"
            f"Architecture:\n{state.architecture_markdown}\n\n"
            "Generate production-ready Flask backend code with:\n"
            "- app.py\n"
            "- models.py\n"
            "- routes.py\n"
            "- requirements.txt\n\n"
            "🚨 CRITICAL - YOU MUST FOLLOW THESE RULES EXACTLY 🚨\n"
            "- Output MUST start with { and end with }\n"
            "- Do NOT write 'Here is...', 'The output is:', or any explanation text\n"
            "- Do NOT use markdown code blocks (```json or ```)\n"
            "- Do NOT use triple quotes (''' or \"\"\")\n"
            "- Do NOT add notes, warnings, or disclaimers\n"
            "- Output ONLY the raw JSON object\n"
            "- content field MUST be a plain STRING with \\n for newlines\n"
            "- Include COMPLETE, working Python code in content fields\n\n"
            "REQUIRED JSON STRUCTURE:\n"
            "{\n"
            '  "files": [\n'
            "    {\n"
            '      "path": "app.py",\n'
            '      "content": "import flask\\nfrom flask import Flask\\n...full code..."\n'
            "    },\n"
            "    {\n"
            '      "path": "models.py",\n'
            '      "content": "from flask_sqlalchemy import SQLAlchemy\\n...full code..."\n'
            "    },\n"
            "    ...\n"
            "  ]\n"
            "}"
        ),
        expected_output="Valid JSON object only - absolutely no explanation or prefix text",
        agent=backend_agent
    )

    # -------------------------
    # Frontend Task
    # -------------------------
    frontend_task = Task(
        description=(
            f"Build React frontend for project: {project_name}\n\n"
            f"Requirements:\n{state.requirements_markdown}\n\n"
            "Generate React app with:\n"
            "- App.jsx\n"
            "- components/TaskList.jsx\n"
            "- components/TaskForm.jsx\n"
            "- API integration\n\n"
            "🚨 CRITICAL - YOU MUST FOLLOW THESE RULES EXACTLY 🚨\n"
            "- Output MUST start with { and end with }\n"
            "- Do NOT write 'Here is...', 'The output is:', or any explanation text\n"
            "- Do NOT use markdown code blocks (```json or ```)\n"
            "- Do NOT use triple quotes (''' or \"\"\")\n"
            "- Do NOT add notes, warnings, or disclaimers\n"
            "- Output ONLY the raw JSON object\n"
            "- content field MUST be a plain STRING with \\n for newlines\n"
            "- Include COMPLETE, working React code in content fields\n\n"
            "REQUIRED JSON STRUCTURE:\n"
            "{\n"
            '  "files": [\n'
            "    {\n"
            '      "path": "src/App.jsx",\n'
            '      "content": "import React from \'react\'\\nimport TaskList from \'./components/TaskList\'\\n...full code..."\n'
            "    },\n"
            "    ...\n"
            "  ]\n"
            "}"
        ),
        expected_output="Valid JSON object only - absolutely no explanation or prefix text",
        agent=frontend_agent
    )

    # -------------------------
    # Test Task
    # -------------------------
    test_task = Task(
        description=(
            f"Write tests for project: {project_name}\n\n"
            f"Requirements:\n{state.requirements_markdown}\n\n"
            "Generate:\n"
            "- backend pytest tests (test_app.py)\n"
            "- frontend Jest tests (App.test.js)\n\n"
            "🚨 CRITICAL - YOU MUST FOLLOW THESE RULES EXACTLY 🚨\n"
            "- Output MUST start with { and end with }\n"
            "- Do NOT write 'Here is...', 'The output is:', or any explanation text\n"
            "- Do NOT use markdown code blocks (```json or ```)\n"
            "- Do NOT use triple quotes (''' or \"\"\")\n"
            "- Do NOT add notes, warnings, or disclaimers\n"
            "- Output ONLY the raw JSON object\n"
            "- content field MUST be a plain STRING with \\n for newlines\n"
            "- Include COMPLETE, working test code in content fields\n\n"
            "REQUIRED JSON STRUCTURE:\n"
            "{\n"
            '  "files": [\n'
            "    {\n"
            '      "path": "tests/test_app.py",\n'
            '      "content": "import pytest\\nfrom app import app\\n...full code..."\n'
            "    },\n"
            "    {\n"
            '      "path": "tests/App.test.js",\n'
            '      "content": "import React from \'react\'\\nimport { render } from \'@testing-library/react\'\\n...full code..."\n'
            "    }\n"
            "  ]\n"
            "}"
        ),
        expected_output="Valid JSON object only - absolutely no explanation or prefix text",
        agent=test_agent
    )

    # -------------------------
    # Run Crew
    # -------------------------
    crew = Crew(
        agents=[backend_agent, frontend_agent, test_agent],
        tasks=[backend_task, frontend_task, test_task],
        verbose=True
    )

    result = crew.kickoff()

    # -------------------------
    # Save Files
    # -------------------------
    file_count = save_output(project_name, state.run_id, result)

    # -------------------------
    # Update State
    # -------------------------
    state.files_generated = file_count
    state.backend_output_dir = f"outputs/{project_name}/{state.run_id}/backend"
    state.frontend_output_dir = f"outputs/{project_name}/{state.run_id}/frontend"
    state.tests_output_dir = f"outputs/{project_name}/{state.run_id}/tests"

    state.code_output = str(result)
    state.status = "completed_phase_2"

    return state