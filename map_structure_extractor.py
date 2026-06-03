from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from math import hypot
from pathlib import Path
from typing import Any

from map_schema import MapData, ObjectPoint, PlayerStart, Zone


@dataclass
class StructureFeature:
    kind: str
    name: str
    x: float
    y: float
    radius: float = 6.0
    confidence: float = 0.55
    source: str = "heuristic"
    notes: str = ""


@dataclass
class MapStructure:
    starts: list[StructureFeature] = field(default_factory=list)
    central_hubs: list[StructureFeature] = field(default_factory=list)
    waterways: list[StructureFeature] = field(default_factory=list)
    bridges: list[StructureFeature] = field(default_factory=list)
    mountain_ranges: list[StructureFeature] = field(default_factory=list)
    chokepoints: list[StructureFeature] = field(default_factory=list)
    battle_zones: list[StructureFeature] = field(default_factory=list)
    expansions: list[StructureFeature] = field(default_factory=list)
    symmetry: str = "unknown"
    notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class MapStructureExtractor:
    def extract(self, data: MapData, map_intent: object | None = None, notes: str = "") -> MapStructure:
        structure = MapStructure()
        text = self._combined_text(data, map_intent, notes)
        requested = self._requested_features(map_intent)

        for start in data.player_starts:
            structure.starts.append(StructureFeature("start", f"player {start.player}", start.x, start.y, 5.0, 0.8, "map_data"))

        if self._has(text, ["중앙", "center", "middle", "central"]) or requested.get("center") or requested.get("central_strongpoint") or data.gold_mines:
            structure.central_hubs.append(StructureFeature("central_hub", "central strongpoint", 50.0, 50.0, 10.0, 0.7, "intent", "중앙 거점"))
            structure.battle_zones.append(StructureFeature("battle_zone", "main battle zone", 50.0, 50.0, 14.0, 0.7, "intent", "주요 교전 지역"))

        if self._has(text, ["수로", "강", "하천", "river", "waterway", "canal", "crossing"]) or requested.get("water") or requested.get("waterway_crossing"):
            structure.waterways.extend(self._waterway_plan(text, data))

        if self._has(text, ["다리", "bridge", "crossing", "교차점", "교차"]) or requested.get("bridge") or structure.waterways:
            structure.bridges.extend(self._bridge_plan(text))
            for bridge in structure.bridges:
                structure.chokepoints.append(StructureFeature("chokepoint", bridge.name, bridge.x, bridge.y, 5.0, bridge.confidence, "bridge", "다리 병목"))

        if self._has(text, ["산", "산맥", "절벽", "고지대", "mountain", "ridge", "cliff", "highland"]) or requested.get("mountain_range"):
            structure.mountain_ranges.extend(self._mountain_plan(text))

        if self._has(text, ["병목", "choke", "pass", "narrow", "길목"]) or data.chokepoints:
            structure.chokepoints.extend(self._existing_chokepoints(data))

        if self._has(text, ["확장", "expansion", "멀티", "앞마당"]) or requested.get("expansion"):
            structure.expansions.extend(self._expansion_plan(data))
        elif data.players >= 2:
            structure.expansions.extend(self._expansion_plan(data)[: max(2, data.players)])

        structure.symmetry = self._symmetry(data, text)
        structure.notes.append("색상 면적보다 시작점, 중앙축, 수로, 다리, 병목, 확장 위치를 우선 해석했습니다.")
        return structure

    def apply_to_map(self, data: MapData, structure: MapStructure) -> list[str]:
        corrections: list[str] = []
        if structure.starts:
            ordered = sorted(structure.starts, key=lambda item: (item.x, item.y))
            if data.players == 2 and len(ordered) >= 2:
                ordered = [ordered[0], ordered[-1]]
            data.player_starts = [
                PlayerStart(index, self._clamp(feature.x, 12), self._clamp(feature.y, 12))
                for index, feature in enumerate(ordered[: data.players], start=1)
            ]
            corrections.append("구조 분석 시작 위치를 플레이어 배치에 반영했습니다.")

        self._append_zones(data.water, structure.waterways, {"waterway", "river"}, "water")
        self._append_zones(data.terrain, structure.mountain_ranges, {"mountain_range"}, "hill")
        self._append_zones(data.chokepoints, structure.chokepoints + structure.bridges, {"chokepoint", "bridge"}, "pass")

        for hub in structure.central_hubs[:2]:
            if not self._near_any(data.gold_mines, hub.x, hub.y, 8.0):
                data.gold_mines.append(ObjectPoint("structure central gold", hub.x, hub.y, 1, 0, "구조 분석 중앙 보상 금광"))
                corrections.append("중앙 거점 보상 금광을 추가했습니다.")
        for expansion in structure.expansions[: max(2, data.players * 2)]:
            if not self._near_any(data.settlements, expansion.x, expansion.y, 8.0):
                data.settlements.append(ObjectPoint(expansion.name, expansion.x, expansion.y, 1, 0, "구조 분석 확장 정착지"))
        if structure.expansions:
            corrections.append("구조 분석 확장 지역을 정착지 후보로 반영했습니다.")

        data.source_features["structure"] = structure.to_dict()
        data.source_features["structure_priority"] = "graph_over_color"
        return corrections

    def write(self, structure: MapStructure, output_path: Path) -> Path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(structure.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
        return output_path

    def _combined_text(self, data: MapData, map_intent: object | None, notes: str) -> str:
        parts = [notes, "\n".join(data.design_notes)]
        if map_intent is not None and hasattr(map_intent, "to_dict"):
            parts.append(json.dumps(map_intent.to_dict(), ensure_ascii=False))
        return "\n".join(parts).lower()

    def _requested_features(self, map_intent: object | None) -> dict[str, bool]:
        if map_intent is None:
            return {}
        return dict(getattr(map_intent, "requested_features", {}) or {})

    def _waterway_plan(self, text: str, data: MapData) -> list[StructureFeature]:
        if data.water:
            return [StructureFeature("waterway", zone.name, zone.x, zone.y, max(5.0, zone.radius), 0.75, "map_data", zone.notes) for zone in data.water[:4]]
        if self._has(text, ["교차", "cross", "crossing", "수로 교차"]):
            return [
                StructureFeature("waterway", "north south waterway", 50.0, 35.0, 12.0, 0.65, "intent", "세로 수로"),
                StructureFeature("waterway", "east west waterway", 50.0, 65.0, 12.0, 0.65, "intent", "가로 수로"),
            ]
        if self._has(text, ["가로", "horizontal", "동서"]):
            return [StructureFeature("waterway", "east west waterway", 50.0, 50.0, 16.0, 0.65, "intent")]
        return [StructureFeature("waterway", "central river", 50.0, 50.0, 14.0, 0.6, "intent", "중앙 수로")]

    def _bridge_plan(self, text: str) -> list[StructureFeature]:
        if self._has(text, ["4", "four", "사방"]):
            points = [(35.0, 50.0), (65.0, 50.0), (50.0, 35.0), (50.0, 65.0)]
        else:
            points = [(42.0, 50.0), (58.0, 50.0)]
        return [StructureFeature("bridge", f"bridge {index}", x, y, 4.0, 0.65, "intent", "다리 연결") for index, (x, y) in enumerate(points, start=1)]

    def _mountain_plan(self, text: str) -> list[StructureFeature]:
        if self._has(text, ["북", "north"]):
            return [StructureFeature("mountain_range", "northern ridge", 50.0, 18.0, 16.0, 0.6, "intent", "북쪽 방어 산맥")]
        if self._has(text, ["좌우", "side", "flank"]):
            return [
                StructureFeature("mountain_range", "west ridge", 18.0, 50.0, 14.0, 0.55, "intent"),
                StructureFeature("mountain_range", "east ridge", 82.0, 50.0, 14.0, 0.55, "intent"),
            ]
        return [
            StructureFeature("mountain_range", "northwest ridge", 28.0, 28.0, 12.0, 0.55, "intent"),
            StructureFeature("mountain_range", "southeast ridge", 72.0, 72.0, 12.0, 0.55, "intent"),
        ]

    def _existing_chokepoints(self, data: MapData) -> list[StructureFeature]:
        return [StructureFeature("chokepoint", zone.name, zone.x, zone.y, zone.radius, 0.7, "map_data", zone.notes) for zone in data.chokepoints[:6]]

    def _expansion_plan(self, data: MapData) -> list[StructureFeature]:
        if data.player_starts:
            expansions: list[StructureFeature] = []
            for start in data.player_starts[:8]:
                dx = 10.0 if start.x <= 50 else -10.0
                dy = 10.0 if start.y <= 50 else -10.0
                expansions.append(StructureFeature("expansion", f"player {start.player} expansion", self._clamp(start.x + dx, 10), self._clamp(start.y + dy, 10), 6.0, 0.65, "derived"))
            return expansions
        return [
            StructureFeature("expansion", "west expansion", 32.0, 50.0, 7.0, 0.5, "default"),
            StructureFeature("expansion", "east expansion", 68.0, 50.0, 7.0, 0.5, "default"),
        ]

    def _symmetry(self, data: MapData, text: str) -> str:
        if self._has(text, ["4인 대칭", "4 player symmetry", "four player symmetry"]):
            return "four_player"
        if self._has(text, ["좌우", "left right", "mirrored"]):
            return "left_right"
        if self._has(text, ["상하", "top bottom"]):
            return "top_bottom"
        if len(data.player_starts) >= 4:
            return "radial"
        return "duel_mirrored"

    def _append_zones(self, target: list[Zone], features: list[StructureFeature], kinds: set[str], zone_kind: str) -> None:
        for feature in features:
            if feature.kind not in kinds:
                continue
            if any(hypot(zone.x - feature.x, zone.y - feature.y) < max(zone.radius, feature.radius) for zone in target):
                continue
            target.append(Zone(feature.name, feature.x, feature.y, feature.radius, zone_kind, feature.notes))

    def _near_any(self, objects: list[ObjectPoint], x: float, y: float, distance: float) -> bool:
        return any(hypot(obj.x - x, obj.y - y) <= distance for obj in objects)

    def _has(self, text: str, tokens: list[str]) -> bool:
        return any(token.lower() in text for token in tokens)

    def _clamp(self, value: float, margin: float = 4.0) -> float:
        return max(margin, min(100.0 - margin, float(value)))
