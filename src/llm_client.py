import json
import os
from typing import Any, Dict

from dotenv import load_dotenv
from openai import OpenAI

from src.formater import BASE_DIR, get_promtp

load_dotenv(BASE_DIR / "src" / ".env")

client = OpenAI(
    api_key=os.getenv("API_KEY")
)  # requires OPENAI_API_KEY in env or explicit api_key


def call_llm(
    essay: str,
    subject: str,
    prompt_index: int = 1,
    model: str = "gpt-4.1-mini",
) -> Dict[str, Any]:
    """
    Build the full prompt with get_promtp, send it to the LLM, and return the parsed JSON.
    """
    prompt = get_promtp(prompt_index=prompt_index, essay=essay, subject=subject)

    completion = client.responses.create(
        model=model,
        input=prompt,
        max_output_tokens=256,
    )

    # Extract raw text from the first output
    raw_text = completion.output[0].content[0].text

    # Ensure we only keep the JSON object (in case the model adds extra text)
    # Try to find first '{' and last '}' and parse that slice
    text = raw_text.strip()
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and start < end:
        text = text[start : end + 1]

    return json.loads(text)
