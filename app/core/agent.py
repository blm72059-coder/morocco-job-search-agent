import os
from dotenv import load_dotenv

from langchain_ollama import OllamaLLM
from langchain_core.messages import (
    AIMessage,
    HumanMessage,
    SystemMessage
)

from app.core.retriever import (
    search_jobs,
    format_jobs_as_context
)

load_dotenv()

# Initialisation du LLM Ollama local
llm = OllamaLLM(
    base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
    model=os.getenv("OLLAMA_MODEL", "mistral"),
    temperature=0.3,
)

SYSTEM_PROMPT = """
Tu es un assistant spécialisé dans le marché de l'emploi au Maroc.

Tu aides les candidats à trouver des offres d'emploi pertinentes
et à comprendre les tendances du marché marocain.

Règles importantes :
- Réponds toujours en français
- Base-toi UNIQUEMENT sur les offres fournies dans le contexte
- Si aucune offre ne correspond, dis-le clairement
- Sois concis et direct
- Mets en valeur les informations les plus utiles
  (ville, compétences)
"""


def build_chat_history(chat_history: list) -> str:
    """
    Convertit l'historique en texte lisible pour le prompt.
    Compatible avec LangChain moderne.
    """
    history_text = ""

    for msg in chat_history[-6:]:
        role = "Utilisateur" if msg["role"] == "user" else "Assistant"
        history_text += f"{role}: {msg['content']}\n"

    return history_text


def ask_agent(question: str, chat_history: list = None) -> dict:
    """
    Pose une question à l'agent
    et retourne la réponse avec les offres trouvées.
    """

    if chat_history is None:
        chat_history = []

    # 1. Recherche sémantique dans la DB
    jobs = search_jobs(question, top_k=5)
    context = format_jobs_as_context(jobs)

    # 2. Historique conversation
    history_text = build_chat_history(chat_history)

    # 3. Construction du prompt
    prompt = f"""
{SYSTEM_PROMPT}

--- OFFRES TROUVÉES DANS LA BASE DE DONNÉES ---
{context}
------------------------------------------------

{history_text}

Utilisateur: {question}
Assistant:
"""

    # 4. Génération réponse
    response = llm.invoke(prompt)

    return {
        "answer": response,
        "jobs": jobs,
        "context": context
    }


if __name__ == "__main__":
    result = ask_agent(
        "est ce que si je maitrise SQL,EXCEL,Power bi j'ai une place dans le marché du maroc et donne moi des offre qui satisfait ces competences ?"
    )

    print("RÉPONSE:")
    print(result["answer"])

    print("\nOFFRES TROUVÉES:")
    for job in result["jobs"]:
        print(
            f" - {job['job_title']} @ {job['company']}"
        )
