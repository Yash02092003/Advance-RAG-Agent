import re
from dataclasses import dataclass, field, asdict
from typing import Any
from ingestion.page_extractor import PageRecord
from utils.id_generator import make_chapter_id

HEADING_PATTERN = re.compile(r"^(?:chapter\s+\d+[:.\-\s]*.*|\d+\.\s+[A-Z][^\n]{2,80}|section\s+\d+[:.\-\s]*.*)$", re.IGNORECASE | re.MULTILINE)

@dataclass
class ChapterRecord:
    chapter_id: str
    chapter_index: int
    title: str
    page_start: int
    page_end: int
    confidence: float
    pages: list[PageRecord] = field(default_factory=list)

    @property
    def full_text(self) -> str: return '\n\n'.join(p.text for p in self.pages if p.text)
    def to_dict(self) -> dict:
        d = asdict(self)
        d.pop('pages', None)
        return d

def detect_chapters(pages: list[PageRecord], toc: list[list[Any]] | None, document_id: str, document_version: str) -> list[ChapterRecord]:
    if not pages:
        return []

    max_page = pages[-1].page_number
    entries = []
    if toc:
        for item in toc:
            if len(item) >= 3 and item[0] == 1 and 1 <= item[2] <= max_page:
                entries.append((int(item[2]) ,str(item[1]).strip() , 0.95))

    if not entries:
        for p in pages:
            m = HEADING_PATTERN.search(p.text)
            if m:
                entries.append((p.page_number, m.group(0).strip(), 0.65))

    if not entries:
        return [ChapterRecord(make_chapter_id(document_id, document_version, 0, 'Full Document'), 0, 'Full Document', 1, max_page, 0.3, pages)]

    seen, ordered = set(), []
    for pg, title, conf in sorted(entries, key=lambda x: x[0]):
        if pg not in seen:
            seen.add(pg)
            ordered.append((pg, title, conf))

    chapters = []
    for idx, (start_pg, title, conf) in enumerate(ordered):
        end_pg = ordered[idx + 1][0] - 1 if idx + 1 < len(ordered) else max_page
        ch_pages = [p for p in pages if start_pg <= p.page_number <= end_pg]
        chapters.append(ChapterRecord(make_chapter_id(document_id, document_version, idx, title), idx, title, start_pg, max(start_pg, end_pg), conf, ch_pages))

    return chapters