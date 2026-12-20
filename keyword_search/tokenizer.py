import re
import unicodedata

TOKEN_PATTERN = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_\-]*")

def tokenize(text: str) -> list[str]:
    if not text:
        return []
    return TOKEN_PATTERN.findall(unicodedata.normalize('NFKC', text).lower())