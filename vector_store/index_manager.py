from config import Settings, get_settings
from utils.serialization import save_json, load_json

class IndexManager:

    def __init__(self, settings:Settings):
        self.settings = settings
        self.manifest_path = settings.indexes_dir / 'index_manifest.json'

    def save_manifest(self, document_id: str, document_version: str, embedding_model: str, chunk_count: int, chapter_count: int) -> None:
        save_json(
            {
                'vector_backend' : 'chromadb',
                'chroma_dir' : str(self.settings.chroma_dir),
                'document_id' : document_id,
                'document_version' : document_version,
                'embedding_model' : embedding_model,
                'chunk_count' : chunk_count,
                'chapter_count' : chapter_count
,            },
            self.manifest_path
        )

    def load_manifest(self) -> dict | None:
        return load_json(self.manifest_path) if self.manifest_path.exists() else None