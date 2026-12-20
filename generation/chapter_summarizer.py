from ingestion.chapter_detector import ChapterRecord
from generation.llm_client import LLMClient

class ChapterSummarizer:
    def __init__(self, llm_client: LLMClient, max_chars_per_call: int = 12000):
        self.llm = llm_client
        self.max_chars_per_call = max_chars_per_call

    def summarize(self, chapter: ChapterRecord) -> str:
        text = chapter.full_text
        if not text.strip():
            return f"Chapter '{chapter.title}' has not extractable text."
        prompt = f"Summarize chaper '{chapter.title}' (p.{chapter.page_start}-{chapter.page_end}):\n\n{text[:self.max_chars_per_call]}"
        return self.llm.generate(
            [
                {
                    'role' : 'system',
                    'content' : 'Concise Content Summarizer'
                },
                {
                    'role' : 'user',
                    'content' : prompt
                }
            ],
            temperature=0.7,
            max_tokens=512
        ).text
