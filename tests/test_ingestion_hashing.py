from hashlib import sha256

from app.ingestion.hashing import compute_sha256


def test_compute_sha256(tmp_path):
    file_path = tmp_path / "document.txt"
    content = b"SPSTN KnowledgeHub"
    file_path.write_bytes(content)

    result = compute_sha256(file_path)

    assert result == sha256(content).hexdigest()
    assert len(result) == 64