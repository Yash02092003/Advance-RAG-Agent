from dataclasses import dataclass, asdict
from ingestion.chapter_detector import ChapterRecord
from ingestion.chunker import RawChunk
from utils.id_generator import make_chunk_id

@dataclass
class ChunkRecord:
    document_id: str
    document_version: str
    chapter_id: str
    chapter_title: str
    page_start: int
    page_end: int
    chunk_id: str
    chunk_index: int
    text: str
    source_file: str

    def to_dict(self) -> dict: return asdict(self)

def build_chunk_record(raw_chunk: RawChunk, chapter: ChapterRecord, document_id: str, document_version: str, source_file: str) -> ChunkRecord:
    cid = make_chunk_id(document_id, document_version, chapter.chapter_id, chapter.page_start, chapter.page_end, raw_chunk.chunk_index)
    return ChunkRecord(
        document_id,
        document_version,
        chapter.chapter_id,
        chapter.title,
        chapter.page_start,
        chapter.page_end,
        cid,
        raw_chunk.chunk_index,
        raw_chunk.text,
        source_file
    )