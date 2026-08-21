import os
from openai import OpenAI
from anthropic import Anthropic
from db import get_conn
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("intfloat/multilingual-e5-large")

load_dotenv()

openai_client = OpenAI()
claude = Anthropic()

def embed_query(text: str) -> list[float]:
    vec = model.encode(f"query: {text}", normalize_embeddings=True)
    return vec.tolist()

def retrieve(query: str, k: int = 4) -> list[dict]:
    query_vec = embed_query(query)

    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """SELECT article_number, chapter, matn,
                  embedding <=> %s::vector AS distance
           FROM articles
           ORDER BY distance
           LIMIT %s""",
        (query_vec, k)
    )
    rows = cur.fetchall()
    cur.close()
    conn.close()

    return [
        {"modda": r[0], "chapter": r[1], "matn": r[2], "distance": r[3]}
        for r in rows
    ]

def generate_answer(query: str, articles: list[dict]) -> str:
    context = "\n\n".join(
        f"[{a['modda']}-modda] {a['matn']}" for a in articles
    )

    system = """Sen O'zbekiston Respublikasi Konstitutsiyasi bo'yicha ma'lumot beruvchi yordamchisan.

Qoidalar:
- Faqat berilgan Konstitutsiya moddalariga asoslanib javob ber.
- Agar berilgan moddalarda javob bo'lmasa, buni ochiq ayt — o'zingdan to'qib chiqarma.
- Javobda qaysi moddaga asoslanganingni ko'rsat (masalan "18-moddaga ko'ra...").
- Sodda, tushunarli o'zbek tilida javob ber.
- Sen huquqiy maslahat bermaysan — faqat Konstitutsiya matnini tushuntirasan."""

    user = f"""Konstitutsiya moddalari:
{context}

Savol: {query}

Yuqoridagi moddalarga asoslanib javob ber."""

    resp = claude.messages.create(
        model="claude-sonnet-5",
        max_tokens=1000,
        system=system,
        messages=[{"role": "user", "content": user}]
    )
    return resp.content[0].text

def query(user_question: str) -> dict:
    articles = retrieve(user_question, k=4)
    answer = generate_answer(user_question, articles)
    sources = [f"{a['modda']}-modda" for a in articles]
    return {"answer": answer, "sources": sources}

if __name__ == "__main__":
    print("Konstitutsiya boti. Chiqish uchun 'exit' yozing.\n")
    while True:
        savol = input("Savolingiz: ").strip()
        if savol.lower() in ("chiqish", "exit", "quit"):
            print("Xayr!")
            break
        if not savol:
            continue
        result = query(savol)
        print("\n" + result["answer"])
        print("\nManbalar:", ", ".join(result["sources"]))
        print("-" * 50)