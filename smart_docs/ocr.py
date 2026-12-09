"""Adapter: the rest of the code talks to OcrEngine; Tesseract has a different interface."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol


class OcrEngine(Protocol):
    def extract_text(self, path: Path) -> str: ...


class TesseractAdapter:
    """Adapts pytesseract to ``OcrEngine.extract_text(path)``.

    pytesseract wants a PIL ``Image`` and a language string: ``pytesseract.image_to_string(image, lang=...)``.
    The adapter opens the file with Pillow, calls Tesseract and strips the result, so the rest of the
    code never sees pytesseract. Replacing Tesseract with another OCR means writing one more adapter.
    """

    def __init__(self, lang: str = "eng+ukr"):
        self.lang = lang

    def extract_text(self, path: Path) -> str:
        # Imported here so that the rest of the package works (and is testable) without them.
        import pytesseract
        from PIL import Image

        with Image.open(path) as image:
            return pytesseract.image_to_string(image, lang=self.lang).strip()
