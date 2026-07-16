from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import pymupdf

from .exceptions import (
    DocumentNotFoundError,
    EmptyDocumentError,
    IngestionError,
    UnsupportedDocumentError,
)


@dataclass(slots=True)
class PdfPageContent:
    page_number: int
    text: str
    character_count: int
    image_count: int
    is_probably_scanned: bool


@dataclass(slots=True)
class PdfExtractionResult:
    page_count: int
    text: str
    pages: list[PdfPageContent] = field(default_factory=list)

    native_text_page_count: int = 0
    scanned_page_count: int = 0

    is_fully_scanned: bool = False
    is_partially_scanned: bool = False

    title: str | None = None
    author: str | None = None
    subject: str | None = None
    keywords: str | None = None


class PdfExtractor:
    """
    Extraction du texte natif et des métadonnées d'un fichier PDF.

    Cette classe n'effectue pas encore l'OCR. Elle détecte uniquement les
    pages qui devront probablement être envoyées au moteur OCR.
    """

    def __init__(
        self,
        *,
        minimum_text_characters: int = 40,
    ) -> None:
        if minimum_text_characters < 0:
            raise ValueError(
                "minimum_text_characters doit être positif."
            )

        self.minimum_text_characters = minimum_text_characters

    def extract(
        self,
        file_path: str | Path,
    ) -> PdfExtractionResult:
        path = Path(file_path).resolve()

        if not path.is_file():
            raise DocumentNotFoundError(
                f"Document PDF introuvable : {path}"
            )

        if path.suffix.lower() != ".pdf":
            raise UnsupportedDocumentError(
                f"Le fichier n'est pas un PDF : {path.name}"
            )

        try:
            document = pymupdf.open(path)
        except Exception as exc:
            raise IngestionError(
                f"Impossible d'ouvrir le PDF {path.name} : {exc}"
            ) from exc

        try:
            if document.needs_pass:
                raise IngestionError(
                    f"Le PDF {path.name} est protégé par un mot de passe."
                )

            if document.page_count == 0:
                raise EmptyDocumentError(
                    f"Le PDF {path.name} ne contient aucune page."
                )

            pages: list[PdfPageContent] = []
            complete_text: list[str] = []

            native_text_page_count = 0
            scanned_page_count = 0

            for page_index in range(document.page_count):
                page = document.load_page(page_index)

                native_text = page.get_text("text").strip()
                character_count = len(native_text)

                image_count = len(page.get_images(full=True))

                is_probably_scanned = self._is_probably_scanned(
                    character_count=character_count,
                    image_count=image_count,
                )

                if is_probably_scanned:
                    scanned_page_count += 1
                else:
                    native_text_page_count += 1

                page_number = page_index + 1

                pages.append(
                    PdfPageContent(
                        page_number=page_number,
                        text=native_text,
                        character_count=character_count,
                        image_count=image_count,
                        is_probably_scanned=is_probably_scanned,
                    )
                )

                if native_text:
                    complete_text.append(
                        f"--- Page {page_number} ---\n{native_text}"
                    )

            metadata = document.metadata or {}

            page_count = document.page_count

            return PdfExtractionResult(
                page_count=page_count,
                text="\n\n".join(complete_text),
                pages=pages,
                native_text_page_count=native_text_page_count,
                scanned_page_count=scanned_page_count,
                is_fully_scanned=scanned_page_count == page_count,
                is_partially_scanned=(
                    0 < scanned_page_count < page_count
                ),
                title=self._clean_metadata(metadata.get("title")),
                author=self._clean_metadata(metadata.get("author")),
                subject=self._clean_metadata(metadata.get("subject")),
                keywords=self._clean_metadata(metadata.get("keywords")),
            )
        finally:
            document.close()

    def _is_probably_scanned(
        self,
        *,
        character_count: int,
        image_count: int,
    ) -> bool:
        """
        Une page est considérée comme probablement scannée lorsque très peu
        de texte natif est disponible.

        La présence d'images renforce le diagnostic, mais une page sans image
        explicite peut également être scannée selon la structure du PDF.
        """
        if character_count >= self.minimum_text_characters:
            return False

        return image_count > 0 or character_count == 0

    @staticmethod
    def _clean_metadata(
        value: object,
    ) -> str | None:
        if not isinstance(value, str):
            return None

        cleaned = value.strip()

        return cleaned or None