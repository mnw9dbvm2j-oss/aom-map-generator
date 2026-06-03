from __future__ import annotations

from dataclasses import asdict, dataclass, field
from math import hypot
from typing import Any

from map_schema import MapData, ObjectPoint, PlayerStart, Zone


@dataclass
class PlayerBalance:
    player: int
    gold_distance: float
    food_distance: float
    settlement_distance: float
    center_distance: float
    water_distance: float
    expansion_distance: float


@dataclass
class BalanceEngineResult:
    mode: str
    players: list[PlayerBalance] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    corrections: list[str] = field(default_factory=list)
    score: float = 1.0

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["players"] = [asdict(player) for player in self.players]
        return data


class AoMBalanceEngine:
    THRESHOLD = 18.0

    def evaluate(self, data: MapData) -> BalanceEngineResult:
        result = BalanceEngineResult(mode=data.balance_mode)
        for start in data.player_starts:
            result.players.append(
                PlayerBalance(
                    player=start.player,
                    gold_distance=self._nearest_object(start, data.gold_mines),
                    food_distance=self._nearest_object(start, data.animals),
                    settlement_distance=self._nearest_object(start, data.settlements),
                    center_distance=self._distance(start.x, start.y, 50, 50),
                    water_distance=self._nearest_zone(start, data.water),
                    expansion_distance=self._nearest_object(start, data.gold_mines + data.settlements),
                )
            )
        self._score(result)
        return result

    def safe_correct(self, data: MapData) -> list[str]:
        notes: list[str] = []
        for start in data.player_starts:
            if self._nearest_object(start, data.gold_mines) > 35:
                data.gold_mines.append(ObjectPoint(f"p{start.player} balance gold", start.x + (7 if start.x < 50 else -7), start.y + 6, 1, 0, "밸런스 보정 금광"))
                notes.append(f"플레이어 {start.player} 금광 거리가 멀어 safe 금광을 추가했습니다.")
            if self._nearest_object(start, data.animals) > 30:
                data.animals.append(ObjectPoint(f"p{start.player} balance food", start.x + (5 if start.x < 50 else -5), start.y - 6, 2, 0, "밸런스 보정 사냥감"))
                notes.append(f"플레이어 {start.player} 사냥감 거리가 멀어 safe 사냥감을 추가했습니다.")
            if self._nearest_object(start, data.settlements) > 50:
                data.settlements.append(ObjectPoint(f"p{start.player} balance settlement", start.x + (16 if start.x < 50 else -16), start.y + 10, 1, 0, "밸런스 보정 정착지"))
                notes.append(f"플레이어 {start.player} 정착지 거리가 멀어 safe 정착지를 추가했습니다.")
        return notes

    def _score(self, result: BalanceEngineResult) -> None:
        if len(result.players) < 2:
            result.score = 0.75
            return
        fields = ["gold_distance", "food_distance", "settlement_distance", "center_distance", "water_distance", "expansion_distance"]
        penalties = 0
        for field_name in fields:
            values = [getattr(player, field_name) for player in result.players if getattr(player, field_name) < 999]
            if not values:
                continue
            spread = max(values) - min(values)
            if spread > self.THRESHOLD:
                penalties += 1
                result.warnings.append(f"{field_name} 차이가 큽니다: {spread:.1f}")
        result.score = max(0.0, round(1.0 - penalties * 0.12, 3))

    def _nearest_object(self, start: PlayerStart, objects: list[ObjectPoint]) -> float:
        if not objects:
            return 999.0
        return round(min(self._distance(start.x, start.y, obj.x, obj.y) for obj in objects), 2)

    def _nearest_zone(self, start: PlayerStart, zones: list[Zone]) -> float:
        if not zones:
            return 999.0
        return round(min(max(0.0, self._distance(start.x, start.y, zone.x, zone.y) - zone.radius) for zone in zones), 2)

    def _distance(self, ax: float, ay: float, bx: float, by: float) -> float:
        return hypot(ax - bx, ay - by)
