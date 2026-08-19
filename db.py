import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

def get_conn():
    return psycopg2.connect(os.environ["DATABASE_URL"])

def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")
    cur.execute("""
        CREATE TABLE IF NOT EXISTS articles (
            id SERIAL PRIMARY KEY,
            article_number TEXT,
            chapter TEXT,
            part TEXT,
            matn TEXT NOT NULL,
            embedding vector(3072)
        );
    """)
    conn.commit()
    cur.close()
    conn.close()
    print("Baza tayyor.")

if __name__ == "__main__":
    init_db()