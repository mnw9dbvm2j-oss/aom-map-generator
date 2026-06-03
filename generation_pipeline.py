from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from aom_locator import AoMLocator
from advanced_similarity import AdvancedSimilarity
from aom_balance_engine import AoMBalanceEngine
from auto_corrector import AutoCorrector
from balance_checker import BalanceChecker
from contour_extractor import ContourExtractor
from feedback_loop import FeedbackLoop
from image_stage_generator import ImageStageGenerator
from image_analyzer import ImageAnalyzer
from load_test_helper import LoadTestHelper
from map_validator import BalanceMetrics, MapValidator
from map_schema import ObjectPoint, PlayerStart
from map_graph import MapGraphBuilder
from map_structure_extractor import MapStructureExtractor
from map_vectorizer import MapVectorizer
from map_evolution import MapEvolutionEngine
from preview_renderer import PreviewRenderer
from report_generator import ReportGenerator
from similarity import SimilarityAnalyzer
from template_validator import TemplateValidator
from text_extractor import TextExtractor
from team_layout import TeamLayout
from user_corrections import UserCorrections
from vision_adapter import VisionAdapter
from vision_map_interpreter import VisionMapInterpreter
from xs_generator import XSGenerator
from xs_validator import XSValidator
from xs_template_manager import XSTemplateManager
from xs_debugger import XSDebugger


@dataclass
class GenerationResult:
    map_data: object
    xs_code: str
    files: dict[str, Path]
    validation: dict[str, list[str]]
    xs_validation: dict[str, list[str]]
    balance_text: str


