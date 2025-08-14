# database.py
import psycopg2
import os
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

DB_PARAMS = {
    'dbname': os.getenv("PG_DB"),
    'user': os.getenv("PG_USER"),
    'password': os.getenv("PG_PASSWORD"),
    'host': os.getenv("PG_HOST"),
    'port': os.getenv("PG_PORT", 5432)
}

def init_db():
    with psycopg2.connect(**DB_PARAMS) as conn:
        with conn.cursor() as cur:
            cur.execute('''
                CREATE TABLE IF NOT EXISTS summary (
                    id SERIAL PRIMARY KEY,
                    chat_id BIGINT NOT NULL,
                    chat_name TEXT NOT NULL,
                    date_created TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    summary TEXT,
                    participants TEXT[],
                    problems TEXT[],
                    decisions TEXT[],
                    formatted TEXT
                );
            ''')
        conn.commit()

def save_summary(chat_id, chat_name, summary_dict):
    with psycopg2.connect(**DB_PARAMS) as conn:
        with conn.cursor() as cur:
            cur.execute('''
                INSERT INTO summary (
                    chat_id, chat_name, date_created, summary, participants, problems, decisions, formatted
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ''', (
                chat_id,
                chat_name,
                datetime.utcnow(),
                summary_dict['summary'],
                summary_dict['participants'],
                summary_dict['problems'],
                summary_dict['decisions'],
                summary_dict['formatted']
            ))
        conn.commit()