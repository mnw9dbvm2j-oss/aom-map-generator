from __future__ import annotations

from math import hypot

from map_schema import MapData, ObjectPoint, PlayerStart, Zone


class AutoCorrector:
    def repair(self, data: MapData) -> list[str]:
        corrections: list[str] = []
        corrections.extend(self._ensure_starts(data))
        corrections.extend(self._move_starts_off_water(data))
        corrections.extend(self._ensure_core_resources(data))
        corrections.extend(self._separate_overlaps(data))
        corrections.extend(self._ensure_center_features(data))
        data.corrections.extend(corrections)
        return corrections

    def _ensure_starts(self, data: MapData) -> list[str]:
        corrections: list[str] = []
        existing = {start.player for start in data.player_starts}
        defaults = self._default_starts(data.players)
        for start in defaults:
            if start.player not in existing:
                data.player_starts.append(start)
                corrections.append(f"플레이어 {start.player} 시작 위치가 없어 기본 위치 ({start.x}, {start.y})를 추가했습니다.")
        data.player_starts.sort(key=lambda item: item.player)
        return corrections

    def _move_starts_off_water(self, data: MapData) -> list[str]:
        corrections: list[str] = []
        blocked = [zone for zone in data.water + data.terrain if zone.kind in {"water", "river", "lake", "cliff"}]
        for start in data.player_starts:
            if any(self._distance(start.x, start.y, zone.x, zone.y) < zone.radius for zone in blocked):
                old = (start.x, start.y)
                start.x = 18 if start.x <= 50 else 82
                start.y = min(78, max(22, start.y))
                corrections.append(f"플레이어 {start.player} 시작 위치가 막힌 지형과 겹쳐 ({old[0]}, {old[1]})에서 ({start.x}, {start.y})로 이동했습니다.")
        return corrections

    def _ensure_core_resources(self, data: MapData) -> list[str]:
        corrections: list[str] = []
        for start in data.player_starts:
            side = -1 if start.x < 50 else 1
            if self._nearest(start, data.gold_mines) is None or self._nearest(start, data.gold_mines) > 18:
                data.gold_mines.append(ObjectPoint(f"p{start.player} auto safe gold", start.x + side * 7, start.y + 7, 1, 0, "자동 보정 안전 금광"))
                corrections.append(f"플레이어 {start.player}에게 가까운 안전 금광을 추가했습니다.")
            if self._nearest(start, data.animals) is None or self._nearest(start, data.animals) > 16:
                data.animals.append(ObjectPoint(f"p{start.player} auto hunt", start.x + side * 5, start.y - 6, 6, 0, "자동 보정 사냥감"))
                corrections.append(f"플레이어 {start.player}에게 초반 사냥감을 추가했습니다.")
            if self._nearest(start, data.settlements) is None or self._nearest(start, data.settlements) > 30:
                data.settlements.append(ObjectPoint(f"p{start.player} auto settlement", start.x + side * 16, start.y + 10, 1, 0, "자동 보정 확장 정착지"))
                corrections.append(f"플레이어 {start.player}에게 확장 정착지를 추가했습니다.")
            if self._nearest_zone(start, data.forests) is None or self._nearest_zone(start, data.forests) > 24:
                data.forests.append(Zone(f"p{start.player} auto forest", start.x + side * 9, start.y - 11, 8, "forest", "자동 보정 시작 숲"))
                corrections.append(f"플레이어 {start.player}에게 시작 숲을 추가했습니다.")
        return corrections

    def _separate_overlaps(self, data: MapData) -> list[str]:
        corrections: list[str] = []
        objects = data.gold_mines + data.animals + data.settlements + data.relics
        for i, current in enumerate(objects):
            for other in objects[:i]:
                if self._distance(current.x, current.y, other.x, other.y) < 4:
                    current.x = min(96, current.x + 4)
                    current.y = min(96, current.y + 4)
                    corrections.append(f"{current.name} 위치가 다른 자원과 너무 가까워 살짝 이동했습니다.")
        return corrections

    def _ensure_center_features(self, data: MapData) -> list[str]:
        corrections: list[str] = []
        if not data.chokepoints:
            data.chokepoints.append(Zone("auto central pass", 50, 50, 6, "pass", "자동 보정 중앙 통로"))
            corrections.append("중앙 병목 구간이 없어 기본 중앙 통로를 추가했습니다.")
        if not any(abs(mine.x - 50) <= 10 and abs(mine.y - 50) <= 10 for mine in data.gold_mines):
            data.gold_mines.append(ObjectPoint("auto central reward gold", 50, 50, 1, 0, "자동 보정 중앙 보상 금광"))
            corrections.append("중앙 보상 금광이 없어 기본 중앙 금광을 추가했습니다.")
        return corrections

    def _default_starts(self, players: int) -> list[PlayerStart]:
        if players <= 2:
            return [PlayerStart(1, 20, 50), PlayerStart(2, 80, 50)]
        if players <= 4:
            return [PlayerStart(1, 20, 35), PlayerStart(2, 80, 65), PlayerStart(3, 20, 65), PlayerStart(4, 80, 35)]
        if players <= 6:
            return [PlayerStart(1, 18, 30), PlayerStart(2, 82, 70), PlayerStart(3, 18, 50), PlayerStart(4, 82, 50), PlayerStart(5, 18, 70), PlayerStart(6, 82, 30)]
        return [PlayerStart(1, 18, 24), PlayerStart(2, 82, 76), PlayerStart(3, 18, 40), PlayerStart(4, 82, 60), PlayerStart(5, 18, 60), PlayerStart(6, 82, 40), PlayerStart(7, 18, 76), PlayerStart(8, 82, 24)]

    def _nearest(self, start: PlayerStart, objects: list[ObjectPoint]) -> float | None:
        if not objects:
            return None
        return min(self._distance(start.x, start.y, obj.x, obj.y) for obj in objects)

    def _nearest_zone(self, start: PlayerStart, zones: list[Zone]) -> float | None:
        if not zones:
            return None
        return min(self._distance(start.x, start.y, zone.x, zone.y) for zone in zones)

    def _distance(self, ax: float, ay: float, bx: float, by: float) -> float:
        return hypot(ax - bx, ay - by)
