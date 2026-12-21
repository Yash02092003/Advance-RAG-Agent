from sentence_transformers import CrossEncoder

class CrossEncoderModel:

    def __init__(self, model_name: str):
        self.model_name = model_name
        self._model = CrossEncoder(self.model_name)

    def score_pairs(self, query: str, texts: list[str], batch_size: int = 16) -> list[float]:
        if not texts:
            return []

        pairs = [(query, t) for t in texts]
        scores = self._model.predict(pairs, batch_size=batch_size, show_progress_bar=False)
        return [float(s) for s in scores]