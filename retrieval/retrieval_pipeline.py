import time
from dataclasses import dataclass, field
from ingestion.metadata_extractor import ChunkRecord
from retrieval.query_processor import process_query
from retrieval.chapter_retriever import ChapterRetriever
from retrieval.hybrid_retriever import HybridRetriever
from retrieval.score_fusion import reciprocal_rank_fusion
from retrieval.reranker import Reranker

@dataclass
class RetrievalTrace:
    chapter_hits: list[dict] = field(default_factory=list)
    used_global_fallback: bool = False
    semantic_hits: list[dict] = field(default_factory=list)
    bm25_hits: list[dict] = field(default_factory=list)
    fused_hits: list[dict] = field(default_factory=list)
    reranked_hits: list[dict] = field(default_factory=list)
    latency_ms: float = 0.0

@dataclass
class RetrievealResult:
    evidence: list[tuple[ChunkRecord, float]]
    trace: RetrievalTrace


class RetrievalPipeline:
    def __int__(self, chapter_retriever: ChapterRetriever, hybrid_retriever: HybridRetriever, reranker: Reranker, rrf_k: int = 60, chunk_top_k: int = 20):
        self.chapter_rt = chapter_retriever
        self.hybrid_rt = hybrid_retriever
        self.reranker = reranker
        self.rrf_k = rrf_k
        self.top_k = chunk_top_k

    def run(self, query: str) -> RetrievealResult:
        t = time.perf_counter()
        pq = process_query(query)

        eligible_chapter, ch_hits = self.chapter_rt.retriever(pq.normalized)
        semantic_hits, bm25_hits = self.hybrid_rt.retrieve(pq.normalized, eligible_chapter, top_k=self.top_k)
        fused = reciprocal_rank_fusion([semantic_hits, bm25_hits], self.rrf_k)
        final = self.reranker.rerank(pq.normalized, fused)

        elapsed_ms = (time.perf_counter() - t) * 1000.0
        trace = RetrievalTrace(
            chapter_hits=[{"chapter_id" : m['chapter_id'], 'title' : m['chapter_title'], 'score' : s} for m , s in ch_hits],
            used_global_fallback=(eligible_chapter is None),
            semantic_hits=[{"chunk_id" : r.chunk_id , 'score': s} for r, s in semantic_hits],
            bm25_hits=[{'chunk_id' : r.chunk_id , 'score' : s} for r, s in bm25_hits],
            fused_hits=[{'chunk_id' : r.chunk_id , 'score' : s} for r, s in fused],
            reranked_hits=[{'chunk_id': r.chunk_id, 'score': s} for r, s in final],
            latency_ms=elapsed_ms
        )

        return RetrievealResult(evidence=final, trace=trace)