from ingestion.chapter_detector import ChapterRecord
from chapter_summarizer import ChapterSummarizer
from summary_store import SummaryStore, SummaryRecord

class SummaryPipeline:
    def __init__(self, summarizer: ChapterSummarizer, store: SummaryStore):
        self.summarizer = summarizer
        self.store = store

    def run(self, doc_id:str, ver: str, chapters: list[ChapterRecord]) -> list[SummaryRecord]:
        existing = {s.chapter_id: s for s in self.store.load_all(doc_id, ver)}
        results = [existing[ch.chapeter_id] if ch.chapter_id in existing else self.store.build_record(doc_id, ver, ch.chapter_id, ch.title, ch.page_start, ch.page_end, self.summarizer.summarize(ch)) for ch in chapters]
        self.store.save_all(doc_id, ver, results)
        return results