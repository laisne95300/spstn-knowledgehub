from __future__ import annotations

from pathlib import Path

from .exceptions import (
    DocumentNotFoundError,
    EmptyDocumentError,
)
from .hashing import compute_sha256
from .mime import detect_mime
from .models import DocumentMetadata
from .pdf import PdfExtractor


class DocumentAnalyzer:
    def __init__(
        self,
        *,
        pdf_extractor: PdfExtractor | None = None,
    ) -> None:
        self.pdf_extractor = pdf_extractor or PdfExtractor()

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

        metadata = DocumentMetadata(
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

        if path.suffix.lower() == ".pdf":
            self._enrich_pdf_metadata(
                metadata=metadata,
                path=path,
            )

        return metadata

    def _enrich_pdf_metadata(
        self,
        *,
        metadata: DocumentMetadata,
        path: Path,
    ) -> None:
        result = self.pdf_extractor.extract(path)

        metadata.page_count = result.page_count
        metadata.extracted_text = result.text
        metadata.native_text_page_count = result.native_text_page_count
        metadata.scanned_page_count = result.scanned_page_count
        metadata.is_fully_scanned = result.is_fully_scanned
        metadata.is_partially_scanned = result.is_partially_scanned

        if result.title:
            metadata.title = result.title

        if result.author:
            metadata.author = result.author