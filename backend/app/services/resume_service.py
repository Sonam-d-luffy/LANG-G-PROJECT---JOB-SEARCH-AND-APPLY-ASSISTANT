import os
import psycopg

from dotenv import load_dotenv

from psycopg.types.json import Jsonb

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

def get_connection():
    return psycopg.connect(DATABASE_URL)

def save_resume(user_id, resume_text, resume_profile):
    query = """
        INSERT INTO user_resume
        (user_id, resume_text, resume_profile)
        VALUES (%s, %s, %s)

        ON CONFLICT (user_id)

        DO UPDATE SET
            resume_text = EXCLUDED.resume_text,
            resume_profile = EXCLUDED.resume_profile,
            uploaded_at = CURRENT_TIMESTAMP;
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                query,
                (user_id, resume_text,Jsonb(resume_profile))
            )
        print("Resume saved successfully")
    
def get_saved_resume(user_id):
    query = """
        SELECT resume_text, resume_profile
        FROM user_resume
        WHERE user_id = %s;
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            
            cur.execute(query , (user_id,))
            result = cur.fetchone()
            
            if result:
                return {
                    "resume_text" : result[0],
                    "resume_profile" : result[1]
                }
    return None