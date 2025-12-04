# db.py
import asyncpg
from fastapi import FastAPI

from config import settings
from schemas import CallInsight

TABLE_SQL = """
CREATE TABLE IF NOT EXISTS call_records (
    id SERIAL PRIMARY KEY,
    transcript TEXT NOT NULL,
    intent TEXT NOT NULL,
    sentiment TEXT NOT NULL,
    summary TEXT NOT NULL,
    action_required BOOLEAN NOT NULL
);
"""


async def init_db(app: FastAPI):
    """
    Create connection pool and ensure table exists.
    Called on FastAPI startup.
    """
    app.state.pool = await asyncpg.create_pool(
        settings.DATABASE_URL,
        min_size=1,
        max_size=5,
    )
    async with app.state.pool.acquire() as conn:
        await conn.execute(TABLE_SQL)


async def close_db(app: FastAPI):
    """
    Close the connection pool.
    Called on FastAPI shutdown.
    """
    pool = app.state.pool
    await pool.close()


async def insert_call_record(
    pool: asyncpg.Pool,
    transcript: str,
    insight: CallInsight,
) -> int:
    """
    Insert transcript + insight into call_records and return new row ID.
    """
    sql = """
        INSERT INTO call_records (transcript, intent, sentiment, summary, action_required)
        VALUES ($1, $2, $3, $4, $5)
        RETURNING id;
    """
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            sql,
            transcript,
            insight.customer_intent,
            insight.sentiment,
            insight.summary,
            insight.action_required,
        )
    return row["id"]