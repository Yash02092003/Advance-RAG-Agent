from dataclasses import dataclass, asdict
from datetime import datetime , timezone
from pathlib import Path
from utils.serialization import save_jsonl, load_jsonl

@dataclass
class SummaryRecord:
    document_id: str
    document_version: str
    chapter_id: str
    chapter_title: str
    page_start: int
    page_end: int
    summary_text: str
    created_at: str

    def to_dict(self)-> dict: return asdict(self)

class SummaryStore:
    def __init__(self, summaries_dir: Path):
        self.summaries_dir = summaries_dir
        self.summaries_dir.mkdir(parents=True, exist_ok=True)

    def _path(self, doc_id: str, ver: str) -> Path: return self.summaries_dir / f'{doc_id}_{ver}_summaries.jsonl'
    def save_all(self, doc_id: str, ver: str, summaries: list[SummaryRecord]) -> None: save_jsonl([s.to_dict() for s in summaries], self._path(doc_id, ver))
    def load_all(self, doc_id: str, ver: str) -> list[SummaryRecord]:
        p = self._path(doc_id, ver)
        return [SummaryRecord(**{k : v for k , v in r.items() if k != 'schema_version'}) for r in load_jsonl(p)] if p.exists() else []

    @staticmethod
    def build_record(doc_id: str, ver:str, ch_id: str, title: str, ps: int, pe: int, text: str) -> SummaryRecord:
        return SummaryRecord(doc_id, ver, ch_id, title, ps, pe, text, datetime.now(timezone.utc).isoformat())
