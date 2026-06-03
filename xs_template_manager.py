from __future__ import annotations

from pathlib import Path


class XSTemplateManager:
    MODES = {
        "minimal": "minimal_random_map_template.xs",
        "gold": "test_gold_template.xs",
        "forest": "test_forest_template.xs",
        "food": "test_food_template.xs",
        "settlement": "test_settlement_template.xs",
        "safe": "safe_random_map_template.xs",
        "standard": "standard_random_map_template.xs",
        "image": "image_based_random_map_template.xs",
    }

    def __init__(self, template_dir: Path, output_dir: Path) -> None:
        self.template_dir = template_dir
        self.output_dir = output_dir

    def render(self, mode: str) -> str:
        template_name = self.MODES.get(mode, self.MODES["safe"])
        return (self.template_dir / template_name).read_text(encoding="utf-8")

    def write_outputs(self, default_mode: str = "safe") -> dict[str, Path]:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        outputs = {
            "minimal": self.output_dir / "minimal_load_test.xs",
            "gold": self.output_dir / "TEST_GOLD.xs",
            "forest": self.output_dir / "TEST_FOREST.xs",
            "food": self.output_dir / "TEST_FOOD.xs",
            "settlement": self.output_dir / "TEST_SETTLEMENT.xs",
            "safe": self.output_dir / "safe_generated_map.xs",
            "generated": self.output_dir / "generated_map.xs",
        }
        outputs["minimal"].write_text(self.render("minimal"), encoding="utf-8")
        outputs["gold"].write_text(self.render("gold"), encoding="utf-8")
        outputs["forest"].write_text(self.render("forest"), encoding="utf-8")
        outputs["food"].write_text(self.render("food"), encoding="utf-8")
        outputs["settlement"].write_text(self.render("settlement"), encoding="utf-8")
        outputs["safe"].write_text(self.render("safe"), encoding="utf-8")
        outputs["generated"].write_text(self.render(default_mode), encoding="utf-8")
        return outputs
