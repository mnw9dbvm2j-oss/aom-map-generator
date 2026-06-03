from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class RankedMap:
    name: str
    folder: str
    scores: dict[str, float]
    total: float
    tags: list[str] = field(default_factory=list)


class MapRanker:
    WEIGHTS = {
        "similarity": 0.34,
        "load_stability": 0.22,
        "resource_balance": 0.18,
        "chokepoint": 0.08,
        "expandability": 0.08,
        "team_fit": 0.10,
    }

    def rank(self, candidates: list[dict[str, Any]]) -> dict[str, Any]:
        ranked: list[RankedMap] = []
        for candidate in candidates:
            scores = candidate["scores"]
            total = round(sum(scores.get(key, 0.0) * weight for key, weight in self.WEIGHTS.items()), 3)
            tags = []
            if scores.get("similarity", 0) >= 0.78:
                tags.append("가장 원본과 유사")
            if scores.get("resource_balance", 0) >= 0.9:
                tags.append("가장 밸런스 좋음")
            if scores.get("team_fit", 0) >= 0.88:
                tags.append("가장 팀전 적합")
            if scores.get("load_stability", 0) >= 1.0:
                tags.append("가장 안전함")
            ranked.append(RankedMap(candidate["name"], candidate["folder"], scores, total, tags))
        ranked.sort(key=lambda item: item.total, reverse=True)
        return {
            "ranking": [item.__dict__ for item in ranked],
            "recommendations": self._recommendations(ranked),
        }

    def _recommendations(self, ranked: list[RankedMap]) -> dict[str, str]:
        if not ranked:
            return {}
        by_similarity = max(ranked, key=lambda item: item.scores.get("similarity", 0.0))
        by_balance = max(ranked, key=lambda item: item.scores.get("resource_balance", 0.0))
        by_team = max(ranked, key=lambda item: item.scores.get("team_fit", 0.0))
        by_safety = max(ranked, key=lambda item: item.scores.get("load_stability", 0.0))
        return {
            "가장 원본과 유사": by_similarity.name,
            "가장 밸런스 좋음": by_balance.name,
            "가장 팀전 적합": by_team.name,
            "가장 안전함": by_safety.name,
            "종합 추천": ranked[0].name,
        }
