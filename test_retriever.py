from app.core.retriever import search_jobs

queries = [
    "data scientist casablanca",
    "développeur python",
    "data analyst rabat",
]

for query in queries:
    print(f"\n{'='*50}")
    print(f"Query: {query}")
    print('='*50)
    results = search_jobs(query, top_k=5, min_similarity=0.2)
    if not results:
        print("Aucun résultat au-dessus du seuil")
    for r in results:
        score = round(float(r['similarity']) * 100, 1)
        print(f"{score}% — {r['job_title']} @ {r['company']} ({r['location']})")