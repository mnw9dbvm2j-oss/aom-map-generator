from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


PRESETS: dict[str, dict[str, float]] = {
    "hand_drawn": {
        "water_tolerance": 42,
        "forest_tolerance": 45,
        "mountain_tolerance": 38,
        "road_tolerance": 40,
        "gold_tolerance": 50,
        "player_tolerance": 50,
        "settlement_tolerance": 45,
        "noise_removal": 35,
        "min_area": 12,
        "coordinate_correction": 45,
    },
    "color_strategy": {
        "water_tolerance": 28,
        "forest_tolerance": 28,
        "mountain_tolerance": 30,
        "road_tolerance": 30,
        "gold_tolerance": 35,
        "player_tolerance": 35,
        "settlement_tolerance": 32,
        "noise_removal": 45,
        "min_area": 18,
        "coordinate_correction": 35,
    },
    "game_screenshot": {
        "water_tolerance": 22,
        "forest_tolerance": 24,
        "mountain_tolerance": 24,
        "road_tolerance": 24,
        "gold_tolerance": 26,
        "player_tolerance": 26,
        "settlement_tolerance": 26,
        "noise_removal": 55,
        "min_area": 24,
        "coordinate_correction": 25,
    },
    "black_white": {
        "water_tolerance": 15,
        "forest_tolerance": 15,
        "mountain_tolerance": 55,
        "road_tolerance": 55,
        "gold_tolerance": 15,
        "player_tolerance": 15,
        "settlement_tolerance": 15,
        "noise_removal": 60,
        "min_area": 20,
        "coordinate_correction": 35,
    },
    "text_heavy": {
        "water_tolerance": 35,
        "forest_tolerance": 35,
        "mountain_tolerance": 35,
        "road_tolerance": 35,
        "gold_tolerance": 42,
        "player_tolerance": 42,
        "settlement_tolerance": 42,
        "noise_removal": 65,
        "min_area": 26,
        "coordinate_correction": 40,
    },
    "symmetric_balance": {
        "water_tolerance": 30,
        "forest_tolerance": 30,
        "mountain_tolerance": 32,
        "road_tolerance": 32,
        "gold_tolerance": 38,
        "player_tolerance": 38,
        "settlement_tolerance": 38,
        "noise_removal": 45,
        "min_area": 18,
        "coordinate_correction": 70,
    },
}


@dataclass
class AnalysisTuning:
    preset: str = "hand_drawn"
    water_tolerance: float = 42
    forest_tolerance: float = 45
    mountain_tolerance: float = 38
    road_tolerance: float = 40
    gold_tolerance: float = 50
    player_tolerance: float = 50
    settlement_tolerance: float = 45
    noise_removal: float = 35
    min_area: float = 12
    coordinate_correction: float = 45
    notes: list[str] = field(default_factory=list)

    @classmethod
    def from_preset(cls, preset: str) -> "AnalysisTuning":
        values = PRESETS.get(preset, PRESETS["hand_drawn"])
        return cls(preset=preset, **values)

    @classmethod
    def load(cls, path: Path) -> "AnalysisTuning":
        if not path.exists():
            return cls.from_preset("hand_drawn")
        data = json.loads(path.read_text(encoding="utf-8"))
        allowed = {field.name for field in cls.__dataclass_fields__.values()}  # type: ignore[attr-defined]
        return cls(**{key: value for key, value in data.items() if key in allowed})

    def save(self, path: Path) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(asdict(self), ensure_ascii=False, indent=2), encoding="utf-8")
        return path

    def min_ratio(self) -> float:
        return max(0.001, min(0.08, self.min_area / 1000.0))

    def object_min_ratio(self) -> float:
        return max(0.0008, self.min_ratio() * 0.25)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
