"""Factory: choose the Document class by file extension. New formats are registered, not hard-coded."""

from __future__ import annotations

from pathlib import Path
from typing import Callable

from smart_docs.document import Document, ImageDocument, TextDocument
from smart_docs.ocr import OcrEngine, TesseractAdapter

Creator = Callable[[Path], Document]


class DocumentFactory:
    """.txt/.md -> TextDocument; .png/.jpg/.jpeg/.tif/.tiff -> ImageDocument with the factory's OCR
    (TesseractAdapter if none is given); anything else -> ValueError.

    The choice is a registry (extension -> creator) instead of an if/elif chain, so a new format is
    added with ``register`` and this class is not edited (Open/Closed principle).
    """

    def __init__(self, ocr: OcrEngine | None = None):
        self.ocr = ocr if ocr is not None else TesseractAdapter()
        self._registry: dict[str, Creator] = {}
        for extension in (".txt", ".md"):
            self.register(extension, TextDocument)
        for extension in (".png", ".jpg", ".jpeg", ".tif", ".tiff"):
            self.register(extension, lambda path: ImageDocument(path, self.ocr))

    def register(self, extension: str, creator: Creator) -> None:
        if not extension.startswith("."):
            extension = "." + extension
        self._registry[extension.lower()] = creator

    def create(self, path: str | Path) -> Document:
        path = Path(path)
        creator = self._registry.get(path.suffix.lower())
        if creator is None:
            raise ValueError(f"unsupported file type: {path.suffix!r} ({path.name})")
        return creator(path)
