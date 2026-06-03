from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


KEYWORDS = [
    "중앙",
    "금광",
    "숲",
    "사냥감",
    "정착지",
    "유물",
    "방어",
    "공격",
    "병목",
    "확장",
    "고지대",
    "저지대",
    "강",
    "호수",
    "바다",
    "공평",
    "균형",
    "위험",
    "보상",
    "팀전",
    "1v1",
    "2v2",
    "3v3",
    "4v4",
    "center",
    "gold",
    "forest",
    "hunt",
    "settlement",
    "relic",
    "defense",
    "attack",
    "choke",
    "expand",
    "river",
    "lake",
    "sea",
    "fair",
    "balance",
    "risk",
    "reward",
]


@dataclass
class OCRResult:
    available: bool
    text: str = ""
    keywords: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


class OCRAdapter:
    def extract(self, image_path: Path | None) -> OCRResult:
        if image_path is None:
            return OCRResult(False, notes=["이미지가 없어 OCR을 건너뛰고 로컬 분석으로 진행합니다."])
        try:
            import pytesseract  # type: ignore
            from PIL import Image
        except Exception:
            return OCRResult(False, notes=["pytesseract가 설치되어 있지 않아 OCR 사용 불가, 로컬 분석으로 진행합니다."])

        try:
            image = Image.open(image_path)
            text = pytesseract.image_to_string(image, lang="kor+eng")
            keywords = self.keywords_from_text(text)
            return OCRResult(True, text=text.strip(), keywords=keywords, notes=["OCR 분석을 사용했습니다."])
        except Exception as exc:
            return OCRResult(False, notes=[f"OCR 분석 실패: {exc}. 로컬 분석으로 진행합니다."])

    def keywords_from_text(self, text: str) -> list[str]:
        lowered = text.lower()
        found = []
        for keyword in KEYWORDS:
            if keyword.lower() in lowered and keyword not in found:
                found.append(keyword)
        return found
