import os
import tempfile
from pathlib import Path

def ensure_dir(path: str | Path) -> Path:
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return True

def validate_file_exists(path: str | Path, expected_ext: str | None = None) -> Path:
    p = Path(path).resolve()
    if not p.exists() or not p.is_file():
        raise FileNotFoundError(f'File not Found : {p}')
    if expected_ext and p.suffix.lower() != expected_ext.lower():
        raise ValueError(f'Expected extension \'{expected_ext}\' , got \'{p.suffix}\'')

def atomic_write_bytes(path: str | Path , data: bytes) -> None:
    target = Path(path).resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=target.parent, prefix=f'.{target.name}.tmp')
    try:
        with os.fdopen(fd=fd, mode='wb') as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, target)
    except Exception as e:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        raise


def atomic_write_text(path: str | Path, text : str , encoding: str = 'utf-8') -> None:
    atomic_write_bytes(path, text.encode(encoding))