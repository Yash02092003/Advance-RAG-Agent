import math
from keyword_search.inverted_index import InvertedIndex

class BM25Scorer:
    def __init__(self, index: InvertedIndex, k1: float = 1.5, b: float = 0.75):
        self.index = index
        self.k1 = k1
        self.b = b

    def score_document(self, query_terms: list[str], doc_id: str) -> float:
        doc_len = self.index.doc_lengths.get(doc_id, 0)
        avg_len = self.index.avg_doc_length or 1.0
        n_docs = self.index.total_docs
        score = 0.0

        for term in query_terms:
            tf = self.index.postings.get(term, {}).get(doc_id, 0)
            if tf == 0:
                continue
            df = self.index.doc_freq.get(term, 0)
            idf = math.log(1.0 + (n_docs - df + 0.5) / (df + 0.5))
            denom = tf + self.k1 * (1.0 - self.b + self.b * (doc_len / avg_len))
            score += idf * (tf * (self.k1 + 1.0)) / denom
        return score


