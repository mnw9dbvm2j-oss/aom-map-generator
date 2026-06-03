from __future__ import annotations

from map_schema import MapData


class SimilarityAnalyzer:
    def analyze(self, data: MapData) -> dict[str, object]:
        source = data.source_features
        generated_water_ratio = min(1.0, sum(zone.radius * zone.radius for zone in data.water) / 10000.0)
        generated_forest_ratio = min(1.0, sum(zone.radius * zone.radius for zone in data.forests) / 10000.0)
        source_water = float(source.get("water_ratio", 0.0))
        source_forest = float(source.get("forest_ratio", 0.0))

        metrics = {
            "land_water_ratio": self._score_delta(source_water, generated_water_ratio),
            "forest_ratio": self._score_delta(source_forest, generated_forest_ratio),
            "left_right_symmetry": round(float(source.get("left_right_symmetry", 0.75)) * self._layout_symmetry(data), 3),
            "top_bottom_symmetry": float(source.get("top_bottom_symmetry", 0.55)),
            "start_distance": self._start_distance_score(data),
            "gold_distance": self._resource_balance_score(data.gold_mines),
            "forest_distance": self._zone_balance_score(data.forests),
            "center_battle_position": self._center_feature_score(data),
            "chokepoint_position": 1.0 if data.chokepoints else 0.25,
            "expansion_position": self._resource_balance_score(data.settlements),
        }
        details = {
            "source_water_ratio": round(source_water, 3),
            "generated_water_ratio": round(generated_water_ratio, 3),
            "source_forest_ratio": round(source_forest, 3),
            "generated_forest_ratio": round(generated_forest_ratio, 3),
            "player_start_count": len(data.player_starts),
            "gold_count": len(data.gold_mines),
            "forest_zone_count": len(data.forests),
            "water_zone_count": len(data.water),
            "chokepoint_count": len(data.chokepoints),
            "center_feature_score": metrics["center_battle_position"],
        }
        overall = round(sum(float(value) for value in metrics.values()) / max(1, len(metrics)), 3)
        result = {
            "goal": "이미지와 100% 유사한 맵을 목표로 하되, 안정성과 밸런스를 우선합니다.",
            "overall": overall,
            "metrics": metrics,
            "details": details,
        }
        data.similarity = result
        return result

    def _score_delta(self, source: float, generated: float) -> float:
        return round(max(0.0, 1.0 - abs(source - generated) * 2.5), 3)

    def _layout_symmetry(self, data: MapData) -> float:
        if len(data.player_starts) < 2:
            return 0.5
        left = min(data.player_starts, key=lambda start: start.x)
        right = max(data.player_starts, key=lambda start: start.x)
        mirrored_x = 100 - left.x
        return self._score_delta(abs(mirrored_x - right.x) / 100, 0)

    def _start_distance_score(self, data: MapData) -> float:
        if len(data.player_starts) < 2:
            return 0.5
        distances = []
        for start in data.player_starts:
            distances.append(((start.x - 50) ** 2 + (start.y - 50) ** 2) ** 0.5)
        return self._score_delta((max(distances) - min(distances)) / 100, 0)

    def _resource_balance_score(self, objects: list[object]) -> float:
        return 0.85 if objects else 0.25

    def _zone_balance_score(self, zones: list[object]) -> float:
        return 0.85 if zones else 0.25

    def _center_feature_score(self, data: MapData) -> float:
        center_objects = [obj for obj in data.gold_mines + data.relics if abs(obj.x - 50) <= 14 and abs(obj.y - 50) <= 14]
        center_zones = [zone for zone in data.chokepoints if abs(zone.x - 50) <= 16 and abs(zone.y - 50) <= 16]
        return 1.0 if center_objects or center_zones else 0.35
