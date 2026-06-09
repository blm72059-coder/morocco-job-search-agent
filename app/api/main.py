import os
import uuid
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
import psycopg2
from app.core.agent import ask_agent

load_dotenv()

app = FastAPI(title="Morocco Job Search Agent")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Stocke l'historique en mémoire par session
sessions: dict = {}


class ChatRequest(BaseModel):
    question: str
    session_id: str = ""


class ChatResponse(BaseModel):
    answer: str
    jobs: list
    session_id: str


@app.get("/health")
def health():
    """Vérifie que la DB et Ollama sont accessibles."""
    try:
        conn = psycopg2.connect(
            host=os.getenv("DB_HOST"),
            port=os.getenv("DB_PORT"),
            dbname=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
        )
        conn.close()
        db_status = "ok"
    except Exception as e:
        db_status = str(e)

    return {
        "status": "running",
        "database": db_status,
        "ollama": os.getenv("OLLAMA_BASE_URL"),
        "model": os.getenv("OLLAMA_MODEL"),
    }


@app.get("/stats")
def get_stats():
    """Retourne les statistiques du marché en temps réel."""
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
    )
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM jobs")
    total = cur.fetchone()[0]

    cur.execute("""
        SELECT location, COUNT(*) as cnt
        FROM jobs WHERE location != ''
        GROUP BY location
        ORDER BY cnt DESC LIMIT 5
    """)
    top_cities = [{"city": r[0], "count": r[1]} for r in cur.fetchall()]

    cur.execute("""
        SELECT source, COUNT(*) as cnt
        FROM jobs GROUP BY source
    """)
    by_source = [{"source": r[0], "count": r[1]} for r in cur.fetchall()]

    cur.execute("""
        SELECT job_type, COUNT(*) as cnt
        FROM jobs WHERE job_type != ''
        GROUP BY job_type
        ORDER BY cnt DESC LIMIT 5
    """)
    top_contracts = [{"type": r[0], "count": r[1]} for r in cur.fetchall()]

    cur.close()
    conn.close()

    return {
        "total_jobs": total,
        "top_cities": top_cities,
        "by_source": by_source,
        "top_contracts": top_contracts,
    }


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    """Point d'entrée principal — reçoit une question et retourne une réponse."""
    # Crée ou récupère la session
    session_id = request.session_id or str(uuid.uuid4())
    if session_id not in sessions:
        sessions[session_id] = []

    history = sessions[session_id]

    # Appelle l'agent
    result = ask_agent(request.question, history)

    # Met à jour l'historique
    history.append({"role": "user",      "content": request.question})
    history.append({"role": "assistant", "content": result["answer"]})

    # Garde seulement les 20 derniers messages
    sessions[session_id] = history[-20:]

    return ChatResponse(
        answer=result["answer"],
        jobs=result["jobs"],
        session_id=session_id,
    )