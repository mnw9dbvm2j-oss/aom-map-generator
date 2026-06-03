from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from map_schema import MapData, ObjectPoint, PlayerStart, Zone


EXAMPLE_CORRECTIONS: dict[str, Any] = {
    "player_starts": [{"player": 1, "x": 20, "y": 50}, {"player": 2, "x": 80, "y": 50}],
    "add_gold_mines": [{"name": "manual gold", "x": 50, "y": 50, "count": 1}],
    "remove_gold_mines": [],
    "add_forests": [{"name": "manual forest", "x": 30, "y": 30, "radius": 8, "kind": "forest"}],
    "remove_forests": [],
    "add_water": [{"name": "manual water", "x": 50, "y": 20, "radius": 7, "kind": "lake"}],
    "remove_water": [],
    "add_settlements": [{"name": "manual settlement", "x": 65, "y": 55, "count": 1}],
    "remove_settlements": [],
    "add_animals": [{"name": "manual hunt", "x": 25, "y": 45, "count": 2}],
    "remove_animals": [],
    "add_chokepoints": [{"name": "manual choke", "x": 50, "y": 50, "radius": 5, "kind": "chokepoint"}],
    "center": {"x": 50, "y": 50, "radius": 8},
}


class UserCorrections:
    def __init__(self, path: Path) -> None:
        self.path = path

    def ensure_example(self) -> Path:
        if not self.path.exists():
            self.save(EXAMPLE_CORRECTIONS)
        return self.path

    def load(self) -> dict[str, Any]:
        if not self.path.exists():
            return {}
        try:
            return json.loads(self.path.read_text(encoding="utf-8"))
        except Exception:
            return {}

    def save(self, corrections: dict[str, Any]) -> Path:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(corrections, ensure_ascii=False, indent=2), encoding="utf-8")
        return self.path

    def apply(self, data: MapData) -> list[str]:
        corrections = self.load()
        if not corrections:
            return []
        notes: list[str] = []
        if corrections.get("player_starts"):
            data.player_starts = [PlayerStart(**item) for item in corrections["player_starts"]]
            notes.append("user_corrections.json의 시작 위치를 자동 분석보다 우선 반영했습니다.")
        self._remove_by_name(data.gold_mines, corrections.get("remove_gold_mines", []))
        self._remove_by_name(data.forests, corrections.get("remove_forests", []))
        self._remove_by_name(data.water, corrections.get("remove_water", []))
        self._remove_by_name(data.settlements, corrections.get("remove_settlements", []))
        self._remove_by_name(data.animals, corrections.get("remove_animals", []))
        data.gold_mines.extend(ObjectPoint(**item) for item in corrections.get("add_gold_mines", []))
        data.forests.extend(Zone(**item) for item in corrections.get("add_forests", []))
        data.water.extend(Zone(**item) for item in corrections.get("add_water", []))
        data.settlements.extend(ObjectPoint(**item) for item in corrections.get("add_settlements", []))
        data.animals.extend(ObjectPoint(**item) for item in corrections.get("add_animals", []))
        data.chokepoints.extend(Zone(**item) for item in corrections.get("add_chokepoints", []))
        if corrections.get("center"):
            center = corrections["center"]
            data.chokepoints.append(Zone("manual center contest", center.get("x", 50), center.get("y", 50), center.get("radius", 8), "chokepoint", "수동 중앙 교전 지역"))
        notes.append("수동 보정 데이터를 적용했습니다.")
        return notes

    def _remove_by_name(self, items: list[Any], names: list[str]) -> None:
        if not names:
            return
        blocked = set(names)
        items[:] = [item for item in items if getattr(item, "name", "") not in blocked]
