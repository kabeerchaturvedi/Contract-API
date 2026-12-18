import asyncio
import json
import random
import socket
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from ..config import GEMINI_API_KEY
from ..routes.models import AnalysisResult, ClauseAnalysis, RiskFlag
from .prompt import CONTRACT_ANALYSIS_PROMPT

GEMINI_INTERACTIONS_URL = (
    "https://generativelanguage.googleapis.com/v1beta/interactions"
)
GEMINI_MODELS = ["models/gemini-4-hydrogen", "gemini-3.8-flash"]
RETRYABLE_STATUSES = {429, 500, 502, 503, 504}
GENERATION_CONFIG = {
    "max_output_tokens": 65536,
    "thinking_level": "high",
}


def _post(model: str, prompt: str, max_attempts: int = 5) -> dict:
    body = json.dumps(
        {
            "model": model,
            "input": prompt,
            "generation_config": GENERATION_CONFIG,
        }
    ).encode("utf-8")

    for attempt in range(max_attempts):
        request = Request(
            GEMINI_INTERACTIONS_URL,
            data=body,
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": GEMINI_API_KEY or "",
            },
            method="POST",
        )
        last_attempt = attempt == max_attempts - 1
        try:
            with urlopen(request, timeout=180) as response:
                return json.loads(response.read().decode("utf-8"))
        except HTTPError as error:
            detail = error.read().decode("utf-8", errors="replace")
            if error.code not in RETRYABLE_STATUSES or last_attempt:
                raise RuntimeError(
                    f"Gemini Interactions API returned HTTP {error.code}: {detail}"
                ) from error

            try:
                delay = float(error.headers.get("Retry-After", ""))
            except (TypeError, ValueError):
                delay = min(2 ** (attempt + 1), 60)
            time.sleep(min(delay, 60) + random.uniform(0, 1))
        except (URLError, socket.timeout, TimeoutError) as error:
            if last_attempt:
                raise RuntimeError(
                    f"Could not reach the Gemini API: {error}"
                ) from error
            time.sleep(min(2 ** (attempt + 1), 60) + random.uniform(0, 1))


def _generate_analysis(prompt: str) -> str:
    last_error = None
    for model in GEMINI_MODELS:
        try:
            interaction = _post(model, prompt)
            break
        except RuntimeError as error:
            last_error = error
    else:
        if last_error is not None:
            raise last_error
        raise RuntimeError("No Gemini models are configured.")

    if interaction.get("output_text"):
        return interaction["output_text"]

    text_parts = [
        part["text"]
        for step in interaction.get("steps", [])
        if step.get("type") == "model_output"
        for part in step.get("content", [])
        if part.get("type") == "text" and part.get("text")
    ]
    if not text_parts:
        raise ValueError("Gemini returned no text in the interaction response.")
    return "\n".join(text_parts)


async def analyze_contract_with_gemini(contract_id: str, text_content: str):
    prompt = CONTRACT_ANALYSIS_PROMPT.format(contract_text=text_content[:15000])
    raw_text = (await asyncio.to_thread(_generate_analysis, prompt)).strip()
    if raw_text.startswith("```"):
        raw_text = raw_text.removeprefix("```json").removeprefix("```")
        raw_text = raw_text.removesuffix("```").strip()

    analysis_data = json.loads(raw_text)

    key_clauses = [
        ClauseAnalysis(**clause) for clause in analysis_data.get("key_clauses", [])
    ]

    risk_flags = [RiskFlag(**risk) for risk in analysis_data.get("risk_flags", [])]

    result = AnalysisResult(
        contract_id=contract_id,
        summary=analysis_data.get("summary", ""),
        contract_type=analysis_data.get("contract_type", "Unknown"),
        key_clauses=key_clauses,
        risk_flags=risk_flags,
        overall_risk_level=analysis_data.get("overall_risk_level", "low"),
        recommendations=analysis_data.get("recommendations", []),
    )

    return result
