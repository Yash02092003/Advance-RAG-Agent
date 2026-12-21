from ingestion.metadata_extractor import ChunkRecord
from keyword_search.bm25 import BM25Scorer
from keyword_search.inverted_index import InvertedIndex
from keyword_search.tokenizer import tokenize
from vector_store.metadata_filter import filter_ids_by_chapters

class KeywordRetriever:
    def __init__(self, index: InvertedIndex, chunk_lookup: dict[str, ChunkRecord]):
        self.index = index
        self.chunk_lookup = chunk_lookup
        self.scorer = BM25Scorer(index)

    def retrieve(self, query: str, eligible_chapter_ides: set[str] | None = None, top_k: int = 20) -> list[tuple[ChunkRecord, float]]:
        terms = tokenize(query)
        if not terms:
            return []

        candidate_ids: set[str] = set()
        for term in terms:
            candidate_ids.update(self.index.postings.get(term , {}).keys())

        filtered_ids = filter_ids_by_chapters(candidate_ids, self.chunk_lookup, eligible_chapter_ides)
        scored = [(cid, self.scorer.score_document(terms, cid)) for cid in filtered_ids]
        scored.sort(key=lambda x: x[1], reverse=True)
        return [(self.chunk_lookup[cid], s) for cid, s in scored[:top_k] if cid in self.chunk_lookup]
    
