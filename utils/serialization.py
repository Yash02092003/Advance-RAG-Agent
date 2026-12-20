import json
from pathlib import Path
from typing import Any, Iterable
from utils.file_utils import atomic_write_text

SCHEMA_VERSION = '1.0'

def save_json(data: dict[str, Any], path: str | Path) -> None:
    atomic_write_text(path, json.dumps({
        'schema_version' : SCHEMA_VERSION,
        **data
    }, indent=2, ensure_ascii=False))

def load_json(path: str | Path) -> dict[str, Any]:
    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError(f'Expected JSON object in {path}')
    return data

def save_jsonl(records: Iterable[dict[str, Any]], path: str | Path) -> None:
    lines = [json.dumps({'schema_version' : SCHEMA_VERSION, **rec}, ensure_ascii=False) for rec in records]
    atomic_write_text(path, '\n'.join(lines) + ('\n' if lines else ""))

def load_jsonl(path: str | Path) -> list[dict[str, Any]]:
    records = []
    with open(path, 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip():
                records.append(json.loads(line))
    return records