from __future__ import annotations

import mimetypes
from pathlib import Path


CUSTOM_MIME_TYPES = {
    ".odt": "application/vnd.oasis.opendocument.text",
    ".ods": "application/vnd.oasis.opendocument.spreadsheet",
    ".odp": "application/vnd.oasis.opendocument.presentation",
}


def detect_mime(file_path: Path) -> str:
    extension = file_path.suffix.lower()

    if extension in CUSTOM_MIME_TYPES:
        return CUSTOM_MIME_TYPES[extension]

    mime_type, _ = mimetypes.guess_type(file_path.name)

    return mime_type or "application/octet-stream"