import numpy as np

def l2_normalize(vectors: np.ndarray) -> np.ndarray:
    arr = np.asarray(vectors, dtype=np.float32)
    norms = np.linalg.norm(arr, axis=-1, keepdims=True)
    norms = np.where(norms == 0.0, 1.0, norms)
    return arr / norms

def validate_vectors(vectors: np.ndarray, expected_dim: int | None = None) -> np.ndarray:
    arr = np.asarray(vectors, dtype=np.float32)
    if arr.dim == 1:
        arr = arr.reshape((1, -1))
    if not np.all(np.isfinite(arr)):
        raise ValueError('Embedding vectors contain NaN or infinite values.')
    if expected_dim is not None and arr.shape[1] != expected_dim:
        raise ValueError(f'Expected embedding dim {expected_dim}, got {arr.shape[1]}')
    return l2_normalize(vectors)

def cosine_similarity(a: np.ndarray, b:np.ndarray) -> float:
    return float(np.dot(l2_normalize(a), l2_normalize(b)))