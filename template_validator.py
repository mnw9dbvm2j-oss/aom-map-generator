from __future__ import annotations

from pathlib import Path


class TemplateValidator:
    REQUIRED_OBJECTS = {
        "starting_settlement": "Settlement Level 1",
        "starting_tower": "tower",
        "starting_food": "chicken",
        "gold_mine": "Gold mine",
        "huntable": "deer",
        "settlement": "Settlement",
        "relic": "relic",
    }
    REQUIRED_TERRAINS = {
        "base_land": "GrassA",
        "hill": "GrassDirt25",
        "forest_floor": "ForestFloorPine",
        "forest_type": "oak forest",
        "road": "RoadA",
        "water": "Greek River",
    }

    def __init__(self, template_dir: Path) -> None:
        self.template_dir = template_dir

    def validate_and_repair(self) -> list[str]:
        changes: list[str] = []
        changes.extend(self._validate_file("aom_objects.txt", self.REQUIRED_OBJECTS))
        changes.extend(self._validate_file("aom_terrains.txt", self.REQUIRED_TERRAINS))
        return changes

    def _validate_file(self, file_name: str, required: dict[str, str]) -> list[str]:
        path = self.template_dir / file_name
        values = self._load(path)
        changes: list[str] = []
        for key, fallback in required.items():
            if not values.get(key, "").strip():
                values[key] = fallback
                changes.append(f"{file_name}: 누락된 {key} 값을 안전 기본값 '{fallback}'로 보정했습니다.")
        path.parent.mkdir(parents=True, exist_ok=True)
        lines = [f"{key}={value}" for key, value in values.items()]
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return changes

    def _load(self, path: Path) -> dict[str, str]:
        values: dict[str, str] = {}
        if not path.exists():
            return values
        for raw_line in path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip()
        return values
