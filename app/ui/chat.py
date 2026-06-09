import streamlit as st
import requests
import os

API_URL = "http://localhost:8000"

st.set_page_config(
    page_title="Morocco Job Search Agent",
    page_icon="🇲🇦",
    layout="wide"
)

# Initialise la session
if "messages" not in st.session_state:
    st.session_state.messages = []
if "session_id" not in st.session_state:
    st.session_state.session_id = ""
if "jobs" not in st.session_state:
    st.session_state.jobs = []

# ── Sidebar ──────────────────────────────────────────
with st.sidebar:
    st.title("🇲🇦 Morocco Jobs")
    st.caption("Powered by Mistral + pgvector")
    st.divider()

    # Stats du marché
    try:
        stats = requests.get(f"{API_URL}/stats", timeout=5).json()
        st.metric("Total offres", stats["total_jobs"])
        st.subheader("Top villes")
        for city in stats["top_cities"]:
            st.write(f"📍 {city['city']} — {city['count']}")
        st.subheader("Par plateforme")
        for src in stats["by_source"]:
            st.write(f"🔗 {src['source']} — {src['count']}")
    except Exception:
        st.warning("API non disponible")

    st.divider()
    if st.button("Nouvelle conversation"):
        st.session_state.messages = []
        st.session_state.session_id = ""
        st.session_state.jobs = []
        st.rerun()

# ── Main ─────────────────────────────────────────────
st.title("Chercheur d'emploi IA — Maroc")
st.caption("Posez vos questions sur le marché de l'emploi marocain en français")

# Questions suggérées
st.subheader("Questions suggérées")
cols = st.columns(3)
suggestions = [
    "Offres Data Scientist à Casablanca",
    "Quelles compétences sont demandées ?",
    "Emplois Python en télétravail",
    "Top entreprises qui recrutent",
    "Postes junior disponibles",
    "CDI vs CDD — quelle répartition ?",
]
for i, suggestion in enumerate(suggestions):
    with cols[i % 3]:
        if st.button(suggestion, use_container_width=True):
            st.session_state["pending_question"] = suggestion

# Historique de conversation
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# Affiche les offres du dernier message
if st.session_state.jobs:
    with st.expander(f"Offres trouvées ({len(st.session_state.jobs)})", expanded=True):
        for job in st.session_state.jobs:
            score = round(float(job.get("similarity", 0)) * 100, 1)
            with st.container():
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.markdown(f"**{job.get('job_title', 'N/A')}**")
                    st.caption(
                        f"🏢 {job.get('company', 'N/A')}  |  "
                        f"📍 {job.get('location', 'N/A')}  |  "
                        f"📋 {job.get('job_type', 'N/A')}  |  "
                        f"💻 {job.get('remote', 'N/A')}"
                    )
                    if job.get("skills_raw"):
                        st.caption(f"🔧 {job.get('skills_raw')}")
                with col2:
                    st.metric("Score", f"{score}%")
                    if job.get("job_url"):
                        st.link_button("Voir l'offre", job["job_url"])
                st.divider()

# Gestion de la question (saisie ou suggestion)
question = st.chat_input("Posez votre question sur le marché de l'emploi au Maroc...")
if "pending_question" in st.session_state:
    question = st.session_state.pop("pending_question")

if question:
    # Affiche la question
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.write(question)

    # Appelle l'API
    with st.chat_message("assistant"):
        with st.spinner("Recherche en cours..."):
            try:
                response = requests.post(
                    f"{API_URL}/chat",
                    json={
                        "question": question,
                        "session_id": st.session_state.session_id
                    },
                    timeout=300
                ).json()

                answer = response["answer"]
                st.write(answer)

                # Sauvegarde
                st.session_state.messages.append({"role": "assistant", "content": answer})
                st.session_state.session_id = response["session_id"]
                st.session_state.jobs = response["jobs"]
                st.rerun()

            except Exception as e:
                st.error(f"Erreur: {e}")