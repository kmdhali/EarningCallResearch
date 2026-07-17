"""LLM analysis using Claude Sonnet 4.5 via Emergent Universal Key."""
import asyncio
import json
import os
import re
import uuid
from typing import Any, Dict

from dotenv import load_dotenv
from emergentintegrations.llm.chat import LlmChat, UserMessage

from prompts import ANALYSIS_PROMPT_TEMPLATE, SYSTEM_MESSAGE

load_dotenv("/app/backend/.env")

EMERGENT_LLM_KEY = os.environ.get("EMERGENT_LLM_KEY")
MODEL_PROVIDER = "anthropic"
MODEL_NAME = "claude-sonnet-4-5-20250929"


def _strip_code_fences(text: str) -> str:
    """Remove markdown code fences if the model wrapped JSON despite instructions."""
    text = text.strip()
    fence = re.match(r"^```(?:json)?\s*(.*?)\s*```$", text, re.DOTALL)
    if fence:
        return fence.group(1).strip()
    return text


def _extract_json(text: str) -> Dict[str, Any]:
    """Robustly extract the first JSON object from a model response."""
    cleaned = _strip_code_fences(text)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end != -1 and end > start:
        return json.loads(cleaned[start : end + 1])
    raise ValueError("Model did not return valid JSON.")


async def _run_analysis(prompt: str) -> str:
    if not EMERGENT_LLM_KEY:
        raise RuntimeError("EMERGENT_LLM_KEY is not configured.")
    chat = LlmChat(
        api_key=EMERGENT_LLM_KEY,
        session_id=f"earnings-{uuid.uuid4()}",
        system_message=SYSTEM_MESSAGE,
    ).with_model(MODEL_PROVIDER, MODEL_NAME)
    response = await chat.send_message(UserMessage(text=prompt))
    return response if isinstance(response, str) else str(response)


def analyze_transcript(
    transcript: str,
    company: str = "Not provided",
    ticker: str = "Not provided",
    quarter: str = "Not provided",
) -> Dict[str, Any]:
    """Synchronously analyze a transcript and return the structured report dict."""
    prompt = ANALYSIS_PROMPT_TEMPLATE.format(
        company=company or "Not provided",
        ticker=ticker or "Not provided",
        quarter=quarter or "Not provided",
        transcript=transcript.strip(),
    )
    raw = asyncio.run(_run_analysis(prompt))
    return _extract_json(raw)
