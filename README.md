Conversational Insights Generator
Debt Collection Call Transcript Analysis using FastAPI, Gemini, and PostgreSQL
This project implements an asynchronous backend service that processes raw customer service call transcripts (specifically for debt-collection scenarios) and generates structured business insights using Google Gemini. The system validates the AI output, persists all insights into a PostgreSQL database, and returns the structured response along with a database record identifier.
The implementation fulfills all requirements of the assignment: asynchronous API design, structured LLM output, Pydantic validation, and asynchronous PostgreSQL storage.

1. Overview

The system exposes a single REST endpoint:
POST /analyze_call

Input:
A raw call transcript (string).
Output:
A structured JSON object containing:

customer_intent

sentiment (Negative, Neutral, Positive)

action_required

summary

database record ID

Example response:

{
  "id": 1,
  "transcript": "Agent: Hello, main Maya bol rahi hoon...",
  "insight": {
    "customer_intent": "Promise to pay on time after salary is received.",
    "sentiment": "Neutral",
    "action_required": false,
    "summary": "Customer acknowledges the upcoming EMI due date and confirms timely payment."
  }
}

2. Architecture and Workflow
   
2.1 Execution Flow
The client sends a POST request to /analyze_call.
FastAPI validates the input using Pydantic.
The system generates structured insights by calling Gemini in JSON-schema mode.
The LLM output is validated again using Pydantic (CallInsight model).
The raw transcript and structured fields are stored asynchronously in PostgreSQL.
The API returns the generated database record ID together with the structured insight.

2.2 High-Level Components
FastAPI for asynchronous API endpoints.
Gemini (google-genai) for structured LLM output.
asyncpg for asynchronous connection pooling and database operations.
PostgreSQL as the persistent data store.
Pydantic for strict schema validation.
dotenv + configuration module for environment management.

3. Project Structure
AI_callagent/
│
├── main.py         # FastAPI application and routes
├── config.py       # Environment variable loading and settings
├── schemas.py      # Pydantic models (request, response, LLM output)
├── llm.py          # Gemini structured-output client
├── db.py           # asyncpg pool, table creation, and insert logic
├── .env            # Environment configuration
└── README.md       # Technical documentation

4. Technology Stack
Component	Technology
API Framework	FastAPI (asynchronous)
Database	PostgreSQL
DB Client	asyncpg
AI Model	Gemini 2.0 Flash
Validation	Pydantic
Configuration	python-dotenv


5. Environment Setup
5.1 Install dependencies

Activate the virtual environment:

.\.venv\Scripts\activate:
Install required packages:
pip install fastapi uvicorn asyncpg python-dotenv google-genai pydantic pydantic-settings

5.2 Configure environment variables

.env file:
DATABASE_URL=postgresql://postgres:<PASSWORD>@localhost:5432/call_db
GEMINI_API_KEY=<YOUR_GEMINI_KEY>
GENAI_MODEL_NAME=gemini-2.0-flash

5.3 Run the application
uvicorn main:app --reload
FastAPI interactive documentation is available at:
http://127.0.0.1:8000/docs

6. Testing the API
6.1 Curl Example
curl -X 'POST' \
  'http://127.0.0.1:8000/analyze_call' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "transcript": "Agent: Hello, main Maya bol rahi hoon, Apex Finance se..."
}'
Expected response includes the database record ID and structured LLM output.


7. Verifying Database Persistence
Using pgAdmin

Navigate to:
Servers → PostgreSQL 16 → Databases → call_db → Schemas → public → Tables → call_records
Right-click → View/Edit Data → All Rows

Using SQL
SELECT * FROM call_records;
This confirms that the API is correctly inserting structured insights into PostgreSQL.

8. Reason for Local PostgreSQL Usage
The original cloud database (Supabase) provided a direct connection string that resolved only to an IPv6 address.
During application startup, the asynchronous PostgreSQL driver (asyncpg) failed with:
getaddrinfo failed (IPv6 resolution issue)


The local environment and ISP did not support stable IPv6 outbound connectivity for that host, causing connection pool creation to fail.
Using a local PostgreSQL instance avoids IPv6/IPv4 routing issues and ensures deterministic development behavior. The application remains fully cloud-ready because switching databases requires only updating DATABASE_URL.

9. Assignment Compliance Summary
Requirement	Status
Asynchronous FastAPI endpoint	Completed
Structured LLM output with enforced schema	Completed
Pydantic validation for request, response, and LLM data	Completed
Asynchronous PostgreSQL integration	Completed
Table creation on startup	Completed
Data persistence and return of record ID	Completed
Curl example and verification evidence	Included

10. Future Enhancements
Add authentication/API keys.
Add batch transcript processing.
Integrate a cloud-hosted PostgreSQL instance (Neon, Supabase pooler, or Railway).
Build an analytics dashboard to visualize call insights.
Implement monitoring and logging (Prometheus, ELK).

                          ┌──────────────────────────┐
                          │        Client App        │
                          │  (Frontend / cURL / API) │
                          └─────────────┬────────────┘
                                        │  POST /analyze_call
                                        ▼
                          ┌──────────────────────────┐
                          │        FastAPI API       │
                          │     (main.py endpoint)   │
                          └─────────────┬────────────┘
                                        │
                             Input Validation (Pydantic)
                                        │
                                        ▼
                          ┌──────────────────────────┐
                          │      LLM Service Layer   │
                          │         (llm.py)         │
                          ├──────────────────────────┤
                          │ Builds system prompt     │
                          │ Calls Gemini API         │
                          │ Ensures JSON schema      │
                          └─────────────┬────────────┘
                                        │
                          Structured JSON from Gemini
                                        │
                              Pydantic Validation (CallInsight)
                                        │
                                        ▼
                          ┌──────────────────────────┐
                          │     Database Layer       │
                          │         (db.py)          │
                          ├──────────────────────────┤
                          │ asyncpg connection pool  │
                          │ INSERT transcript+insight│
                          │ Return record ID         │
                          └─────────────┬────────────┘
                                        │
                                        ▼
                          ┌──────────────────────────┐
                          │       PostgreSQL DB      │
                          │       (call_records)     │
                          └─────────────┬────────────┘
                                        │
                                        ▼
                          ┌──────────────────────────┐
                          │   API Response Builder   │
                          │ (schemas.py: Response)   │
                          └─────────────┬────────────┘
                                        │
                                        ▼
                          ┌──────────────────────────┐
                          │    Final JSON Output     │
                          │ (record ID + insights)   │
                          └──────────────────────────┘
