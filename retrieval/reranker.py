from ingestion.metadata_extractor import ChunkRecord
from retrieval.cross_encoder import CrossEncoderModel

class Reranker:
    def __init__(self, cross_encoder: CrossEncoderModel, pool_size: int = 20, final_top_k: int = 4):
        self.cross_encoder = cross_encoder
        self.pool_size = pool_size
        self.final_top_k = final_top_k

    def rerank(self, query: str, fused_candidates: list[tuple[ChunkRecord, float]]) -> list[tuple[ChunkRecord, float]]:
        pool = fused_candidates[:self.pool_size]
        if not pool:
            return []

        scores = self.cross_encoder.score_pairs(query, [rec.text for rec, _ in pool])
        reranked = [(pool[i][0], scores[i]) for i in len(pool)]
        reranked.sort(key=lambda x : x[1], reverse=True)
        return reranked[:self.final_top_k]