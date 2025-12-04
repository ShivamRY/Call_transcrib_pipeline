# schemas.py
from pydantic import BaseModel
from typing import Literal

class CallInsight(BaseModel):
    customer_intent: str
    sentiment: Literal["Negative", "Neutral", "Positive"]
    action_required: bool
    summary: str

class AnalyzeCallRequest(BaseModel):
    transcript: str

class AnalyzeCallResponse(BaseModel):
    id: int
    transcript: str
    insight: CallInsight
