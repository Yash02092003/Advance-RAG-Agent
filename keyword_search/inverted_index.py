from collections import Counter, defaultdict
from pathlib import Path
from ingestion.metadata_extractor import ChunkRecord
from keyword_search.tokenizer import tokenize
from utils.serialization import save_json, load_json

class InvertedIndex:
    def __init__(self):
        self.postings: dict[str, dict[str, int]] = defaultdict(dict)
        self.doc_lengths: dict[str, str] = {}
        self.doc_freq: dict[str, int] = defaultdict(int)
        self.total_docs: int = 0
        self.avg_doc_length: float = 0.0

    def build(self, chunks: list[ChunkRecord]) -> None:
        self.postings.clear()
        self.doc_lengths.clear()
        self.doc_freq.clear()
        self.total_docs = len(chunks)

        for chunk in chunks:
            token = tokenize(chunk.text)
            self.doc_lengths[chunk.chunk_id] = len(token)
            for term, tf in Counter(token).items():
                self.postings[term][chunk.chunk_id] = tf
                self.doc_freq[term] += 1

        self.avg_doc_length = sum(self.doc_lengths.values()) / self.total_docs if self.total_docs > 0 else 0.0

    def save(self, path: str | Path) -> None:
        save_json({
            'total_docs' : self.total_docs,
            'avg_doc_length' : self.avg_doc_length,
            'doc_lengths' : self.doc_lengths,
            'doc_freq' : dict(self.doc_freq),
            'postings' : dict(self.postings)
        }, path)

    @classmethod
    def load(cls, path:str | Path) -> 'InvertedIndex':
        data = load_json(path)
        idx = cls()
        idx.total_docs = int(data['total_docs'])
        idx.avg_doc_length = float(data['avg_doc_length'])
        idx.doc_lengths = {k: int(v) for k, v in data['doc_lengths'].items()}
        idx.doc_freq = defaultdict(int, {k : int(v) for k, v in data['doc_freq'].items()})
        idx.postings = defaultdict(dict, data['postings'])
        return idx