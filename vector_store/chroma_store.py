from pathlib import Path
from typing import Any
import chromadb
from chromadb.config import Settings as ChromaSettings

class ChromaStore:
    def __init__(self, persist_dir: str | Path, collection_name: str):
        self.persist_dir = Path(persist_dir)
        self.persist_dir.mkdir(parents=True, exist_ok=True)
        self.collection_name = collection_name
        self.client = chromadb.PersistentClient(
            path=(self.persist_dir),
            settings=ChromaSettings(anonymized_telemetry=False)
        )
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={'hnsw:space' : 'cosine'}
        )

    def upsert(self, ids: list[str], embeddings: list[list[float]], documents: list[str], metadatas: list[dict[str, Any]]) -> None:
        if not ids:
            return

        self.collection.upsert(ids=ids, embeddings=embeddings, documents=documents, metadatas=metadatas)

    def query(self, query_embeddings: list[float], top_k: int = 10, where: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        count = self.collection.count()
        if count == 0:
            return []

        kwargs: dict[str, Any] = {
            'query_embeddings' : query_embeddings,
            'n_results' : min(top_k, count),
            'include' : ['documents', 'metadatas', 'distances']
        }

        if where:
            kwargs['where'] = where

        res = self.collection.query(**kwargs)
        results: list[dict[str, Any]] = []
        for cid, doc, meta, dist in zip(res['ids'][0], res['documents'][0], res['metadatas'][0], res['distances'][0]):
            results.append({
                'id' : cid,
                'document' : doc,
                'metadata' : meta,
                'similarity' : 1.0 - float(dist),
            })

        return results

    def delete(self, ids: list[str]) -> None:
        if ids:
            self.collection.delete(ids)

    def count(self) -> int:
        return self.collection.count()