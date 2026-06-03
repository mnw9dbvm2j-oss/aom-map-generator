from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

from advanced_similarity import AdvancedSimilarity
from aom_balance_engine import AoMBalanceEngine
from image_stage_generator import ImageStageGenerator
from map_schema import MapData, ObjectPoint, PlayerStart, Zone
from map_vectorizer import MapVectorizer
from meta_balance_engine import MetaBalanceEngine
from preview_renderer import PreviewRenderer
from xs_debugger import XSDebugger
from xs_validator import XSValidator


class MultiMapGenerator:
    VARIANT_NAMES = ["Variant_A", "Variant_B", "Variant_C", "Variant_D", "Variant_E"]

    def __init__(self, output_dir: Path) -> None:
        self.output_dir = output_dir
        self.preview = PreviewRenderer()
        self.vectorizer = MapVectorizer()
        self.similarity = AdvancedSimilarity()
        self.balance = AoMBalanceEngine()
        self.meta = MetaBalanceEngine()
        self.debugger = XSDebugger()
        self.validator = XSValidator()

    def generate(self, base: MapData, count: int = 5) -> list[dict[str, Any]]:
        candidates_root = self.output_dir / "candidates"
        candidates_root.mkdir(parents=True, exist_ok=True)
        results: list[dict[str, Any]] = []
        for index, name in enumerate(self.VARIANT_NAMES[: max(1, min(count, len(self.VARIANT_NAMES)))], start=0):
            variant = self._variant(base, index)
            folder = candidates_root / name
            folder.mkdir(parents=True, exist_ok=True)
            xs_path = ImageStageGenerator(folder).write_outputs(variant)["generated"]
            xs_code = xs_path.read_text(encoding="utf-8")
            xs_validation = self.validator.validate(xs_code, variant)
            debug = self.debugger.inspect(xs_path)
            if xs_validation.get("errors") or not debug.passed:
                continue
            (folder / "generated_map.xs").write_text(xs_code, encoding="utf-8")
            self.preview.render(variant, folder / "preview.png")
            vectors = self.vectorizer.from_map_data(variant)
            similarity = self.similarity.evaluate(variant, vectors).to_dict()
            balance = self.balance.evaluate(variant).to_dict()
            meta = self.meta.evaluate(variant)
            scores = self._scores(similarity, balance, variant)
            for path, data in [
                (folder / "similarity.json", similarity),
                (folder / "balance.json", balance),
                (folder / "meta_balance.json", meta),
                (folder / "variant_map.json", variant.to_dict()),
                (folder / "scores.json", scores),
            ]:
                path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            results.append({"name": name, "folder": str(folder), "scores": scores, "similarity": similarity, "balance": balance, "meta": meta})
        return results

    def _variant(self, base: MapData, index: int) -> MapData:
        data = copy.deepcopy(base)
        data.map_name = f"{base.map_name}_Variant_{chr(ord('A') + index)}"
        shifts = [(0, 0), (-4, 2), (4, -2), (0, -5), (0, 5)]
        sx, sy = shifts[index % len(shifts)]
        self._shift_points(data.player_starts, sx, sy)
        self._shift_objects(data.gold_mines, sx * 0.5, sy * 0.5)
        self._shift_objects(data.animals, sx * -0.4, sy * 0.4)
        self._shift_objects(data.settlements, sx * 0.8, sy * -0.3)
        self._shift_zones(data.water, sx * 0.25, sy * 0.25)
        self._shift_zones(data.forests, sx * -0.25, sy * 0.25)
        if index == 2:
            data.chokepoints.append(Zone("variant center choke", 50, 50, 6, "chokepoint", "후보 중앙 병목"))
        if index == 3:
            data.gold_mines.append(ObjectPoint("variant center gold", 50, 50, 1, 0, "후보 중앙 보상 금광"))
        if index == 4:
            data.water.append(Zone("variant side water", 50, 20, 6, "lake", "후보 측면 물"))
        data.corrections.append(f"{data.map_name} 후보 변형 적용")
        return data

    def _shift_points(self, points: list[PlayerStart], dx: float, dy: float) -> None:
        for point in points:
            point.x = self._clamp(point.x + dx, 12, 88)
            point.y = self._clamp(point.y + dy, 12, 88)

    def _shift_objects(self, objects: list[ObjectPoint], dx: float, dy: float) -> None:
        for obj in objects:
            obj.x = self._clamp(obj.x + dx, 4, 96)
            obj.y = self._clamp(obj.y + dy, 4, 96)

    def _shift_zones(self, zones: list[Zone], dx: float, dy: float) -> None:
        for zone in zones:
            zone.x = self._clamp(zone.x + dx, 4, 96)
            zone.y = self._clamp(zone.y + dy, 4, 96)

    def _scores(self, similarity: dict[str, Any], balance: dict[str, Any], data: MapData) -> dict[str, float]:
        return {
            "similarity": float(similarity.get("overall", 0.0)),
            "load_stability": 1.0,
            "resource_balance": float(balance.get("score", 0.0)),
            "chokepoint": 1.0 if data.chokepoints else 0.45,
            "expandability": min(1.0, len(data.settlements) * 0.18),
            "team_fit": 0.9 if data.balance_mode in {"2v2", "3v3", "4v4"} else 0.78,
        }

    def _clamp(self, value: float, low: float, high: float) -> float:
        return round(max(low, min(high, value)), 2)
