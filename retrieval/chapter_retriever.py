from embeddings.embedding_model import EmbeddingModel
from vector_store.chapter_vector_store import ChapterVectorStore

class ChapterRetriever:
    def __init__(self, store: ChapterVectorStore, embedder: EmbeddingModel, top_k = 3, confidence_threshold: float = 0.25):
        self.store = store
        self.embedder = embedder
        self.top_k = top_k
        self.conf_t = confidence_threshold

    def retriever(self, query: str) -> tuple[set[str] | None, list[tuple[dict, float]]]:
        q_vec = self.embedder.encode_query(query)
        hits = self.store.search(q_vec, self.top_k)
        if not hits or hits[0][1] < self.conf_t:
            return None , hits

        return {meta['chapter_id'] for meta, _ in hits}, hits
