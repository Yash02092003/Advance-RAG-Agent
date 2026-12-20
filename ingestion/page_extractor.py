from dataclasses import dataclass, asdict
from ingestion.pdf_loader import DocumentHandle
from utils.text_utils import clean_text

@dataclass
class PageRecord:
    page_number: int
    text: str
    char_count: int
    needs_ocr: bool

    def to_dict(self) -> dict: return asdict(self)

def extract_pages(document:DocumentHandle, min_chars_threshold: int = 50) -> list[PageRecord]:
    pages = []
    for idx in range(document.page_count):
        cleaned = clean_text(document.get_page_text(idx))
        pages.append(PageRecord(idx + 1, cleaned, len(cleaned), len(cleaned) < min_chars_threshold))
    return pages