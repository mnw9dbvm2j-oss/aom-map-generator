from __future__ import annotations

from pathlib import Path

from ocr_adapter import OCRAdapter


class TextExtractor:
    """Extract sidecar text and optional OCR text without failing the app."""

    def __init__(self, template_dir: Path) -> None:
        self.template_dir = template_dir
        self.ocr = OCRAdapter()

    def extract(self, image_path: Path | None) -> str:
        if image_path is None:
            return ""
        sidecar = image_path.with_suffix(".txt")
        parts: list[str] = []
        if sidecar.exists():
            parts.append(sidecar.read_text(encoding="utf-8").strip())
        ocr = self.ocr.extract(image_path)
        if ocr.text:
            parts.append(ocr.text)
        if ocr.keywords:
            parts.append(" ".join(ocr.keywords))
        return "\n".join(part for part in parts if part)
