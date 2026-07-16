import pytest

from app.ingestion import DocumentAnalyzer
from app.ingestion.exceptions import (
    DocumentNotFoundError,
    EmptyDocumentError,
)


def test_analyze_document(tmp_path):
    file_path = tmp_path / "procedure.txt"
    file_path.write_text(
        "Procédure de prévention SPSTN",
        encoding="utf-8",
    )

    analyzer = DocumentAnalyzer()

    metadata = analyzer.analyze(
        file_path,
        source="manual",
        access_level="personnel",
    )

    assert metadata.filename == "procedure.txt"
    assert metadata.original_filename == "procedure.txt"
    assert metadata.title == "procedure"
    assert metadata.mime_type == "text/plain"
    assert metadata.size_bytes > 0
    assert len(metadata.sha256) == 64
    assert metadata.source == "manual"
    assert metadata.access_level == "personnel"
    assert metadata.status == "analyzed"


def test_missing_document():
    analyzer = DocumentAnalyzer()

    with pytest.raises(DocumentNotFoundError):
        analyzer.analyze("document-inexistant.pdf")


def test_empty_document(tmp_path):
    file_path = tmp_path / "vide.txt"
    file_path.touch()

    analyzer = DocumentAnalyzer()

    with pytest.raises(EmptyDocumentError):
        analyzer.analyze(file_path)