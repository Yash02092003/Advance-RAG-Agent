import re
import unicodedata

def clean_text(text: str) -> str:
    if not text:
        return ""

    text = unicodedata.normalize('NFKC', text)
    text = re.sub(r"([a-zA-Z])-\s*\n\s*([a-zA-Z])", r"\1\2", text)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()

def split_paragraphs(text: str) -> list[str]:
    return [p.strip() for p in re.split(r"\n\s*\n", clean_text(text)) if p.strip()]

def split_sentences(text: str) -> list[str]:
    cleaned = text.strip()
    return [p.strip() for p in re.split(r'(?<=[.!?])\s+(?=[A-Z0-9\"\'])', cleaned) if p.strip()] if cleaned else []

def approx_token_count(text: str) -> int:
    return max(1, len(text.split())) if text.strip() else 0