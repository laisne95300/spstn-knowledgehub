class IngestionError(Exception):
    """Erreur générale pendant l'ingestion documentaire."""


class DocumentNotFoundError(IngestionError):
    """Le document demandé n'existe pas."""


class UnsupportedDocumentError(IngestionError):
    """Le type de document n'est pas pris en charge."""


class EmptyDocumentError(IngestionError):
    """Le document est vide."""


class PdfExtractionError(IngestionError):
    """Une erreur est survenue pendant l'extraction d'un PDF."""