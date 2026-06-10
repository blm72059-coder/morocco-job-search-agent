import os
import psycopg2
from pgvector.psycopg2 import register_vector
from dotenv import load_dotenv
from app.core.embedder import embed_query

load_dotenv()


def get_connection():
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
    )
    register_vector(conn)
    return conn


def search_jobs(query: str, top_k: int = 5,
                min_similarity: float = 0.40) -> list[dict]:
    """
    Recherche les offres pertinentes avec un seuil minimum
    de similarité pour éviter les résultats hors sujet.
    """
    query_embedding = embed_query(query)

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT
            job_title,
            company,
            location,
            job_type,
            remote,
            seniority,
            skills_raw,
            description,
            source,
            date_posted,
            job_url,
            1 - (embedding <=> %s::vector) AS similarity
        FROM jobs
        WHERE embedding IS NOT NULL
          AND 1 - (embedding <=> %s::vector) >= %s
        ORDER BY embedding <=> %s::vector
        LIMIT %s
    """, (query_embedding, query_embedding,
          min_similarity, query_embedding, top_k))

    rows = cur.fetchall()
    columns = [
        "job_title", "company", "location", "job_type",
        "remote", "seniority", "skills_raw", "description",
        "source", "date_posted", "job_url", "similarity"
    ]

    cur.close()
    conn.close()

    return [dict(zip(columns, row)) for row in rows]


def format_jobs_as_context(jobs: list[dict]) -> str:
    """
    Formate les offres trouvées en texte
    pour les injecter dans le prompt du LLM.
    """
    if not jobs:
        return "Aucune offre trouvée."

    context = ""
    for i, job in enumerate(jobs, 1):
        context += f"""
--- Offre {i} ---
Poste      : {job.get('job_title', 'N/A')}
Entreprise : {job.get('company', 'N/A')}
Ville      : {job.get('location', 'N/A')}
Contrat    : {job.get('job_type', 'N/A')}
Télétravail: {job.get('remote', 'N/A')}
Niveau     : {job.get('seniority', 'N/A')}
Compétences: {job.get('skills_raw', 'N/A')}
Source     : {job.get('source', 'N/A')}
Date       : {job.get('date_posted', 'N/A')}
Lien       : {job.get('job_url', 'N/A')}
Similarité : {round(float(job.get('similarity', 0)) * 100, 1)}%
"""
    return context


if __name__ == "__main__":
    # Test rapide
    results = search_jobs("data scientist python casablanca")
    for r in results:
        print(f"{r['job_title']} — {r['company']} — {r['location']} ({round(float(r['similarity'])*100,1)}%)")