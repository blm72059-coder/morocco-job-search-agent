# 🇲🇦 Morocco Job Search Agent

> Agent IA de recherche d'emploi dans les domaines data pour le marché marocain — 
> pose tes questions en français, obtiens des offres réelles.

![Python](https://img.shields.io/badge/Python-3.13-blue)
![LangChain](https://img.shields.io/badge/LangChain-0.3-green)
![Mistral](https://img.shields.io/badge/Mistral-7B-orange)
![pgvector](https://img.shields.io/badge/pgvector-PostgreSQL-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-UI-red)
![Status](https://img.shields.io/badge/Status-Active-brightgreen)

---

## 📌 Ce que fait ce projet

Un agent IA conversationnel qui répond à des questions sur 
le marché de l'emploi marocain en langage naturel, en se basant 
sur une base de données réelle de 279+ offres collectées depuis 
Rekrute.com et Emploi.ma.

**Exemples de questions :**

"Quelles compétences sont les plus demandées à Casablanca ?"
"Montre-moi les offres Data Scientist en télétravail"
"Top entreprises qui recrutent des développeurs Python"
"Quelle est la répartition CDI vs CDD au Maroc ?"

---

## 🏗️ Architecture RAG


Question utilisateur
│
▼
Embedding (sentence-transformers multilingue)
│
▼
Recherche sémantique (pgvector — cosine similarity)
│
▼
Top 3 offres pertinentes → Contexte injecté dans le prompt
│
▼
Mistral 7B (Ollama local) → Réponse en français
│
▼
Interface Streamlit


---

## 🔧 Stack technique

| Couche | Technologie |
|---|---|
| LLM | Mistral 7B via Ollama (local, gratuit) |
| Embeddings | paraphrase-multilingual-MiniLM-L12-v2 |
| Recherche vectorielle | pgvector (PostgreSQL extension) |
| Orchestration | LangChain |
| Backend | FastAPI |
| Interface | Streamlit |
| Base de données | PostgreSQL |
| Données | Scrapy (Rekrute + Emploi.ma) |

---

## 🚀 Installation

### Prérequis
- Python 3.11+
- PostgreSQL 16+ avec pgvector
- Ollama avec Mistral 7B

```bash
# 1. Clone
git clone https://github.com/blm72059-coder/morocco-job-search-agent.git
cd morocco-job-search-agent

# 2. Environnement virtuel
python -m venv venv
venv\Scripts\activate  # Windows

# 3. Dépendances
pip install -r requirements.txt

# 4. Variables d'environnement
cp .env.example .env
# Remplis DB_HOST, DB_NAME, DB_USER, DB_PASSWORD

# 5. Génère les embeddings (une seule fois)
python -m app.core.embedder

# 6. Lance les serveurs
uvicorn app.api.main:app --reload --port 8000
streamlit run app/ui/chat.py
```

---

## 📊 Données

- **279 offres** collectées depuis Rekrute.com et Emploi.ma
- **Scraper** disponible dans le repo lié : morocco-job-market-tracker
- **Mise à jour** automatique via APScheduler (daily)

---

## 🗂️ Structure

morocco-job-search-agent/
├── app/
│   ├── core/
│   │   ├── embedder.py      # Génération des embeddings
│   │   ├── retriever.py     # Recherche sémantique pgvector
│   │   └── agent.py         # LangChain + Mistral
│   ├── api/
│   │   └── main.py          # FastAPI backend
│   └── ui/
│       └── chat.py          # Interface Streamlit
├── .env.example
├── requirements.txt
└── README.md


---
## 📸 Interface

![Morocco Job Search Agent](screenshot.png)

## 🔗 Projet lié

Ce projet utilise les données collectées par 
[Morocco Job Market Tracker](https://github.com/blm72059-coder/morocco-job-market-tracker) 
— pipeline de scraping Rekrute + Emploi.ma.

---

## 👤 Auteur

**Bali Marouane** — Data Scientist / AI Engineer  
[LinkedIn](https://www.linkedin.com/in/marouane-bali-016782240/) · 
[GitHub](https://github.com/blm72059-coder)