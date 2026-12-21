import re
from dataclasses import dataclass

@dataclass
class ProcessedQuery:
    original: str
    normalized: str
    quoted_phrases: list[str]


def process_query(query: str) -> ProcessedQuery:
    original = query.strip()
    if not original:
        raise ValueError('Query cannot be empty. ')

    normalized = re.sub(r"\s+", " ", original)
    quoted = re.findall(r'"([^"])"', normalized)
    return ProcessedQuery(original, normalized, quoted)