import hashlib
import uuid
from pathlib import Path

def _stable_hash(namespace: str, *parts: str) -> str:
    payload = '|'.join([namespace, *(str(p) for p in parts)])
    return f'{namespace}_{hashlib.sha256(payload.encode('utf-8')).hexdigest()[:16]}'

def make_document_id(file_path: str | Path) -> str:
    return _stable_hash('doc' , Path(file_path).name)

def make_document_version(file_path: str | Path) -> str:
    hasher = hashlib.sha256()
    with open(file_path, 'rb') as f:
        for block in iter(lambda: f.read(65536) , b""):
            hasher.update(block)

    return f'v_{hasher.hexdigest()[:12]}'

def make_chapter_id(document_id: str, document_version: str, chapter_index: int, title: str) -> str:
    return _stable_hash('ch' , document_id, document_version, str(chapter_index) , title.strip().lower())

def make_chunk_id(document_id: str, document_version: str, chapter_id: str, page_start: int, page_end: int, chunk_index: int)-> str:
    return _stable_hash('chk', document_id, document_version, chapter_id, f'{page_start}-{page_end}', str(chunk_index))

def make_vector_int_id(source_id: str) -> int:
    digest = hashlib.sha256(source_id.encode('utf-8')).digest()
    return int.from_bytes(digest[:8], byteorder='big', signed=False) & ((1 << 63) - 1)

def make_runtime_id(prefix: str = 'rt') -> str:
    return f'{prefix}_{uuid.uuid4().hex[:12]}'