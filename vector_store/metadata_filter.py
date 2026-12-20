from typing import Any, Iterable
from ingestion.metadata_extractor import ChunkRecord

def build_chapter_where_filter(eligible_chapter_ids: set[str] | None) -> dict[str, Any] | None:
    if not eligible_chapter_ids:
        return None

    ids = list(eligible_chapter_ids)
    return {'chapter_id' : ids[0]} if len(ids) == 1 else {'chapter_id' : {'$in' : ids}}

def filter_ids_by_chapters(chunk_ids: Iterable[str], chunk_lookup: dict[str, ChunkRecord], eligible_chapter_ids: set[str] | None) -> list[str]:
    if not eligible_chapter_ids:
        return list(chunk_ids)
    return [cid for cid in chunk_ids if cid in chunk_lookup and chunk_lookup[cid].chapter_id in eligible_chapter_ids]