from ingestion.metadata_extractor import ChunkRecord
from keyword_search.keyword_retriever import KeywordRetriever
from retrieval.chunk_retriever import ChunkRetriever

class HybridRetriever:
    def __init__(self, semantic_retriever: ChunkRetriever, lexcial_retriever: KeywordRetriever):
        self.semantic = semantic_retriever
        self.lexical = lexcial_retriever

    def retrieve(self, query: str, eligible_chapter_ids: str[str] | None = None, top_k: int = 20) -> tuple[list[tuple[ChunkRecord, float]], list[tuple[ChunkRecord, float]]]:
        semantic_hits = self.semantic.rertieve(query, eligible_chapter_ids, top_k)
        lexical_hits = self.lexical.retrieve(query, eligible_chapter_ids, top_k)
        return semantic_hits, lexical_hits