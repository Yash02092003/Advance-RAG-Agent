from ingestion.metadata_extractor import ChunkRecord

def reciprocal_rank_fusion(ranked_lists: list[list[tuple[ChunkRecord, float]]], rrf_k: int = 60):
    scores: dict[str, float] = {}
    records : dict[str, ChunkRecord] = {}

    for lst in ranked_lists:
        for rank , (record, _raw_score) in enumerate(lst, start=1):
            cid = record.chunk_id
            records[cid] = record
            scores[cid] = scores.get(cid, 0.0) + 1.0 / (rrf_k + rank)

    ordered = sorted(scores.items() , key=lambda x : x[1], reverse=True)
    return [(records[cid], score) for cid, score in ordered]
