from __future__ import annotations

from pathlib import Path

from .exceptions import (
    DocumentNotFoundError,
    EmptyDocumentError,
)
from .hashing import compute_sha256
from .mime import detect_mime
from .models import DocumentMetadata


class DocumentAnalyzer:
    def analyze(
        self,
        file_path: str | Path,
        *,
        source: str = "manual",
        access_level: str = "personnel",
        original_filename: str | None = None,
    ) -> DocumentMetadata:
        path = Path(file_path).resolve()

        if not path.is_file():
            raise DocumentNotFoundError(
                f"Document introuvable : {path}"
            )

        size_bytes = path.stat().st_size

        if size_bytes == 0:
            raise EmptyDocumentError(
                f"Le document est vide : {path.name}"
            )

        return DocumentMetadata(
            filename=path.name,
            original_filename=original_filename or path.name,
            path=path,
            mime_type=detect_mime(path),
            sha256=compute_sha256(path),
            size_bytes=size_bytes,
            title=path.stem,
            source=source,
            access_level=access_level,
        )