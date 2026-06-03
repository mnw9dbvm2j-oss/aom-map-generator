from __future__ import annotations

from math import hypot

from map_schema import MapData, ObjectPoint, PlayerStart, Zone


class MapValidator:
    def validate(self, data: MapData) -> dict[str, list[str]]:
        errors: list[str] = []
        warnings: list[str] = []

        if len(data.player_starts) < data.players:
            errors.append("일부 플레이어의 시작 위치가 없습니다.")

        blocked = [zone for zone in data.water + data.terrain if zone.kind in {"water", "river", "lake", "cliff"}]
        for start in data.player_starts:
            if any(self._distance(start.x, start.y, zone.x, zone.y) < zone.radius for zone in blocked):
                errors.append(f"플레이어 {start.player} 시작 위치가 물 또는 막힌 지형과 겹칩니다.")
            self._validate_access(start, data.gold_mines, 22, "금광", warnings)
            self._validate_access(start, data.animals, 20, "사냥감", warnings)
            self._validate_access(start, data.settlements, 34, "정착지", warnings)
            if not data.forests or min(self._distance(start.x, start.y, zone.x, zone.y) for zone in data.forests) > 28:
                warnings.append(f"플레이어 {start.player}: 가까운 숲이 부족합니다.")

        self._validate_object_spacing(data.gold_mines + data.animals + data.settlements + data.relics, warnings)
        if not data.chokepoints:
            warnings.append("병목 구간이 없습니다. 중앙 교전 구도가 약할 수 있습니다.")

        data.validation = {"errors": errors, "warnings": warnings}
        return data.validation

    def _validate_access(self, start: PlayerStart, objects: list[ObjectPoint], max_distance: float, label: str, warnings: list[str]) -> None:
        if not objects:
            warnings.append(f"플레이어 {start.player}: {label}이 없습니다.")
            return
        nearest = min(self._distance(start.x, start.y, obj.x, obj.y) for obj in objects)
        if nearest > max_distance:
            warnings.append(f"플레이어 {start.player}: 가장 가까운 {label}까지의 거리가 너무 멉니다. ({nearest:.1f})")

    def _validate_object_spacing(self, objects: list[ObjectPoint], warnings: list[str]) -> None:
        for i, current in enumerate(objects):
            for other in objects[:i]:
                if self._distance(current.x, current.y, other.x, other.y) < 3:
                    warnings.append(f"{current.name}와 {other.name}이 너무 가깝습니다.")

    def _distance(self, ax: float, ay: float, bx: float, by: float) -> float:
        return hypot(ax - bx, ay - by)


class BalanceMetrics:
    def calculate(self, data: MapData) -> dict[str, object]:
        player_rows: list[dict[str, float | int]] = []
        center_x, center_y = 50.0, 50.0
        for start in data.player_starts:
            row = {
                "player": start.player,
                "gold_distance": self._nearest_object(start, data.gold_mines),
                "forest_distance": self._nearest_zone(start, data.forests),
                "hunt_distance": self._nearest_object(start, data.animals),
                "settlement_distance": self._nearest_object(start, data.settlements),
                "center_distance": self._distance(start.x, start.y, center_x, center_y),
            }
            player_rows.append(row)

        spreads: dict[str, float] = {}
        for key in ["gold_distance", "forest_distance", "hunt_distance", "settlement_distance", "center_distance"]:
            values = [float(row[key]) for row in player_rows if row[key] is not None]
            spreads[key] = round(max(values) - min(values), 2) if values else 0.0

        return {"balance_mode": data.balance_mode, "players": player_rows, "spreads": spreads}

    def _nearest_object(self, start: PlayerStart, objects: list[ObjectPoint]) -> float:
        if not objects:
            return 999.0
        return round(min(self._distance(start.x, start.y, obj.x, obj.y) for obj in objects), 2)

    def _nearest_zone(self, start: PlayerStart, zones: list[Zone]) -> float:
        if not zones:
            return 999.0
        return round(min(self._distance(start.x, start.y, zone.x, zone.y) for zone in zones), 2)

    def _distance(self, ax: float, ay: float, bx: float, by: float) -> float:
        return hypot(ax - bx, ay - by)
