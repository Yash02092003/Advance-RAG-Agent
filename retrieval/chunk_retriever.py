from embeddings.embedding_model import EmbeddingModel
from ingestion.metadata_extractor import ChunkRecord
from vector_store.chunk_vector_store import ChunkVectorStore

class ChunkRetriever:
    def __init__(self, store: ChunkVectorStore, embedder: EmbeddingModel):
        self.store = store
        self.embedder = embedder

    def rertieve(self, query: str, eligible_chapter_ids: set[str] | None = None , top_k: int = 20) -> list[tuple[ChunkRecord, float]]:
        q_vec = self.embedder.encode_query(query).tolist()
        return self.store.search(q_vec, top_k, eligible_chapter_ids)