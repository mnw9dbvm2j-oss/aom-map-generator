from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

from map_ranker import MapRanker
from map_schema import MapData
from multi_map_generator import MultiMapGenerator


class MapEvolutionEngine:
    def __init__(self, output_dir: Path) -> None:
        self.output_dir = output_dir
        self.generator = MultiMapGenerator(output_dir)
        self.ranker = MapRanker()

    def evolve(self, base: MapData, generations: int = 2, count: int = 5) -> dict[str, Any]:
        current = copy.deepcopy(base)
        history: list[dict[str, Any]] = []
        final_candidates: list[dict[str, Any]] = []
        for generation in range(max(1, generations)):
            candidates = self.generator.generate(current, count=count)
            ranking = self.ranker.rank(candidates)
            history.append({"generation": generation + 1, "ranking": ranking})
            final_candidates = candidates
            best_name = ranking.get("recommendations", {}).get("종합 추천")
            best = next((candidate for candidate in candidates if candidate["name"] == best_name), None)
            if best:
                map_json = Path(best["folder"]) / "variant_map.json"
                if map_json.exists():
                    current = MapData.from_dict(json.loads(map_json.read_text(encoding="utf-8")))
        final_ranking = self.ranker.rank(final_candidates)
        result = {"history": history, "final_ranking": final_ranking}
        (self.output_dir / "candidates" / "ranking_summary.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        self._write_html(result)
        return result

    def _write_html(self, result: dict[str, Any]) -> None:
        rows = []
        for item in result.get("final_ranking", {}).get("ranking", []):
            rows.append(
                "<tr>"
                f"<td>{item['name']}</td>"
                f"<td>{item['total']}</td>"
                f"<td>{', '.join(item.get('tags', []))}</td>"
                f"<td>{item['folder']}</td>"
                "</tr>"
            )
        recs = result.get("final_ranking", {}).get("recommendations", {})
        rec_html = "".join(f"<li>{key}: {value}</li>" for key, value in recs.items())
        html = f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><title>AoM MapForge Candidate Ranking</title>
<style>body{{font-family:'Malgun Gothic',Arial,sans-serif;margin:32px}}table{{border-collapse:collapse;width:100%}}td,th{{border:1px solid #ccc;padding:8px}}</style>
</head><body>
<h1>후보 맵 추천 결과</h1>
<h2>추천</h2><ul>{rec_html}</ul>
<h2>랭킹</h2><table><tr><th>후보</th><th>종합 점수</th><th>태그</th><th>폴더</th></tr>{''.join(rows)}</table>
</body></html>
"""
        (self.output_dir / "candidates" / "ranking_report.html").write_text(html, encoding="utf-8")
