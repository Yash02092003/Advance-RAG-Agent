from pathlib import Path
from embeddings.embedding_manager import EmbeddingManager
from ingestion.metadata_extractor import ChunkRecord
from vector_store.chroma_store import ChromaStore
from vector_store.metadata_filter import build_chapter_where_filter

class ChunkVectorStore:

    COLLECTION_NAME = 'document_chunks'
    def __init__(self, persist_dir: str | Path, embedding_manager: EmbeddingManager):
        self.store = ChromaStore(persist_dir, self.COLLECTION_NAME)
        self.embedding_manager = embedding_manager

    def index_chunks(self, chunks: list[ChunkRecord]) -> None:
        if not chunks:
            return

        ids = [c.chunk_id for c in chunks]
        texts = [c.text for c in chunks]
        vectors = self.embedding_manager.embed_records(ids=ids, texts=texts).tolist()
        metadatas = [
            {
                'document_id' : c.document_id,
                'document_version' : c.document_version,
                'chapter_id' : c.chapter_id,
                'chapter_title' : c.chapter_title,
                'page_start' : c.page_start,
                'page_end' : c.page_end,
                'chunk_index' : c.chunk_index,
                'source_file' : c.source_file
            }
            for c in chunks
        ]

        self.store.upsert(
            ids=ids,
            embeddings=vectors,
            documents=texts,
            metadatas=metadatas
        )

    def search(self, quer_vector: list[float], top_k: int = 20, eligible_chapter_ids: set[str] | None = None) -> list[tuple[ChunkRecord, float]]:
        where_filter = build_chapter_where_filter(eligible_chapter_ids)
        hits = self.store.query(quer_vector, top_k=top_k, where=where_filter)

        results: list[tuple[ChunkRecord, float]] = []
        for h in hits:
            m = h['metadata']
            chunk = ChunkRecord(
                document_id=m['document_id'],
                document_version=m['document_version'],
                chapter_id=m['chapter_id'],
                chapter_title=m['chapter_title'],
                page_start=m['page_start'],
                page_end=m['page_end'],
                chunk_id=h['id'],
                chunk_index=int(m['chunk_index']),
                text=h['document'],
                source_file=m['source_file']
            )
            results.append((chunk, h['similarity']))
            
        return results