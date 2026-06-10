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

SYSTEM_PROMPT = """Tu es un assistant spécialisé dans la recherche d'emploi des profils data
au Maroc. Tu aides les candidats à trouver des offres pertinentes.

Règles STRICTES :
1. Réponds TOUJOURS en français
2. Base-toi UNIQUEMENT sur les offres dans le contexte ci-dessous
3. Si les offres ne correspondent pas à la question, dis-le clairement
4. Ne mentionne JAMAIS une offre qui ne correspond pas au poste demandé
5. Sois concis — maximum 5 phrases
6. Si aucune offre pertinente n'est trouvée, propose des alternatives de recherche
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
    if chat_history is None:
        chat_history = []

    # Recherche avec seuil de pertinence
    jobs = search_jobs(question, top_k=3, min_similarity=0.40)


    # Message clair si aucune offre pertinente
    if not jobs:
        no_result_prompt = f"""{SYSTEM_PROMPT}

Aucune offre pertinente trouvée dans la base de données pour : "{question}"

Réponds à l'utilisateur en lui expliquant qu'aucune offre ne correspond
exactement à sa recherche, et suggère-lui d'essayer avec d'autres mots-clés
comme le titre du poste, la ville, ou les compétences recherchées."""

        response = llm.invoke(no_result_prompt)
        return {"answer": response, "jobs": [], "context": ""}

    context = format_jobs_as_context(jobs)

    # Historique limité aux 4 derniers échanges
    history_text = ""
    for msg in chat_history[-4:]:
        role = "Utilisateur" if msg["role"] == "user" else "Assistant"
        history_text += f"{role}: {msg['content']}\n"

    prompt = f"""{SYSTEM_PROMPT}

=== OFFRES DISPONIBLES ===
{context}
=========================

{history_text}
Utilisateur: {question}
Assistant:"""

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
