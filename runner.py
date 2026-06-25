"""
Runs the STUDENT_PROMPT on the level's sample input using OpenRouter.
This simulates what happens when the student's prompt is executed against real data.
"""

import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# Default model for running student prompts
RUNNER_MODEL = os.getenv("RUNNER_MODEL", "openai/gpt-4o-mini")


def run_prompt(student_prompt: str, sample_input: str) -> str:
    """
    Execute the student's prompt against the sample input using OpenRouter.
    
    Args:
        student_prompt: The prompt written by the student user.
        sample_input: The sample input for the current level.
        
    Returns:
        The raw text output from the model.
    """
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key or api_key == "your_openrouter_api_key_here":
        return "ERROR: OPENROUTER_API_KEY is not set. Please add it to your .env file."

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )

    try:
        response = client.chat.completions.create(
            model=RUNNER_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": student_prompt
                },
                {
                    "role": "user",
                    "content": sample_input
                }
            ],
            temperature=0.3,
            max_tokens=2000,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"ERROR running prompt: {str(e)}"