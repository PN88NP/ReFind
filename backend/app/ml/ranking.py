from app.ml.similarity import cosine_similarity


def rank_matches(query_embedding, candidates, top_k=5):

    results = []

    for candidate in candidates:
        score = cosine_similarity(query_embedding, candidate["embedding"])

        results.append(
            {
                "id": candidate["id"],
                "name": candidate["name"],
                "similarity": round(score, 4),
            }
        )

    results.sort(key=lambda item: item["similarity"], reverse=True)

    return results[:top_k]
