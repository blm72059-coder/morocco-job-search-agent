import os
import psycopg2
from pgvector.psycopg2 import register_vector
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv

load_dotenv()

# Modèle multilingue — comprend français, arabe, anglais
MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"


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


# Dictionnaire de synonymes pour enrichir les embeddings
SKILL_SYNONYMS = {
    "data scientist":    "data scientist science des données machine learning IA intelligence artificielle modélisation prédictive",
    "data analyst":      "data analyst analyste données business intelligence reporting tableaux de bord",
    "data engineer":     "data engineer ingénieur données pipeline ETL datawarehouse",
    "développeur":       "développeur programmeur ingénieur logiciel software developer",
    "python":            "python programmation script data science pandas numpy",
    "sql":               "sql base de données requête database postgresql mysql",
    "power bi":          "power bi tableau de bord visualisation données reporting",
    "machine learning":  "machine learning apprentissage automatique deep learning IA modèle",
    "big data":          "big data spark hadoop données massives traitement distribué",
    "devops":            "devops cicd docker kubernetes déploiement infrastructure",
}


def enrich_text(text: str) -> str:
    """Enrichit le texte avec des synonymes pour améliorer la recherche."""
    text_lower = text.lower()
    enriched = text
    for term, synonyms in SKILL_SYNONYMS.items():
        if term in text_lower:
            enriched += f" {synonyms}"
    return enriched


def build_text_for_embedding(job: dict) -> str:
    parts = [
        job.get("job_title", ""),
        job.get("company", ""),
        job.get("location", ""),
        job.get("job_type", ""),
        job.get("seniority", ""),
        job.get("skills_raw", ""),
        job.get("description", "")[:300],
    ]
    text = " | ".join(p for p in parts if p and p.strip())
    return enrich_text(text)


def generate_embeddings():
    """
    Génère les embeddings pour toutes les offres
    qui n'en ont pas encore.
    """
    print(f"Chargement du modèle {MODEL_NAME}...")
    model = SentenceTransformer(MODEL_NAME)
    print("Modèle chargé ✅")

    conn = get_connection()
    cur = conn.cursor()

    # Seulement les offres sans embedding
    cur.execute("""
        SELECT id, job_title, company, location,
               job_type, seniority, skills_raw, description
        FROM jobs
        WHERE embedding IS NULL
    """)
    rows = cur.fetchall()
    columns = [
        "id", "job_title", "company", "location",
        "job_type", "seniority", "skills_raw", "description"
    ]

    if not rows:
        print("Tous les embeddings sont déjà générés ✅")
        return

    print(f"{len(rows)} offres à traiter...")

    jobs = [dict(zip(columns, row)) for row in rows]
    texts = [build_text_for_embedding(j) for j in jobs]
    ids   = [j["id"] for j in jobs]

    # Génère tous les embeddings en batch
    print("Génération des embeddings...")
    embeddings = model.encode(
        texts,
        batch_size=32,
        show_progress_bar=True,
        normalize_embeddings=True
    )

    # Stocke dans PostgreSQL
    print("Stockage dans PostgreSQL...")
    for job_id, embedding in zip(ids, embeddings):
        cur.execute(
            "UPDATE jobs SET embedding = %s WHERE id = %s",
            (embedding.tolist(), job_id)
        )

    conn.commit()
    cur.close()
    conn.close()
    print(f"Terminé ✅ — {len(rows)} embeddings générés et stockés.")


def embed_query(text: str) -> list:
    """
    Génère l'embedding d'une question utilisateur.
    Utilisé au moment de la recherche.
    """
    model = SentenceTransformer(MODEL_NAME)
    embedding = model.encode(text, normalize_embeddings=True)
    return embedding.tolist()


if __name__ == "__main__":
    generate_embeddings()