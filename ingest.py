import json
from openai import OpenAI
from db import get_conn, init_db
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("intfloat/multilingual-e5-large")

def embed(text: str) -> list[float]:
    # hujjatlar uchun "passage:" prefiksi
    vec = model.encode(f"passage: {text}", normalize_embeddings=True)
    return vec.tolist()

def load_jsonl(path: str) -> list[dict]:
    """JSONL faylni o'qiydi — har qatorda bitta obyekt."""
    articles = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                articles.append(json.loads(line))
    return articles

def ingest():
    init_db()

    articles = load_jsonl("constitution.jsonl")

    conn = get_conn()
    cur = conn.cursor()
    cur.execute("TRUNCATE articles RESTART IDENTITY;")

    for art in articles:

        embedding_text = f"{art['article_number']}-modda: {art['text_uz']}"
        vector = embed(embedding_text)

        cur.execute(
            """INSERT INTO articles (article_number, chapter, part, matn, embedding)
               VALUES (%s, %s, %s, %s, %s)""",
            (
                art["article_number"],
                art.get("chapter_uz", ""),
                art.get("part_uz", ""),
                art["text_uz"],
                vector,
            )
        )
        print(f"Yuklandi: {art['article_number']}-modda")

    conn.commit()
    cur.close()
    conn.close()
    print(f"\nJami {len(articles)} modda yuklandi.")

if __name__ == "__main__":
    ingest()