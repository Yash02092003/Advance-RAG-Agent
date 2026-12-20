from dataclasses import dataclass
from pathlib import Path
from typing import Any
import fitz

@dataclass
class DocumentHandle:
    path: Path
    metadata: dict[str, Any]
    page_count: int
    toc: list[list[Any]]
    _doc: fitz.Document

    def get_page_text(self, index: int) -> str: return self._doc[index].get_text('text')
    def close(self) -> None: self._doc.close()
    def __enter__(self) -> 'DocumentHandle' : return self
    def __exit__(self, exc_type, exc, tb) -> None : self.close()

def load_document(path: str | Path) -> DocumentHandle:
    p = Path(path).resolve()
    doc = fitz.open(p)
    return DocumentHandle(p, dict(doc.metadata or {}), doc.page_count, doc.get_toc() or [], doc)
