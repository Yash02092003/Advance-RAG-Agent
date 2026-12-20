from dataclasses import dataclass
from ingestion.chapter_detector import ChapterRecord
from utils.text_utils import split_paragraphs, split_sentences, approx_token_count

@dataclass
class RawChunk:
    text: str
    page_start: int
    page_end: int
    chunk_index: int

def chunk_chapter(chapter: ChapterRecord, chunk_size: int = 512, chunk_overlap: int = 64) -> list[RawChunk]:
    units = []
    for page in chapter.pages:
        for para in split_paragraphs(page.text):
            if approx_token_count(para) <= chunk_size:
                units.append((para, page.page_number))
            else:
                for sent in split_sentences(para):
                    units.append((sent, page.page_number))
    if not units:
        return []

    chunks, current, current_tokens, chunk_idx = [], [], 0, 0
    for text, pg in units:
        token_len = approx_token_count(text)
        if current and current_tokens + token_len > chunk_size:
            chunks.append(RawChunk('\n\n'.join(u[0] for u in current), min(u[1] for u in current), max(u[1] for u in current), chunk_idx))
            chunk_idx += 1
            overlap_units, overlap_tokens = [], 0
            for prev_text, prev_pg in reversed(current):
                plen = approx_token_count(prev_text)
                if overlap_tokens + plen > chunk_overlap:
                    break
                overlap_units.append((prev_text, prev_pg))
                overlap_tokens += plen
            current, current_tokens = list(reversed(overlap_units)), overlap_tokens
        current.append((text, pg))
        current_tokens += token_len
        
    if current:
        chunks.append(RawChunk('\n\n'.join(u[0] for u in current), min(u[1] for u in current), max(u[1] for u in current), chunk_idx))
    return chunks 