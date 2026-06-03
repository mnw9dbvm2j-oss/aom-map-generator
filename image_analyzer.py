from __future__ import annotations

from pathlib import Path

from PIL import Image

from map_schema import MapData, ObjectPoint, PlayerStart, Zone


class ImageAnalyzer:
    """Convert image plus design notes into the 0-100 map schema.

    This first version uses deterministic layout templates and text intent rules.
    A future OpenAI Vision or local CV adapter can return the same MapData object.
    """

    def __init__(self, template_dir: Path) -> None:
        self.template_dir = template_dir

    def analyze(self, image_path: Path | None, map_name: str, players: int, notes: str) -> MapData:
        clean_name = self._safe_name(map_name)
        data = self._base_symmetric_map(clean_name, players)
        data.design_notes = [line.strip() for line in notes.splitlines() if line.strip()]
        data.source_features = self._extract_image_features(image_path)
        self._apply_image_feature_hints(data)

        lowered = notes.lower()

        if "중앙" in notes and ("금광" in notes or "gold" in lowered):
            data.gold_mines.append(ObjectPoint("central bonus gold mine", 50, 50, 1, 0, "중앙 위험 보상 금광"))
            data.chokepoints.append(Zone("central contest area", 50, 50, 9, "chokepoint", "중앙 교전 구역"))

        if "북쪽" in notes and ("방어" in notes or "유리" in notes):
            data.terrain.append(Zone("north defensive highland", 50, 18, 18, "hill", "북쪽 방어형 고지대"))
            data.forests.append(Zone("north cover forest", 50, 13, 13, "forest", "북쪽 방어 숲"))

        if "강" in notes or "river" in lowered:
            data.water.append(Zone("central river", 50, 50, 7, "river", "중앙 세로 강"))
            data.chokepoints.extend(
                [
                    Zone("north ford", 50, 32, 4, "ford", "북쪽 강 건널목"),
                    Zone("south ford", 50, 68, 4, "ford", "남쪽 강 건널목"),
                ]
            )

        if "호수" in notes or "lake" in lowered:
            data.water.append(Zone("central lake", 50, 50, 14, "lake", "중앙 호수"))

        if image_path is not None:
            data.design_notes.append(f"source_image: {image_path}")
        else:
            data.design_notes.append("source_image: not selected; generated from text template")

        return data

    def _extract_image_features(self, image_path: Path | None) -> dict[str, float | str]:
        if image_path is None or not image_path.exists():
            return {
                "analysis_mode": "text_template",
                "water_ratio": 0.0,
                "forest_ratio": 0.0,
                "mountain_ratio": 0.0,
                "road_ratio": 0.0,
                "left_right_symmetry": 0.75,
                "top_bottom_symmetry": 0.55,
            }

        try:
            image = Image.open(image_path).convert("RGB").resize((80, 80))
        except Exception:
            return {"analysis_mode": "image_load_failed"}

        pixels = list(image.getdata())
        total = max(1, len(pixels))
        water = forest = mountain = road = 0
        for r, g, b in pixels:
            if b > r + 25 and b > g + 10:
                water += 1
            elif g > r + 15 and g > b + 5:
                forest += 1
            elif abs(r - g) < 28 and abs(g - b) < 28 and 70 <= r <= 180:
                mountain += 1
            elif r > 160 and g > 130 and b < 110:
                road += 1

        return {
            "analysis_mode": "color_heuristic",
            "water_ratio": round(water / total, 3),
            "forest_ratio": round(forest / total, 3),
            "mountain_ratio": round(mountain / total, 3),
            "road_ratio": round(road / total, 3),
            "left_right_symmetry": self._estimate_symmetry(image, "lr"),
            "top_bottom_symmetry": self._estimate_symmetry(image, "tb"),
        }

    def _estimate_symmetry(self, image: Image.Image, mode: str) -> float:
        width, height = image.size
        matches = 0
        samples = 0
        for y in range(height):
            for x in range(width // 2):
                if mode == "lr":
                    a = image.getpixel((x, y))
                    b = image.getpixel((width - 1 - x, y))
                else:
                    a = image.getpixel((y % width, x))
                    b = image.getpixel((y % width, height - 1 - x))
                diff = sum(abs(a[i] - b[i]) for i in range(3))
                matches += max(0, 255 * 3 - diff)
                samples += 255 * 3
        return round(matches / max(1, samples), 3)

    def _apply_image_feature_hints(self, data: MapData) -> None:
        water_ratio = float(data.source_features.get("water_ratio", 0.0))
        forest_ratio = float(data.source_features.get("forest_ratio", 0.0))
        mountain_ratio = float(data.source_features.get("mountain_ratio", 0.0))
        road_ratio = float(data.source_features.get("road_ratio", 0.0))

        if water_ratio >= 0.18 and not any(zone.name == "central lake" for zone in data.water):
            data.water.append(Zone("image detected central water", 50, 50, 16, "lake", "이미지 색상 분석으로 감지된 중앙 물 지형"))
        if forest_ratio >= 0.22:
            data.forests.append(Zone("image detected large forest", 50, 28, 12, "forest", "이미지 색상 분석으로 감지된 대형 숲"))
        if mountain_ratio >= 0.18:
            data.terrain.append(Zone("image detected ridge", 50, 74, 14, "hill", "이미지 색상 분석으로 감지된 능선"))
        if road_ratio >= 0.08:
            data.chokepoints.append(Zone("image detected main route", 50, 50, 5, "pass", "이미지 색상 분석으로 감지된 주요 통로"))

    def _base_symmetric_map(self, map_name: str, players: int) -> MapData:
        starts = self._player_starts(players)
        data = MapData(map_name=map_name, players=players, player_starts=starts)

        data.terrain.extend(
            [
                Zone("main land", 50, 50, 48, "land", "기본 평지"),
                Zone("west hills", 18, 52, 10, "hill", "서쪽 능선"),
                Zone("east hills", 82, 48, 10, "hill", "동쪽 능선"),
            ]
        )
        data.water.extend(
            [
                Zone("north pond", 50, 8, 7, "lake", "북쪽 작은 물"),
                Zone("south pond", 50, 92, 7, "lake", "남쪽 작은 물"),
            ]
        )
        data.forests.extend(
            [
                Zone("p1 back forest", 14, 50, 8, "forest", "1번 후방 숲"),
                Zone("p2 back forest", 86, 50, 8, "forest", "2번 후방 숲"),
                Zone("northwest forest", 28, 22, 9, "forest", "북서 숲"),
                Zone("southeast forest", 72, 78, 9, "forest", "남동 숲"),
            ]
        )

        for start in starts:
            side = -1 if start.x < 50 else 1
            data.gold_mines.append(ObjectPoint(f"p{start.player} safe gold", start.x + side * 7, start.y + 7, 1, 0, "시작 안전 금광"))
            data.gold_mines.append(ObjectPoint(f"p{start.player} forward gold", start.x + side * 18, start.y - 8, 1, 0, "전진 확장 금광"))
            data.animals.append(ObjectPoint(f"p{start.player} hunt", start.x + side * 5, start.y - 6, 6, 0, "초반 사냥감"))
            data.settlements.append(ObjectPoint(f"p{start.player} settlement", start.x + side * 16, start.y + 10, 1, 0, "확장 정착지"))

        data.relics.extend(
            [
                ObjectPoint("north relic", 50, 26, 1, 0, "북쪽 유물"),
                ObjectPoint("south relic", 50, 74, 1, 0, "남쪽 유물"),
            ]
        )
        data.chokepoints.extend(
            [
                Zone("middle north pass", 50, 38, 5, "pass", "중앙 북쪽 통로"),
                Zone("middle south pass", 50, 62, 5, "pass", "중앙 남쪽 통로"),
            ]
        )
        return data

    def _player_starts(self, players: int) -> list[PlayerStart]:
        if players <= 2:
            return [PlayerStart(1, 20, 50), PlayerStart(2, 80, 50)]
        if players == 4:
            return [PlayerStart(1, 20, 35), PlayerStart(2, 80, 65), PlayerStart(3, 20, 65), PlayerStart(4, 80, 35)]
        if players == 6:
            return [
                PlayerStart(1, 18, 30),
                PlayerStart(2, 82, 70),
                PlayerStart(3, 18, 50),
                PlayerStart(4, 82, 50),
                PlayerStart(5, 18, 70),
                PlayerStart(6, 82, 30),
            ]
        return [
            PlayerStart(1, 18, 24),
            PlayerStart(2, 82, 76),
            PlayerStart(3, 18, 40),
            PlayerStart(4, 82, 60),
            PlayerStart(5, 18, 60),
            PlayerStart(6, 82, 40),
            PlayerStart(7, 18, 76),
            PlayerStart(8, 82, 24),
        ]

    def _safe_name(self, name: str) -> str:
        cleaned = "".join(ch if ch.isalnum() or ch in "_-" else "_" for ch in name.strip())
        return cleaned or "custom_map"
