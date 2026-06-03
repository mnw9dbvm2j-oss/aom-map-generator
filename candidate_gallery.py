from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class CandidateGallery:
    def __init__(self, candidates_root: Path) -> None:
        self.candidates_root = candidates_root

    def load(self) -> list[dict[str, Any]]:
        ranking = self._ranking()
        by_name = {item.get("name"): item for item in ranking.get("ranking", [])}
        recommendations = ranking.get("recommendations", {})
        reverse_tags: dict[str, list[str]] = {}
        for tag, name in recommendations.items():
            reverse_tags.setdefault(name, []).append(tag)
        cards: list[dict[str, Any]] = []
        for folder in sorted(self.candidates_root.glob("Variant_*")):
            scores = self._json(folder / "scores.json")
            ranked = by_name.get(folder.name, {})
            cards.append({
                "name": folder.name,
                "folder": str(folder),
                "preview": str(folder / "preview.png"),
                "scores": scores,
                "total": ranked.get("total", 0.0),
                "tags": sorted(set(ranked.get("tags", []) + reverse_tags.get(folder.name, []))),
                "similarity": self._json(folder / "similarity.json"),
                "balance": self._json(folder / "balance.json"),
                "meta": self._json(folder / "meta_balance.json"),
                "variant_map": self._json(folder / "variant_map.json"),
            })
        return cards

    def write_report(self, output_path: Path, selected: str = "", install_status: dict[str, Any] | None = None) -> Path:
        cards = self.load()
        rows = []
        blocks = []
        for card in cards:
            scores = card["scores"]
            tags = ", ".join(card["tags"])
            preview_uri = Path(card["preview"]).resolve().as_uri() if Path(card["preview"]).exists() else ""
            rows.append(
                "<tr>"
                f"<td>{card['name']}</td><td>{card['total']}</td><td>{scores.get('similarity', 0)}</td>"
                f"<td>{scores.get('resource_balance', 0)}</td><td>{scores.get('team_fit', 0)}</td>"
                f"<td>{scores.get('load_stability', 0)}</td><td>{tags}</td>"
                "</tr>"
            )
            blocks.append(
                f"<section class='card'><h2>{card['name']}</h2><img src='{preview_uri}'><p>{tags}</p></section>"
            )
        html = f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><title>후보 맵 비교</title>
<style>
body{{font-family:'Malgun Gothic',Arial,sans-serif;margin:32px;color:#1f2933}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px}}
.card{{border:1px solid #cfd8dc;padding:12px;border-radius:8px}}
.card img{{width:100%;border:1px solid #ddd}}
table{{border-collapse:collapse;width:100%;margin-top:20px}}td,th{{border:1px solid #ccc;padding:8px;text-align:left}}th{{background:#edf2f7}}
</style></head><body>
<h1>후보 맵 비교</h1>
<p>선택 후보: {selected or '-'}</p>
<pre>{json.dumps(install_status or {}, ensure_ascii=False, indent=2)}</pre>
<div class="grid">{''.join(blocks)}</div>
<h2>점수표</h2>
<table><tr><th>후보</th><th>종합</th><th>원본 유사도</th><th>밸런스</th><th>팀전</th><th>안전성</th><th>추천 태그</th></tr>{''.join(rows)}</table>
</body></html>
"""
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(html, encoding="utf-8")
        return output_path

    def _ranking(self) -> dict[str, Any]:
        path = self.candidates_root / "ranking_summary.json"
        if not path.exists():
            return {"ranking": [], "recommendations": {}}
        data = self._json(path)
        return data.get("final_ranking", data)

    def _json(self, path: Path) -> dict[str, Any]:
        if not path.exists():
            return {}
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            return {}
