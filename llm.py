# llm.py
import json
import asyncio

from google import genai
from google.genai import types

from config import settings
from schemas import CallInsight   # <-- ADD THIS

client = genai.Client(api_key=settings.GEMINI_API_KEY)
MODEL = settings.GENAI_MODEL_NAME


async def generate_insights(transcript: str) -> CallInsight:
    """
    Call Gemini with structured JSON output and map it into CallInsight.
    """
    system_prompt = """
You are an expert financial and debt-collection call analyst.

Your task:
- Read the raw call transcript between an agent and a customer.
- Infer the customer's primary intent regarding payment/settlement.
- Assess sentiment as one of: "Negative", "Neutral", "Positive".
- Decide if follow-up action is required from the business side.
- Provide a short, business-friendly summary.

You MUST return JSON ONLY with the following exact fields:
- customer_intent (string)
- sentiment (one of: "Negative", "Neutral", "Positive")
- action_required (boolean)
- summary (string)
"""

    user_prompt = f"Call transcript:\n'''{transcript}'''"

    def _call_model_sync():
        config = types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=CallInsight,  # Pydantic schema
            system_instruction=system_prompt,
        )
        return client.models.generate_content(
            model=MODEL,
            contents=user_prompt,
            config=config,
        )

    response = await asyncio.to_thread(_call_model_sync)

    try:
        data = json.loads(response.text)
    except json.JSONDecodeError as e:
        raise RuntimeError(f"LLM returned invalid JSON: {e}")

    return CallInsight(**data)
