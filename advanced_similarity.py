from __future__ import annotations

from dataclasses import dataclass, field
from math import hypot
from typing import Any

from map_graph import MapGraph
from map_schema import MapData, ObjectPoint, Zone
from map_vectorizer import VectorMap


@dataclass
class AdvancedSimilarityResult:
    scores: dict[str, float] = field(default_factory=dict)
    overall: float = 0.0
    notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {"overall": self.overall, "scores": self.scores, "notes": self.notes}


class AdvancedSimilarity:
    def evaluate(self, data: MapData, vectors: VectorMap, graph: MapGraph | None = None) -> AdvancedSimilarityResult:
        structure_scores = self._structure_scores(data, graph)
        result = AdvancedSimilarityResult()
        result.scores = {
            "contour_similarity": self._vector_density_score(vectors),
            "water_similarity": self._ratio_score(float(data.source_features.get("water_ratio", 0.0)), data.water),
            "forest_similarity": self._ratio_score(float(data.source_features.get("forest_ratio", 0.0)), data.forests),
            "start_position_similarity": self._start_score(data),
            "resource_similarity": self._resource_score(data.gold_mines + data.animals + data.settlements),
            "chokepoint_similarity": 1.0 if data.chokepoints else 0.35,
            **structure_scores,
        }
        result.overall = round(sum(result.scores.values()) / max(1, len(result.scores)), 3)
        if result.overall < 0.65:
            result.notes.append("구조 유사도가 낮습니다. 중앙 거점, 다리, 수로, 병목, 확장 지역을 이미지 메모에 더 명확히 표시하면 개선됩니다.")
        return result

    def _vector_density_score(self, vectors: VectorMap) -> float:
        count = len(vectors.polygons)
        return round(min(1.0, 0.35 + count * 0.08), 3)

    def _ratio_score(self, source_ratio: float, zones: list[Zone]) -> float:
        generated = min(1.0, sum(zone.radius * zone.radius for zone in zones) / 10000.0)
        return round(max(0.0, 1.0 - abs(source_ratio - generated) * 2.5), 3)

    def _start_score(self, data: MapData) -> float:
        if len(data.player_starts) < 2:
            return 0.5
        distances = [hypot(start.x - 50, start.y - 50) for start in data.player_starts]
        return round(max(0.0, 1.0 - (max(distances) - min(distances)) / 50.0), 3)

    def _resource_score(self, objects: list[ObjectPoint]) -> float:
        if not objects:
            return 0.25
        near_center = sum(1 for obj in objects if abs(obj.x - 50) < 20 and abs(obj.y - 50) < 20)
        return round(min(1.0, 0.55 + len(objects) * 0.03 + near_center * 0.04), 3)

    def _structure_scores(self, data: MapData, graph: MapGraph | None) -> dict[str, float]:
        structure = data.source_features.get("structure", {})
        metrics = graph.metrics if graph is not None else {}
        waterway_count = int(metrics.get("waterway_count", len(structure.get("waterways", []))) or 0)
        bridge_count = int(metrics.get("bridge_count", len(structure.get("bridges", []))) or 0)
        chokepoint_count = int(metrics.get("chokepoint_count", len(data.chokepoints)) or 0)
        central_hub_count = int(metrics.get("central_hub_count", len(structure.get("central_hubs", []))) or 0)
        symmetry_score = float(metrics.get("symmetry_score", self._start_score(data)) or 0.0)
        return {
            "structure_waterway_count": round(min(1.0, 0.45 + waterway_count * 0.18), 3),
            "structure_bridge_count": round(min(1.0, 0.40 + bridge_count * 0.16), 3),
            "structure_chokepoint_count": round(min(1.0, 0.35 + chokepoint_count * 0.14), 3),
            "structure_symmetry": round(max(0.0, min(1.0, symmetry_score)), 3),
            "structure_central_hub": 1.0 if central_hub_count else 0.4,
        }
