from dataclasses import dataclass
from pathlib import Path
from config import Settings, get_settings
from ingestion.pdf_validator import validate_pdf
from ingestion.pdf_loader import load_document
from ingestion.chapter_detector import detect_chapters
from ingestion.chunker import chunk_chapter
from ingestion.metadata_extractor import build_chunk_record
from ingestion.page_extractor import extract_pages
from utils.id_generator import make_document_id, make_document_version
from utils.serialization import save_json, save_jsonl

@dataclass
class IngestionResult:
    success: bool
    document_id: str
    document_version: str
    page_count: int = 0
    chapter_count: int = 0
    chunk_count: int = 0
    manifest_path: str | None = None
    error: str | None = None

def ingest_pdf(pdf_path:str | Path, settings: Settings | None = None) -> IngestionResult:
    cfg = settings or get_settings()
    path = Path(pdf_path).resolve()
    report = validate_pdf(path)
    if not report.is_valid:
        return IngestionResult(False, "", "", error=report.error)

    doc_id, doc_version = make_document_id(path), make_document_version(path)
    with load_document(path) as handle:
        pages = extract_pages(handle, cfg.min_chars_for_text_page)
        chapters = detect_chapters(pages, handle.toc, doc_id, doc_version)

    all_chunks = [
        build_chunk_record(rc, ch, doc_id, doc_version, path.name)
        for ch in chapters
        for rc in chunk_chapter(ch, cfg.chunk_size, cfg.chunk_overlap)
    ]

    pages_file = cfg.pages_dir / f'{doc_id}_{doc_version}.jsonl'
    chapters_file = cfg.chapters_dir / f'{doc_id}_{doc_version}.jsonl'
    chunks_file = cfg.chunks_dir / f'{doc_id}_{doc_version}.jsonl'
    manifest_file = cfg.processed_dir / f'{doc_id}_manifest.json'
    save_jsonl([p.to_dict() for p in pages], pages_file)
    save_jsonl([c.to_dict() for c in chapters] , chapters_file)
    save_jsonl([c.to_dict() for c in all_chunks], chunks_file)
    save_json(
        {
            "status" : "ingested",
            "document_id" : doc_id,
            "document_version" : doc_version,
            "source_file" : str(path),
            "page_count" : len(pages),
            "chapter_count" : len(chapters),
            "chunk_count" : len(all_chunks),
            "pages_file" : str(pages_file),
            "chapters_file" : str(chapters_file),
            "chunks_file" : str(chunks_file)
        },
        manifest_file
    )

    return IngestionResult(True, doc_id, doc_version, len(pages), len(chapters), len(all_chunks), str(manifest_file))