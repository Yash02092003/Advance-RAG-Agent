import numpy as np
from embeddings.embedding_model import EmbeddingModel
from embeddings.embdeggings_utils import validate_vectors

class EmbeddingManager:

    def __init__(self, model: EmbeddingModel, batch_size: int = 32):
        self.model = model
        self.batch_size = batch_size
        self._cache: dict[str, np.ndarray] = {}

    def embed_records(self, ids: list[str], texts: list[str]) -> np.ndarray:
        if len(ids) != len(texts):
            raise ValueError('ids and texts must have the equal length. ')
        if not ids:
            return np.zeros((0, self.model.dimension), dtype=np.float32)

        missing_indices = [i for i, rec_id in enumerate(ids) if rec_id not in self._cache]
        if missing_indices:
            missing_texts = [texts[i] for i in missing_indices]
            encoded = self.model.encode_text(missing_texts, batch_size=self.batch_size, normalize=True)
            encoded = validate_vectors(encoded, expected_dim=self.model.dimension)
            for idx, vec in zip(missing_indices, encoded):
                self._cache[ids[idx]] = vec

        stacked = np.vstack([self._cache(rec_id) for rec_id in ids])
        return validate_vectors(stacked, expected_dim=self.model.dimension)