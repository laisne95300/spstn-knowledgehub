from __future__ import annotations

import pymupdf
import pytest

from app.ingestion import DocumentAnalyzer, PdfExtractor
from app.ingestion.exceptions import (
    DocumentNotFoundError,
    UnsupportedDocumentError,
)


def create_text_pdf(
    file_path,
    *,
    page_count: int = 2,
) -> None:
    document = pymupdf.open()

    try:
        for page_number in range(1, page_count + 1):
            page = document.new_page()

            page.insert_text(
                (72, 72),
                (
                    f"Page {page_number} - Procédure SPSTN "
                    "relative à la prévention des risques professionnels."
                ),
                fontsize=12,
            )

        document.set_metadata(
            {
                "title": "Procédure de prévention",
                "author": "SPSTN",
                "subject": "Prévention",
                "keywords": "prévention, procédure, SPSTN",
            }
        )

        document.save(file_path)
    finally:
        document.close()


def create_blank_pdf(
    file_path,
) -> None:
    document = pymupdf.open()

    try:
        document.new_page()
        document.save(file_path)
    finally:
        document.close()


def test_extract_native_pdf(tmp_path):
    file_path = tmp_path / "procedure.pdf"

    create_text_pdf(
        file_path,
        page_count=2,
    )

    extractor = PdfExtractor(
        minimum_text_characters=20,
    )

    result = extractor.extract(file_path)

    assert result.page_count == 2
    assert result.native_text_page_count == 2
    assert result.scanned_page_count == 0
    assert result.is_fully_scanned is False
    assert result.is_partially_scanned is False

    assert "Procédure SPSTN" in result.text

    assert result.title == "Procédure de prévention"
    assert result.author == "SPSTN"


def test_blank_pdf_is_detected_as_scanned_candidate(tmp_path):
    file_path = tmp_path / "scan.pdf"

    create_blank_pdf(file_path)

    extractor = PdfExtractor()

    result = extractor.extract(file_path)

    assert result.page_count == 1
    assert result.scanned_page_count == 1
    assert result.native_text_page_count == 0
    assert result.is_fully_scanned is True


def test_document_analyzer_enriches_pdf(tmp_path):
    file_path = tmp_path / "procedure.pdf"

    create_text_pdf(file_path)

    analyzer = DocumentAnalyzer()

    metadata = analyzer.analyze(file_path)

    assert metadata.page_count == 2
    assert metadata.title == "Procédure de prévention"
    assert metadata.author == "SPSTN"
    assert "Procédure SPSTN" in metadata.extracted_text
    assert metadata.scanned_page_count == 0


def test_missing_pdf():
    extractor = PdfExtractor()

    with pytest.raises(DocumentNotFoundError):
        extractor.extract("document-inexistant.pdf")


def test_reject_non_pdf(tmp_path):
    file_path = tmp_path / "document.txt"
    file_path.write_text("SPSTN", encoding="utf-8")

    extractor = PdfExtractor()

    with pytest.raises(UnsupportedDocumentError):
        extractor.extract(file_path)