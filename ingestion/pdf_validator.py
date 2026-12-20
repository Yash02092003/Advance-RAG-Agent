from dataclasses import dataclass
from pathlib import Path
import fitz

@dataclass
class ValidationReport:
    is_valid: bool
    path: str
    page_count: int = 0
    file_size_bytes: int = 0
    is_encrypter: bool = False
    is_likely_scanned: bool = False
    error: str | None = None

def validate_pdf(path: str | Path, max_size_mb: float = 200.0) -> ValidationReport:
    p = Path(path)
    if not p.exists() or not p.is_file():
        return ValidationReport(False, str(p), error='File does not exists')

    if p.suffix.lower() != '.pdf':
        return ValidationReport(False, str(p), error=f'Unsupported extension: {p.suffix}')

    size = p.stat().st_size
    if size == 0 or size > max_size_mb * 1024 * 1024:
        return ValidationReport(False, str(p), file_size_bytes=size, error='Invalid File size.')

    try:
        with fitz.open(p) as doc:
            if doc.is_encrypted:
                return ValidationReport(False, str(p), file_size_bytes=size, is_encrypter=True, error='PDF is encrypted. ')
            if doc.page_count == 0:
                return ValidationReport(False, str(p), file_size_bytes=size, error='PDF has zero pages')
            text_chars = sum(len(doc[i].get_text('text').strip()) for i in range(min(doc.page_count, 5)))
            return ValidationReport(True, str(p), doc.page_count, size, False, text_chars < 50)
    except Exception as exc:
        return ValidationReport(False, str(p), file_size_bytes=size, error=f'Failed to open PDF: {exc}')