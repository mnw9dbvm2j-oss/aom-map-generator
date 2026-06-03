from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from map_schema import MapData
from ocr_adapter import OCRAdapter


@dataclass
class MapIntent:
    summary: str = "local fallback interpretation"
    terrain_intent: list[str] = field(default_factory=list)
    strategic_notes: list[str] = field(default_factory=list)
    arrows: list[dict[str, Any]] = field(default_factory=list)
    labels: list[str] = field(default_factory=list)
    balance_requirements: list[str] = field(default_factory=list)
    requested_features: dict[str, bool] = field(default_factory=dict)
    confidence: float = 0.35
    used_vision_ai: bool = False
    used_ocr: bool = False
    notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class VisionMapInterpreter:
    def __init__(self) -> None:
        self.ocr = OCRAdapter()

    def interpret(self, image_path: Path | None, notes: str, data: MapData) -> MapIntent:
        intent = MapIntent()
        intent.notes.append("MapIntent JSON은 generated_map.json의 validation.map_intent에도 저장됩니다.")
        api_key = os.environ.get("OPENAI_API_KEY", "").strip()
        if api_key:
            intent.notes.append("OPENAI_API_KEY를 감지했습니다. 현재 빌드는 네트워크 호출 없이 로컬 안전 해석을 사용합니다.")
        else:
            intent.notes.append("OPENAI_API_KEY가 없어 Vision AI는 로컬 fallback으로 동작합니다.")

        ocr = self.ocr.extract(image_path)
        intent.used_ocr = ocr.available
        intent.labels.extend(ocr.keywords)
        if ocr.text:
            intent.labels.append(ocr.text)
        intent.notes.extend(ocr.notes)

        combined = "\n".join([notes, "\n".join(data.design_notes), ocr.text]).lower()
        intent.requested_features = {
            "water": any(token in combined for token in ["물", "강", "호수", "바다", "water", "river", "lake", "sea"]),
            "forest": any(token in combined for token in ["숲", "forest", "wood"]),
            "gold": any(token in combined for token in ["금광", "gold"]),
            "food": any(token in combined for token in ["사냥", "사냥감", "hunt", "food"]),
            "settlement": any(token in combined for token in ["정착지", "settlement", "town"]),
            "chokepoint": any(token in combined for token in ["병목", "choke", "pass", "길"]),
            "center": any(token in combined for token in ["중앙", "center", "middle"]),
            "central_strongpoint": any(token in combined for token in ["중앙 거점", "중앙기지", "central strongpoint", "central hub"]),
            "bridge": any(token in combined for token in ["다리", "bridge", "crossing"]),
            "waterway_crossing": any(token in combined for token in ["수로 교차", "수로 교차점", "waterway crossing", "river crossing"]),
            "mountain_range": any(token in combined for token in ["산맥", "산", "절벽", "고지대", "mountain", "ridge", "cliff", "highland"]),
            "expansion": any(token in combined for token in ["확장", "확장 지역", "멀티", "expansion"]),
            "four_player_symmetry": any(token in combined for token in ["4인 대칭", "4 player symmetry", "four player symmetry", "4v4", "2v2"]),
            "team_balance": any(token in combined for token in ["공평", "균형", "팀전", "balance", "fair", "2v2", "3v3", "4v4"]),
        }
        if intent.requested_features["center"] or intent.requested_features["central_strongpoint"]:
            intent.strategic_notes.append("중앙 지역을 교전/보상 축으로 유지합니다.")
        if intent.requested_features["bridge"] or intent.requested_features["waterway_crossing"]:
            intent.strategic_notes.append("수로 교차점과 다리를 병목 구조로 반영합니다.")
        if intent.requested_features["mountain_range"]:
            intent.terrain_intent.append("mountain_range")
        if intent.requested_features["expansion"]:
            intent.strategic_notes.append("확장 지역을 별도 거점으로 반영합니다.")
        if intent.requested_features["team_balance"]:
            intent.balance_requirements.append("팀전 거리와 자원 접근성을 대칭적으로 유지합니다.")
        if data.water:
            intent.terrain_intent.append(f"water_zones:{len(data.water)}")
        if data.forests:
            intent.terrain_intent.append(f"forest_zones:{len(data.forests)}")
        if data.chokepoints:
            intent.terrain_intent.append(f"chokepoints:{len(data.chokepoints)}")
        intent.confidence = 0.55 if image_path and image_path.exists() else 0.35
        return intent

    def write(self, intent: MapIntent, output_path: Path) -> Path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(intent.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
        return output_path
