# main.py
from fastapi import FastAPI, HTTPException, Request

from schemas import AnalyzeCallRequest, AnalyzeCallResponse
from llm import generate_insights
from db import init_db, close_db, insert_call_record

app = FastAPI(title="Conversational Insights Generator")


@app.on_event("startup")
async def startup_event():
    await init_db(app)


@app.on_event("shutdown")
async def shutdown_event():
    await close_db(app)


@app.post("/analyze_call", response_model=AnalyzeCallResponse)
async def analyze_call(payload: AnalyzeCallRequest, request: Request):
    """
    POST /analyze_call

    Input:
      { "transcript": "<raw call transcript>" }

    Steps:
      1. Validate transcript
      2. Call Gemini (generate_insights) → CallInsight
      3. Insert transcript + insight into PostgreSQL
      4. Return { id, transcript, insight }
    """
    transcript = payload.transcript.strip()
    if not transcript:
        raise HTTPException(status_code=400, detail="Transcript must not be empty")

    # 1. Get structured insight from LLM
    try:
        insight = await generate_insights(transcript)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"LLM error: {e}")

    # 2. Persist to DB
    pool = request.app.state.pool
    try:
        record_id = await insert_call_record(pool, transcript, insight)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {e}")

    # 3. Return combined response
    return AnalyzeCallResponse(
        id=record_id,
        transcript=transcript,
        insight=insight,
    )


"""
Assignment notes:

Example curl:

curl -X 'POST' \
  'http://127.0.0.1:8000/analyze_call' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "transcript": "Agent: Hello, main Maya bol rahi hoon, Apex Finance se. Kya main Mr. Sharma se baat kar sakti hoon? Customer: Haan, main bol raha hoon..."
}'

Example response:

{
  "id": 1,
  "transcript": "...",
  "insight": {
    "customer_intent": "Promise to pay on time after salary is received.",
    "sentiment": "Neutral",
    "action_required": false,
    "summary": "Customer acknowledges the upcoming EMI due date..."
  }
}

Data persistence verification (PostgreSQL):

Database: call_db
Table: call_records

SELECT * FROM call_records;
"""