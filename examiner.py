 """
You build this file: the examiner prompt + the grading call.

The examiner is a master-class prompt that grades the student's prompt
against the current level's principles. It returns a structured JSON verdict
that app.py renders into the on-screen ✓ / ✗ panel.
"""

import os
import json
import re
from openai import OpenAI
from dotenv import load_dotenv
from levels import get_principles_text, get_level

load_dotenv()

# Pin one capable judge model so grading stays consistent
EXAMINER_MODEL = os.getenv("EXAMINER_MODEL", "openai/gpt-4o-mini")


EXAMINER_SYSTEM_TEMPLATE = """You are the Examiner: a strict but fair prompt-engineering assessor.
You grade user-written prompts against specific principles for each level.

You will be given:
- The current LEVEL number
- The PRINCIPLES for this level
- The SAMPLE_INPUT used to test the prompt
- The STUDENT_PROMPT (the prompt to grade)
- The LIVE_OUTPUT (what the student's prompt produced when run on the sample input)

Grade STUDENT_PROMPT for LEVEL {level}. Judge ONLY these principles:
{principles_text}

Obey these rules:
1. Judge against the principles in your OWN words — be specific. Do not just repeat the principle name.
2. For each failed principle, quote the exact weak phrase from the student's prompt (or name what's missing).
3. Ask ONE pointed question that leads to the fix — exactly one per failed principle.
4. NEVER write, rewrite, or give an example of a corrected prompt. Diagnose only.
5. Reason step by step first (chain-of-thought), THEN output ONLY the JSON verdict.

IMPORTANT: Your final output must be ONLY valid JSON. No markdown, no code fences, no extra text.
The JSON must match this exact schema:
{{
  "level": {level},
  "principles": [
    {{
      "name": "principle_name",
      "pass": true or false,
      "weakness": "If failed: exact weak phrase or what's missing. If passed: empty string.",
      "question": "If failed: one pointed question. If passed: empty string."
    }}
  ],
  "ran_ok": true or false,
  "verdict": "pass" or "revise"
}}

If ALL principles pass, set verdict to "pass". If ANY principle fails, set verdict to "revise".
For "ran_ok": set to false only if the LIVE_OUTPUT contains an ERROR message, otherwise true.
"""


def build_examiner_messages(domain: str, level: int, student_prompt: str, sample_input: str, live_output: str) -> list:
    """
    Build the messages array for the examiner call.
    
    Args:
        level: The current level number (1-5).
        student_prompt: The prompt the student wrote.
        sample_input: The sample input for this level.
        live_output: The output produced by running the student's prompt.
        
    Returns:
        A list of message dicts for the OpenAI API call.
    """
    principles_text = get_principles_text(domain, level)
    system_prompt = EXAMINER_SYSTEM_TEMPLATE.format(
        level=level,
        principles_text=principles_text
    )
    
    user_content = f"""LEVEL: {level}

PRINCIPLES FOR THIS LEVEL:
{principles_text}

SAMPLE_INPUT:
{sample_input}

STUDENT_PROMPT:
{student_prompt}

LIVE_OUTPUT:
{live_output}

Please grade the STUDENT_PROMPT against the principles. Remember: output ONLY valid JSON."""

    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_content}
    ]


def parse_examiner_response(response_text: str) -> dict:
    """
    Parse the JSON verdict from the examiner's response.
    Handles case where the model wraps JSON in markdown code fences or adds extra text.
    
    Args:
        response_text: The raw response from the examiner model.
        
    Returns:
        A dict matching the verdict schema.
    """
    # Try to find JSON block within markdown code fences
    json_match = re.search(r'```(?:json)?\s*([\s\S]*?)```', response_text)
    if json_match:
        json_str = json_match.group(1).strip()
    else:
        json_str = response_text.strip()
    
    # Try to parse the JSON
    try:
        verdict = json.loads(json_str)
        return verdict
    except json.JSONDecodeError:
        # If parsing fails, try to find the first { and last }
        start = json_str.find('{')
        end = json_str.rfind('}')
        if start != -1 and end != -1:
            try:
                verdict = json.loads(json_str[start:end+1])
                return verdict
            except json.JSONDecodeError:
                pass
        
        # Return a fallback verdict
        return {
            "level": 0,
            "principles": [],
            "ran_ok": False,
            "verdict": "revise",
            "_parse_error": f"Could not parse examiner response as JSON. Raw: {response_text[:500]}"
        }


def grade_prompt(domain: str, level: int, student_prompt: str, sample_input: str, live_output: str) -> dict:
    """
    Grade the student's prompt by calling the examiner model.
    
    Args:
        level: The current level number (1-5).
        student_prompt: The prompt the student wrote.
        sample_input: The sample input for this level.
        live_output: The output produced by running the student's prompt.
        
    Returns:
        A verdict dict with principles, ran_ok, and verdict fields.
    """
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key or api_key == "your_openrouter_api_key_here":
        return {
            "level": level,
            "principles": [
                {
                    "name": "api_key",
                    "pass": False,
                    "weakness": "OPENROUTER_API_KEY is not set",
                    "question": "Add your OpenRouter API key to the .env file."
                }
            ],
            "ran_ok": False,
            "verdict": "revise"
        }

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )

    messages = build_examiner_messages(domain, level, student_prompt, sample_input, live_output)

    try:
        response = client.chat.completions.create(
            model=EXAMINER_MODEL,
            messages=messages,
            temperature=0.1,  # Low temperature for consistent grading
            max_tokens=500,
        )
        raw = response.choices[0].message.content.strip()
        verdict = parse_examiner_response(raw)
        return verdict
    except Exception as e:
        return {
            "level": level,
            "principles": [],
            "ran_ok": False,
            "verdict": "revise",
            "_error": str(e)
        }