from __future__ import annotations

from html import escape
from pathlib import Path
from typing import Any

from map_schema import MapData


class ReportGenerator:
    def __init__(self, translator: object | None = None) -> None:
        self.translator = translator

    def validation_report(self, data: MapData, xs_validation: dict[str, list[str]], balance_metrics: dict[str, Any], output_path: Path) -> Path:
        vision = data.validation.get("vision", {})
        locator = data.validation.get("aom_locator", {})
        feedback = data.validation.get("load_feedback", {})
        sections = [
            self._section("XS Load Priority", self._dict({
                "xs_mode": data.validation.get("xs_mode", ""),
                "xs_template": data.validation.get("xs_template", ""),
                "minimal_load_test_generated": data.validation.get("minimal_load_test_generated", False),
                "safe_generated_map_generated": data.validation.get("safe_generated_map_generated", False),
                "image_based_map_generated": data.validation.get("image_based_map_generated", False),
            })),
            self._section("XS Debug Risk Lists", self._dict(data.validation.get("xs_debug", {}))),
            self._section(self.t("reports.vision_status"), self._dict(vision)),
            self._section(self.t("reports.ocr_status"), self._list(vision.get("keywords", []), self.t("reports.no_ocr_keywords"))),
            self._section(self.t("reports.contour_result"), self._dict(data.validation.get("contours", {})) + self._list(data.validation.get("contour_notes", []), self.t("reports.no_contours"))),
            self._section(self.t("reports.validation_summary"), self._list(data.validation.get("errors", []), self.t("reports.no_errors")) + self._list(data.validation.get("warnings", []), self.t("reports.no_warnings"))),
            self._section(self.t("reports.xs_structure_check"), self._list(xs_validation.get("errors", []), self.t("reports.no_errors")) + self._list(xs_validation.get("warnings", []), self.t("reports.no_warnings"))),
            self._section(self.t("reports.auto_corrections"), self._list(data.corrections, self.t("reports.no_corrections"))),
            self._section(self.t("reports.install_path_check"), self._dict(locator) + self._list(locator.get("notes", []), self.t("reports.no_install_notes"))),
            self._section(self.t("reports.template_check"), self._list([item for item in data.corrections if "aom_" in item or "templates" in item], self.t("reports.templates_ok"))),
            self._section(self.t("reports.team_layout_check"), f"<p>{escape(str(data.balance_mode))}</p>"),
            self._section(self.t("reports.load_feedback"), self._dict(feedback) + self._list(data.validation.get("feedback_recommendations", []), self.t("reports.no_feedback"))),
            self._section(self.t("reports.balance_metrics"), self._table(balance_metrics)),
            self._section(self.t("reports.fix_guide_title"), f"<p>{escape(self.t('reports.fix_guide'))}</p>"),
        ]
        return self._write(output_path, self.t("reports.validation_title"), "\n".join(sections))

    def similarity_report(self, data: MapData, output_path: Path, source_image: Path | None = None, preview_image: Path | None = None) -> Path:
        metrics = data.similarity.get("metrics", {})
        details = data.similarity.get("details", {})
        rows = "".join(f"<tr><th>{escape(str(key))}</th><td>{float(value):.3f}</td></tr>" for key, value in metrics.items())
        detail_rows = "".join(f"<tr><th>{escape(str(key))}</th><td>{escape(str(value))}</td></tr>" for key, value in details.items())
        body = (
            f"<p>{escape(str(data.similarity.get('goal', '')))}</p>"
            f"<p><strong>{escape(self.t('reports.overall_similarity'))}:</strong> {float(data.similarity.get('overall', 0.0)):.3f}</p>"
            f"{self._image_compare(source_image, preview_image)}"
            f"<h2>유사도 세부 값</h2><table>{detail_rows}</table>"
            f"<table>{rows}</table>"
            f"<p>{escape(self.t('reports.stability_priority'))}</p>"
        )
        return self._write(output_path, self.t("reports.similarity_title"), body)

    def _write(self, output_path: Path, title: str, body: str) -> Path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        html = f"""<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <title>{escape(title)}</title>
  <style>
    body {{ font-family: 'Malgun Gothic', Arial, sans-serif; margin: 32px; line-height: 1.55; color: #1f2933; }}
    h1, h2 {{ color: #263238; }}
    table {{ border-collapse: collapse; width: 100%; margin: 12px 0; }}
    th, td {{ border: 1px solid #cfd8dc; padding: 8px 10px; text-align: left; }}
    th {{ background: #edf2f7; }}
    li {{ margin: 4px 0; }}
    .compare {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 18px; }}
    .compare img {{ max-width: 100%; border: 1px solid #cfd8dc; }}
  </style>
</head>
<body>
  <h1>{escape(title)}</h1>
  {body}
</body>
</html>
"""
        output_path.write_text(html, encoding="utf-8")
        return output_path

    def _section(self, title: str, body: str) -> str:
        return f"<h2>{escape(title)}</h2>\n{body}"

    def _list(self, items: list[str], empty: str) -> str:
        if not items:
            return f"<p>{escape(empty)}</p>"
        return "<ul>" + "".join(f"<li>{escape(str(item))}</li>" for item in items) + "</ul>"

    def _dict(self, data: Any) -> str:
        if not data:
            return "<p>-</p>"
        if isinstance(data, dict):
            rows = "".join(f"<tr><th>{escape(str(key))}</th><td>{escape(str(value))}</td></tr>" for key, value in data.items())
            return f"<table>{rows}</table>"
        return f"<p>{escape(str(data))}</p>"

    def _image_compare(self, source_image: Path | None, preview_image: Path | None) -> str:
        source = source_image.resolve() if source_image and source_image.exists() else None
        preview = preview_image.resolve() if preview_image and preview_image.exists() else None
        if not source and not preview:
            return ""
        source_html = f'<img src="{source.as_uri()}" alt="source" />' if source else f"<p>{escape(self.t('reports.no_source_image'))}</p>"
        preview_html = f'<img src="{preview.as_uri()}" alt="preview" />' if preview else ""
        return (
            f"<h2>{escape(self.t('reports.image_comparison'))}</h2>"
            "<div class=\"compare\">"
            f"<div><h3>{escape(self.t('reports.source_image'))}</h3>{source_html}</div>"
            f"<div><h3>{escape(self.t('reports.preview_image'))}</h3>{preview_html}</div>"
            "</div>"
        )

    def _table(self, metrics: dict[str, Any]) -> str:
        rows = []
        for player in metrics.get("players", []):
            rows.append(
                "<tr>"
                f"<td>{player.get('player')}</td>"
                f"<td>{player.get('gold_distance')}</td>"
                f"<td>{player.get('forest_distance')}</td>"
                f"<td>{player.get('hunt_distance')}</td>"
                f"<td>{player.get('settlement_distance')}</td>"
                f"<td>{player.get('center_distance')}</td>"
                "</tr>"
            )
        return (
            f"<table><tr><th>{self.t('reports.player')}</th><th>{self.t('reports.gold')}</th><th>{self.t('reports.forest')}</th><th>{self.t('reports.hunt')}</th><th>{self.t('reports.settlement')}</th><th>{self.t('reports.center')}</th></tr>"
            + "".join(rows)
            + "</table>"
        )

    def t(self, key: str) -> str:
        if self.translator is not None and hasattr(self.translator, "t"):
            return str(self.translator.t(key))
        return key
