# JSON Parsing Fixes - DevPilot

## Problem
Agents were outputting JSON with surrounding markdown and explanatory text, causing JSON parsing to fail:

```
❌ Error: Extra data: line 27 column 1 (char 437)
```

Example of broken output:
```
Here is the final output:

```json
{
  "files": [...]
}
```

Note: The `...` in the `content` field represents...
```

## Root Causes
1. **Loose task instructions** - Agents were told to output JSON but not prevented from adding explanation
2. **Weak JSON extraction** - Parser didn't remove markdown code blocks (`\`\`\`json`)
3. **Agent personalities** - Agents' backstories didn't enforce strict output rules

## Fixes Applied

### 1. Enhanced JSON Extraction (`app/pipeline/phase2.py`)
- **Before**: Simple string search for `{`
- **After**: 
  - Strips markdown code blocks (`\`\`\`json`, `\`\`\``)
  - Uses `JSONDecoder.raw_decode()` to find complete JSON objects
  - Better error messages showing first 800 chars

```python
def extract_json(text: str):
    # Step 1: Remove markdown code blocks
    text = re.sub(r'```json\s*\n', '', text)
    text = re.sub(r'```\s*\n', '', text)
    text = re.sub(r'```', '', text)
    
    # Step 2: Find and parse JSON
    idx = text.find("{")
    text_from_brace = text[idx:]
    obj, end = decoder.raw_decode(text_from_brace)
    return obj
```

### 2. Stricter Task Descriptions (`app/pipeline/phase2.py`)
Each task now includes:
- **🚨 CRITICAL INSTRUCTIONS** section
- **Explicit rules** (5 clear rules)
- **Example JSON format** showing exact structure
- **Expected output** states "Valid JSON only - no markdown, no explanation"

Example:
```python
"🚨 CRITICAL INSTRUCTIONS 🚨\n"
"- ONLY output valid JSON object\n"
"- NO markdown code blocks (no ```json)\n"
"- NO explanations before or after JSON\n"
"- NO extra text\n"
"- Start with { and end with }\n"
"- Include REAL Python code in 'content' fields\n\n"
"EXACT JSON FORMAT (nothing else):\n"
"{\n"
'  "files": [\n'
"    {\n"
'      "path": "app.py",\n'
'      "content": "import flask\\n..."\n'
"    },\n"
"    ...\n"
"  ]\n"
"}"
```

### 3. Agent Backstory Enforcement
Updated agent backstories to include explicit rules:

**Backend Engineer** (`app/agents/backend_engineer.py`):
```python
backstory=(
    "You are a senior backend developer..."
    "You are EXTREMELY strict about output format. "
    "RULE 1: Output ONLY valid JSON - start with { and end with }\n"
    "RULE 2: NO ``` markdown code blocks\n"
    "RULE 3: NO explanations before or after JSON\n"
    "RULE 4: NO 'Here is the output:' text\n"
    "RULE 5: NO markdown formatting\n"
    "You follow these rules without exception."
)
```

**Frontend Engineer** (`app/agents/frontend_engineer.py`):
- Same enforcement as backend

**QA Test Engineer** (`app/agents/test_engineer.py`):
- Same enforcement as backend

## Files Modified
1. `app/pipeline/phase2.py` - JSON extraction & task descriptions
2. `app/agents/backend_engineer.py` - Stricter backstory
3. `app/agents/frontend_engineer.py` - Stricter backstory
4. `app/agents/test_engineer.py` - Stricter backstory

## Testing the Fix
Run a new project to test:
```bash
python run.py projects/demo-flask.yaml
```

The agents should now output ONLY valid JSON without:
- ✅ No markdown code blocks
- ✅ No explanations
- ✅ No "Here is the output:" text
- ✅ Clean JSON parsing

## Future Improvements
1. Add a custom output validator for agents
2. Implement strict output parsing with fallback retry
3. Add token counting to prevent LLM from adding extra text
4. Use JSON schema validation for type safety
