from __future__ import annotations

from math import hypot

from map_schema import MapData, PlayerStart, Zone


class TeamLayout:
    TEMPLATES = {
        "1v1": [PlayerStart(1, 20, 50), PlayerStart(2, 80, 50)],
        "2v2": [PlayerStart(1, 20, 38), PlayerStart(3, 20, 62), PlayerStart(2, 80, 38), PlayerStart(4, 80, 62)],
        "3v3": [PlayerStart(1, 18, 30), PlayerStart(3, 18, 50), PlayerStart(5, 18, 70), PlayerStart(2, 82, 30), PlayerStart(4, 82, 50), PlayerStart(6, 82, 70)],
        "4v4": [PlayerStart(1, 18, 24), PlayerStart(3, 18, 42), PlayerStart(5, 18, 58), PlayerStart(7, 18, 76), PlayerStart(2, 82, 24), PlayerStart(4, 82, 42), PlayerStart(6, 82, 58), PlayerStart(8, 82, 76)],
    }

    def apply(self, data: MapData, mode: str) -> list[str]:
        notes: list[str] = []
        template = self.TEMPLATES.get(mode, self.TEMPLATES["1v1"])
        data.player_starts = [PlayerStart(start.player, start.x, start.y) for start in template[: data.players]]
        data.balance_mode = mode
        notes.append(f"{mode} 팀전 시작 위치 템플릿을 적용했습니다.")
        notes.extend(self.move_blocked_starts(data))
        data.corrections.extend(notes)
        return notes

    def move_blocked_starts(self, data: MapData) -> list[str]:
        notes: list[str] = []
        blocked = [zone for zone in data.water + data.terrain if zone.kind in {"water", "river", "lake", "cliff"}]
        for start in data.player_starts:
            if any(self._distance(start.x, start.y, zone.x, zone.y) < zone.radius + 4 for zone in blocked):
                old = (start.x, start.y)
                for candidate in self._safe_candidates(start):
                    if not any(self._distance(candidate.x, candidate.y, zone.x, zone.y) < zone.radius + 4 for zone in blocked):
                        start.x = candidate.x
                        start.y = candidate.y
                        notes.append(f"플레이어 {start.player} 시작 위치를 막힌 지형에서 안전 위치 ({start.x}, {start.y})로 이동했습니다. 원래 위치: {old}")
                        break
        return notes

    def _safe_candidates(self, start: PlayerStart) -> list[PlayerStart]:
        candidates = []
        for dx in [0, -8, 8, -12, 12]:
            for dy in [0, -8, 8, -12, 12]:
                candidates.append(PlayerStart(start.player, min(90, max(10, start.x + dx)), min(90, max(10, start.y + dy))))
        return candidates

    def _distance(self, ax: float, ay: float, bx: float, by: float) -> float:
        return hypot(ax - bx, ay - by)
