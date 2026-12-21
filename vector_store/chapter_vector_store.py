from pathlib import Path
from embeddings.embedding_manager import EmbeddingManager
from generation.summary_store import SummaryRecord
from vector_store.chroma_store import ChromaStore

class ChapterVectorStore:

    COLLECTION_NAME = 'chapter_summaries'

    def __init__(self, persist: str | Path , embedding_manager: EmbeddingManager):
        self.store = ChromaStore(persist, self.COLLECTION_NAME)
        self.embedding_manager = embedding_manager

    def index_summaries(self, summaries: list[SummaryRecord]) -> None:
        if not summaries:
            return

        ids = [s.chapter_id for s in summaries]
        texts = [f'{s.chapter_title}\n{s.summary_test}' for s in summaries]
        vectors = self.embedding_manager.embed_records(ids, texts)
        metadatas = [{
            'document_id' : s.document_id,
            'document_version' : s.document_version,
            'chapter_id' : s.chapter_id,
            'chapter_title' : s.chapter_title,
            'page_start' : s.page_start,
            'page_end' : s.page_end
        } for s in summaries]
        self.store.upsert(ids=ids, embeddings=vectors, documents=texts, metadatas=metadatas)

    def search(self, query_vector: list[float], top_k: int = 3) -> list[tuple[dict, float]]:
        hits = self.store.query(query_vector, top_k=top_k)
        return [(h['metadata'], h['similarity']) for h in hits]