class GenerationPipeline:
    def __init__(self, template_dir: Path, output_dir: Path, translator: object) -> None:
        self.template_dir = template_dir
        self.output_dir = output_dir
        self.translator = translator
        self.template_validator = TemplateValidator(template_dir)
        self.analyzer = ImageAnalyzer(template_dir)
        self.extractor = TextExtractor(template_dir)
        self.vision = VisionAdapter()
        self.intent_interpreter = VisionMapInterpreter()
        self.contours = ContourExtractor(output_dir / "analysis_tuning.json")
        self.user_corrections = UserCorrections(output_dir / "user_corrections.json")
        self.team_layout = TeamLayout()
        self.corrector = AutoCorrector()
        self.map_validator = MapValidator()
        self.aom_balance_engine = AoMBalanceEngine()
        self.balance_metrics = BalanceMetrics()
        self.balance_checker = BalanceChecker(translator)
        self.similarity = SimilarityAnalyzer()
        self.advanced_similarity = AdvancedSimilarity()
        self.structure_extractor = MapStructureExtractor()
        self.graph_builder = MapGraphBuilder()
        self.vectorizer = MapVectorizer()
        self.evolution = MapEvolutionEngine(output_dir)
        self.generator = XSGenerator(template_dir, translator)
        self.template_manager = XSTemplateManager(template_dir, output_dir)
        self.image_stage_generator = ImageStageGenerator(output_dir)
        self.xs_debugger = XSDebugger()
        self.xs_validator = XSValidator()
        self.preview = PreviewRenderer()
        self.reports = ReportGenerator(translator)
        self.locator = AoMLocator(output_dir / "settings.json")
        self.load_helper = LoadTestHelper(output_dir)
        self.feedback_loop = FeedbackLoop()

    def run(self, image_path: Path | None, map_name: str, players: int, notes: str, balance_mode: str) -> GenerationResult:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        template_changes = self.template_validator.validate_and_repair()
        image_notes = self.extractor.extract(image_path)
        combined_notes = "\n".join(part for part in [notes, image_notes] if part)
        data = self.analyzer.analyze(image_path=image_path, map_name=map_name, players=players, notes=combined_notes)
        data.balance_mode = balance_mode
        data.corrections.extend(template_changes)
        vision_result = self.vision.analyze(image_path, data)
        map_intent = self.intent_interpreter.interpret(image_path, combined_notes, data)
        if vision_result.extracted_text:
            combined_notes = "\n".join([combined_notes, vision_result.extracted_text])
        self.team_layout.apply(data, balance_mode)
        contour_result = self.contours.extract(image_path)
        self._apply_contours(data, contour_result.zones)
        data.corrections.extend(self.user_corrections.apply(data))
        map_structure = self.structure_extractor.extract(data, map_intent, combined_notes)
        data.corrections.extend(self.structure_extractor.apply_to_map(data, map_structure))
        data.corrections.extend(self.team_layout.move_blocked_starts(data))

        self.corrector.repair(data)
        balance_corrections = self.aom_balance_engine.safe_correct(data)
        data.corrections.extend(balance_corrections)
        validation = self.map_validator.validate(data)
        balance_report = self.balance_checker.check(data)
        data.balance_rules = balance_report.rules
        metrics = self.balance_metrics.calculate(data)
        self.similarity.analyze(data)
        vector_map = self.vectorizer.from_map_data(data)
        map_graph = self.graph_builder.build(data, map_structure)
        advanced_similarity = self.advanced_similarity.evaluate(data, vector_map, map_graph)
        balance_engine_result = self.aom_balance_engine.evaluate(data)
        aom_path, locator_notes = self.locator.locate()
        feedback = self.load_helper.read_feedback()
        feedback_recommendations = self.feedback_loop.recommendations(feedback)
        data.validation["vision"] = vision_result.raw
        data.validation["map_intent"] = map_intent.to_dict()
        data.validation["map_structure"] = map_structure.to_dict()
        data.validation["map_graph"] = map_graph.to_dict()
        data.validation["contours"] = contour_result.raw
        data.validation["contour_notes"] = contour_result.notes
        data.validation["analysis_tuning"] = self.contours.tuning().to_dict()
        data.validation["user_corrections_path"] = str(self.user_corrections.path)
        data.validation["aom_locator"] = {"path": str(aom_path) if aom_path else "", "notes": locator_notes}
        data.validation["load_feedback"] = feedback
        data.validation["feedback_recommendations"] = feedback_recommendations

        template_outputs = self.template_manager.write_outputs("safe")
        image_stage_outputs = self.image_stage_generator.write_outputs(data)
        template_outputs.update(image_stage_outputs)
        xs_code = template_outputs["generated"].read_text(encoding="utf-8")
        xs_validation = self.xs_validator.validate(xs_code, data)
        debug_result = self.xs_debugger.inspect(template_outputs["generated"])
        if xs_validation.get("errors") or debug_result.errors:
            rollback_code = template_outputs["safe"].read_text(encoding="utf-8")
            template_outputs["generated"].write_text(rollback_code, encoding="utf-8")
            xs_code = rollback_code
            xs_validation = self.xs_validator.validate(xs_code, data)
            debug_result = self.xs_debugger.inspect(template_outputs["generated"])
            data.corrections.append("이미지 통합 XS 구조 검사 실패로 safe_generated_map.xs 구조로 자동 롤백했습니다.")
        data.validation["xs_mode"] = "image_staged"
        data.validation["xs_template"] = "safe template + image feature flags"
        data.validation["minimal_load_test_generated"] = template_outputs["minimal"].exists()
        data.validation["safe_generated_map_generated"] = template_outputs["safe"].exists()
        data.validation["image_based_map_generated"] = template_outputs["generated"].exists()
        data.validation["image_stage_files"] = {key: str(path) for key, path in image_stage_outputs.items()}
        data.validation["xs_debug"] = {
            "passed": debug_result.passed,
            "risky_functions": debug_result.risky_functions,
            "risky_objects": debug_result.risky_objects,
            "risky_terrains": debug_result.risky_terrains,
            "errors": debug_result.errors,
            "warnings": debug_result.warnings,
        }
        fatal_errors = validation.get("errors", []) + xs_validation.get("errors", [])
        if fatal_errors:
            log_path = self.output_dir / "generation_error.log"
            log_path.write_text("\n".join(fatal_errors), encoding="utf-8")
            raise RuntimeError("; ".join(fatal_errors))

        files = {
            "json": self.output_dir / "generated_map.json",
            "xs": self.output_dir / "generated_map.xs",
            "preview": self.output_dir / "generated_preview.png",
            "validation_report": self.output_dir / "validation_report.html",
            "similarity_report": self.output_dir / "similarity_report.html",
            "accuracy_report": self.output_dir / "map_accuracy_report.html",
            "comparison_preview": self.output_dir / "generated_comparison.png",
            "map_intent": self.output_dir / "map_intent.json",
            "map_structure": self.output_dir / "map_structure.json",
            "map_graph": self.output_dir / "map_graph.json",
            "vector_map": self.output_dir / "vector_map.json",
            "advanced_similarity": self.output_dir / "advanced_similarity.json",
            "balance_engine": self.output_dir / "aom_balance_report.json",
            "minimal_load_test": template_outputs["minimal"],
            "safe_generated_map": template_outputs["safe"],
            "test_gold": template_outputs["gold"],
            "test_forest": template_outputs["forest"],
            "test_food": template_outputs["food"],
            "test_settlement": template_outputs["settlement"],
            "test_image_players": template_outputs["image_players"],
            "test_image_water": template_outputs["image_water"],
            "test_image_forest": template_outputs["image_forest"],
            "test_image_gold": template_outputs["image_gold"],
            "test_image_food": template_outputs["image_food"],
            "test_image_settlement": template_outputs["image_settlement"],
        }

        files["json"].write_text(json.dumps(data.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
        files["xs"].write_text(xs_code, encoding="utf-8")
        (self.output_dir / "generation_log.json").write_text(json.dumps({
            "files": {key: str(value) for key, value in files.items()},
            "vision": vision_result.raw,
            "contours": contour_result.raw,
            "aom_locator": data.validation["aom_locator"],
            "feedback_recommendations": feedback_recommendations,
        }, ensure_ascii=False, indent=2), encoding="utf-8")
        self.preview.render(data, files["preview"])
        self.preview.render_comparison(data, image_path, files["preview"], files["comparison_preview"])
        self.intent_interpreter.write(map_intent, files["map_intent"])
        self.structure_extractor.write(map_structure, files["map_structure"])
        self.graph_builder.write(map_graph, files["map_graph"])
        self.vectorizer.write(vector_map, files["vector_map"])
        files["advanced_similarity"].write_text(json.dumps(advanced_similarity.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
        files["balance_engine"].write_text(json.dumps(balance_engine_result.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
        self.reports.validation_report(data, xs_validation, metrics, files["validation_report"])
        self.reports.similarity_report(data, files["similarity_report"], image_path, files["preview"])
        self._accuracy_report(files["accuracy_report"], data, files["comparison_preview"], advanced_similarity.to_dict(), balance_engine_result.to_dict())
        evolution_result = self.evolution.evolve(data, generations=2, count=5)
        data.validation["candidate_recommendations"] = evolution_result.get("final_ranking", {}).get("recommendations", {})
        (self.output_dir / "candidate_recommendations.json").write_text(json.dumps(data.validation["candidate_recommendations"], ensure_ascii=False, indent=2), encoding="utf-8")

        return GenerationResult(
            map_data=data,
            xs_code=xs_code,
            files=files,
            validation=validation,
            xs_validation=xs_validation,
            balance_text=balance_report.to_text(),
        )

    def _accuracy_report(self, output_path: Path, data: object, comparison: Path, advanced: dict[str, object], balance: dict[str, object]) -> None:
        rows = "".join(f"<tr><th>{key}</th><td>{value}</td></tr>" for key, value in advanced.get("scores", {}).items())
        corrections = "".join(f"<li>{item}</li>" for item in getattr(data, "corrections", []))
        html = f"""<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <title>Map Accuracy Report</title>
  <style>
    body {{ font-family: 'Malgun Gothic', Arial, sans-serif; margin: 32px; line-height: 1.55; color: #1f2933; }}
    img {{ max-width: 100%; border: 1px solid #cfd8dc; }}
    table {{ border-collapse: collapse; width: 100%; margin: 12px 0; }}
    th, td {{ border: 1px solid #cfd8dc; padding: 8px 10px; text-align: left; }}
    th {{ background: #edf2f7; }}
  </style>
</head>
<body>
  <h1>Map Accuracy Report</h1>
  <h2>원본 / 생성 / 차이 비교</h2>
  <img src="{comparison.resolve().as_uri()}" alt="comparison">
  <h2>유사도 점수</h2>
  <p>Overall: {advanced.get("overall", 0)}</p>
  <table>{rows}</table>
  <h2>밸런스 검사</h2>
  <pre>{json.dumps(balance, ensure_ascii=False, indent=2)}</pre>
  <h2>자동 수정 내역</h2>
  <ul>{corrections}</ul>
</body>
</html>
"""
        output_path.write_text(html, encoding="utf-8")

    def _apply_contours(self, data: object, zones: dict[str, list[object]]) -> None:
        if zones.get("water"):
            data.water = zones["water"]
            data.corrections.append("이미지 물 윤곽을 우선 반영했습니다.")
        if zones.get("forest"):
            data.forests = zones["forest"]
            data.corrections.append("이미지 숲 윤곽을 우선 반영했습니다.")
        for zone in zones.get("mountain", []):
            data.terrain.append(zone)
        for zone in zones.get("road", []):
            data.chokepoints.append(zone)
        if zones.get("player"):
            ordered = sorted(zones["player"], key=lambda zone: (zone.x, zone.y))
            data.player_starts = [PlayerStart(index, zone.x, zone.y) for index, zone in enumerate(ordered[: data.players], start=1)]
            data.corrections.append("이미지 시작 위치 표식을 반영했습니다.")
        if zones.get("gold"):
            data.gold_mines = [ObjectPoint(f"image gold {index}", zone.x, zone.y, 1, 0, "이미지 금광 표식") for index, zone in enumerate(zones["gold"][:12], start=1)]
            data.corrections.append("이미지 금광 표식을 우선 반영했습니다.")
        if zones.get("food"):
            data.animals = [ObjectPoint(f"image food {index}", zone.x, zone.y, 2, 0, "이미지 사냥감 표식") for index, zone in enumerate(zones["food"][:12], start=1)]
            data.corrections.append("이미지 사냥감 표식을 우선 반영했습니다.")
        if zones.get("settlement"):
            data.settlements = [ObjectPoint(f"image settlement {index}", zone.x, zone.y, 1, 0, "이미지 정착지 표식") for index, zone in enumerate(zones["settlement"][:12], start=1)]
            data.corrections.append("이미지 정착지 표식을 우선 반영했습니다.")
