from __future__ import annotations

from hashlib import sha256
from pathlib import Path

from .exceptions import DocumentNotFoundError


def compute_sha256(
    file_path: Path,
    chunk_size: int = 1024 * 1024,
) -> str:
    if not file_path.is_file():
        raise DocumentNotFoundError(
            f"Document introuvable : {file_path}"
        )

    digest = sha256()

    with file_path.open("rb") as stream:
        while chunk := stream.read(chunk_size):
            digest.update(chunk)

    return digest.hexdigest()