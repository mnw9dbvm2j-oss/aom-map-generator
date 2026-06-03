from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from aom_balance_engine import AoMBalanceEngine
from map_schema import MapData


@dataclass
class CivilizationMeta:
    civilization: str
    early: float
    mid: float
    late: float
    notes: list[str] = field(default_factory=list)


class MetaBalanceEngine:
    CIVS = ["Greek", "Egyptian", "Norse", "Atlantean"]

    def __init__(self) -> None:
        self.balance = AoMBalanceEngine()

    def evaluate(self, data: MapData) -> dict[str, Any]:
        base = self.balance.evaluate(data)
        water_factor = min(1.0, len(data.water) * 0.12)
        forest_factor = min(1.0, len(data.forests) * 0.08)
        hunt_factor = min(1.0, len(data.animals) * 0.06)
        gold_factor = min(1.0, len(data.gold_mines) * 0.05)
        civs = [
            CivilizationMeta("Greek", self._clamp(base.score + gold_factor * 0.08), self._clamp(base.score + 0.03), self._clamp(base.score + len(data.settlements) * 0.03)),
            CivilizationMeta("Egyptian", self._clamp(base.score + gold_factor * 0.1), self._clamp(base.score + 0.04), self._clamp(base.score + 0.02)),
            CivilizationMeta("Norse", self._clamp(base.score + hunt_factor * 0.1 + forest_factor * 0.04), self._clamp(base.score), self._clamp(base.score - water_factor * 0.04)),
            CivilizationMeta("Atlantean", self._clamp(base.score + 0.02), self._clamp(base.score + water_factor * 0.03), self._clamp(base.score + len(data.settlements) * 0.02)),
        ]
        return {
            "overall_meta_score": round(sum((c.early + c.mid + c.late) / 3 for c in civs) / len(civs), 3),
            "civilizations": [c.__dict__ for c in civs],
            "balance_warnings": base.warnings,
        }

    def _clamp(self, value: float) -> float:
        return round(max(0.0, min(1.0, value)), 3)
