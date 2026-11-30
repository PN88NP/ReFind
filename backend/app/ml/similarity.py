import numpy as np


def cosine_similarity(vector_a: np.ndarray, vector_b: np.ndarray) -> float:

    a = np.asarray(vector_a, dtype=np.float32)
    b = np.asarray(vector_b, dtype=np.float32)

    if a.shape != b.shape or a.ndim != 1:
        raise ValueError("Invalid vector dimensions")

    if not np.isfinite(a).all() or not np.isfinite(b).all():
        raise ValueError("Vectors must contain finite values")

    denominator = np.linalg.norm(a) * np.linalg.norm(b)

    if denominator == 0:
        return 0.0

    similarity = np.dot(a, b) / denominator

    return float(np.clip(similarity, -1, 1))
