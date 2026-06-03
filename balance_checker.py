from __future__ import annotations

from dataclasses import dataclass, field
from math import hypot
from typing import Protocol

from map_schema import MapData, ObjectPoint, PlayerStart


class Translator(Protocol):
    def t(self, key: str, **kwargs: object) -> str:
        ...


@dataclass
class BalanceReport:
    translator: Translator
    warnings: list[str] = field(default_factory=list)
    rules: list[str] = field(default_factory=list)

    def to_text(self) -> str:
        lines = [self.translator.t("balance.title")]
        if not self.warnings:
            lines.append(self.translator.t("balance.no_major_risk"))
        else:
            lines.extend(f"- {warning}" for warning in self.warnings)
        lines.append("")
        lines.append(self.translator.t("balance.rules_title"))
        lines.extend(f"- {rule}" for rule in self.rules)
        return "\n".join(lines)


class BalanceChecker:
    def __init__(self, translator: Translator) -> None:
        self.translator = translator

    def check(self, data: MapData) -> BalanceReport:
        report = BalanceReport(self.translator)
        report.rules.extend(
            [
                self.translator.t("balance.rule_safe_gold"),
                self.translator.t("balance.rule_hunt"),
                self.translator.t("balance.rule_settlement"),
                self.translator.t("balance.rule_center_reward"),
            ]
        )

        for start in data.player_starts:
            safe_gold = self._nearest(start, data.gold_mines)
            hunt = self._nearest(start, data.animals)
            settlement = self._nearest(start, data.settlements)
            if safe_gold is None or safe_gold > 18:
                report.warnings.append(self.translator.t("balance.warning_gold", player=start.player))
            if hunt is None or hunt > 16:
                report.warnings.append(self.translator.t("balance.warning_hunt", player=start.player))
            if settlement is None or settlement > 28:
                report.warnings.append(self.translator.t("balance.warning_settlement", player=start.player))

        if data.players > 2:
            report.warnings.append(self.translator.t("balance.warning_more_than_two"))

        return report

    def _nearest(self, start: PlayerStart, objects: list[ObjectPoint]) -> float | None:
        if not objects:
            return None
        return min(hypot(start.x - obj.x, start.y - obj.y) for obj in objects)
