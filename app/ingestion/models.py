from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from uuid import UUID, uuid4


@dataclass(slots=True)
class DocumentMetadata:
    id: UUID = field(default_factory=uuid4)

    filename: str = ""
    original_filename: str = ""
    path: Path | None = None

    mime_type: str = "application/octet-stream"
    sha256: str = ""
    size_bytes: int = 0

    page_count: int = 0
    language: str = "unknown"
    
    extracted_text: str = ""

    native_text_page_count: int = 0
    scanned_page_count: int = 0

    is_fully_scanned: bool = False
    is_partially_scanned: bool = False

    title: str = ""
    author: str | None = None
    summary: str | None = None
    keywords: list[str] = field(default_factory=list)

    source: str = "manual"
    access_level: str = "personnel"

    version: int = 1
    previous_version_id: UUID | None = None

    created_at: datetime = field(
        default_factory=lambda: datetime.now(UTC)
    )
    indexed_at: datetime | None = None

    status: str = "analyzed"