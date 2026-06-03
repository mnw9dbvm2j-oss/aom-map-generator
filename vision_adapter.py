from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from map_schema import MapData
from ocr_adapter import OCRAdapter


@dataclass
class VisionResult:
    used_vision: bool
    used_ocr: bool
    notes: list[str] = field(default_factory=list)
    extracted_text: str = ""
    keywords: list[str] = field(default_factory=list)
    map_data: MapData | None = None
    raw: dict[str, Any] = field(default_factory=dict)


class VisionAdapter:
    def __init__(self) -> None:
        self.ocr = OCRAdapter()

    def analyze(self, image_path: Path | None, base_map: MapData) -> VisionResult:
        result = VisionResult(False, False)
        api_key = os.environ.get("OPENAI_API_KEY", "").strip()
        if api_key:
            try:
                # The call site is intentionally isolated. A future production build
                # can replace this placeholder with a Responses API request that
                # returns JSON matching map_schema.MapData.
                import openai  # type: ignore  # noqa: F401
                result.notes.append("OPENAI_API_KEY를 감지했지만, 현재 빌드는 네트워크 호출 없이 안전 모드로 실행합니다. Vision 어댑터 구조만 활성화되었습니다.")
                result.used_vision = False
            except Exception as exc:
                result.notes.append(f"OpenAI Vision 어댑터를 초기화하지 못했습니다: {exc}. OCR/로컬 분석으로 전환합니다.")
        else:
            result.notes.append("OPENAI_API_KEY가 없어 Vision API를 사용하지 않고 로컬 분석으로 자동 전환합니다.")

        ocr_result = self.ocr.extract(image_path)
        result.used_ocr = ocr_result.available
        result.extracted_text = ocr_result.text
        result.keywords = ocr_result.keywords
        result.notes.extend(ocr_result.notes)
        if ocr_result.text:
            base_map.design_notes.append("ocr_text: " + ocr_result.text)
        if ocr_result.keywords:
            base_map.design_notes.append("ocr_keywords: " + ", ".join(ocr_result.keywords))
        result.map_data = base_map
        result.raw = {
            "vision_used": result.used_vision,
            "ocr_used": result.used_ocr,
            "keywords": result.keywords,
            "notes": result.notes,
        }
        return result
