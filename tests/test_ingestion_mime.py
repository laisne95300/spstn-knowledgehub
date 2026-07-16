from app.ingestion.mime import detect_mime


def test_detect_text_mime(tmp_path):
    file_path = tmp_path / "document.txt"
    file_path.write_text("SPSTN", encoding="utf-8")

    assert detect_mime(file_path) == "text/plain"


def test_detect_odt_mime(tmp_path):
    file_path = tmp_path / "document.odt"
    file_path.write_bytes(b"test")

    assert (
        detect_mime(file_path)
        == "application/vnd.oasis.opendocument.text"
    )


def test_unknown_mime(tmp_path):
    file_path = tmp_path / "document.inconnu"
    file_path.write_bytes(b"test")

    assert detect_mime(file_path) == "application/octet-stream"