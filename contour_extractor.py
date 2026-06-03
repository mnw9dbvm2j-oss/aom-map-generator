from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from analysis_tuning import AnalysisTuning
from coordinate_mapper import CoordinateMapper
from map_schema import Zone


@dataclass
class ContourResult:
    used_opencv: bool
    zones: dict[str, list[Zone]] = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)
    raw: dict[str, Any] = field(default_factory=dict)


class ContourExtractor:
    MIN_RATIO = 0.015
    MAX_ZONES = 8

    def __init__(self, tuning_path: Path | None = None) -> None:
        self.mapper = CoordinateMapper()
        self.tuning_path = tuning_path

    def tuning(self) -> AnalysisTuning:
        if self.tuning_path is None:
            return AnalysisTuning.from_preset("hand_drawn")
        return AnalysisTuning.load(self.tuning_path)

    def extract(self, image_path: Path | None) -> ContourResult:
        if image_path is None:
            return ContourResult(False, notes=["이미지가 없어 윤곽 추출을 건너뛰었습니다."])
        try:
            return self._extract_with_opencv(image_path)
        except Exception as exc:
            result = self._extract_with_pillow(image_path)
            result.notes.insert(0, f"OpenCV 윤곽 추출을 사용할 수 없어 Pillow 분석으로 전환했습니다: {exc}")
            return result

    def _extract_with_opencv(self, image_path: Path) -> ContourResult:
        import cv2  # type: ignore
        import numpy as np  # type: ignore

        image = cv2.imread(str(image_path))
        if image is None:
            raise RuntimeError("이미지 파일을 열 수 없습니다.")
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        masks = {
            "water": cv2.inRange(hsv, np.array([85, 35, 40]), np.array([130, 255, 255])),
            "forest": cv2.inRange(hsv, np.array([35, 35, 30]), np.array([85, 255, 220])),
            "mountain": cv2.inRange(hsv, np.array([0, 0, 60]), np.array([180, 55, 190])),
            "road": cv2.inRange(hsv, np.array([15, 30, 100]), np.array([35, 180, 255])),
            "gold": cv2.inRange(hsv, np.array([20, 80, 120]), np.array([38, 255, 255])),
            "player": cv2.inRange(hsv, np.array([0, 90, 90]), np.array([10, 255, 255])),
            "food": cv2.inRange(hsv, np.array([5, 60, 60]), np.array([25, 210, 190])),
            "settlement": cv2.inRange(hsv, np.array([0, 0, 190]), np.array([180, 70, 255])),
        }
        zones = {key: self._zones_from_mask(mask, image.shape[1], image.shape[0], key) for key, mask in masks.items()}
        return ContourResult(True, zones=zones, notes=["OpenCV 기반 윤곽 추출을 사용했습니다."], raw=self._summary(zones))

    def _zones_from_mask(self, mask: object, width: int, height: int, kind: str) -> list[Zone]:
        import cv2  # type: ignore

        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        zones: list[Zone] = []
        total = max(1, width * height)
        for index, contour in enumerate(contours):
            area = cv2.contourArea(contour)
            tuning = self.tuning()
            min_ratio = tuning.object_min_ratio() if kind in {"gold", "player", "food", "settlement"} else tuning.min_ratio()
            if area / total < min_ratio:
                continue
            moments = cv2.moments(contour)
            if moments["m00"] == 0:
                continue
            cx = moments["m10"] / moments["m00"] / width * 100
            cy = moments["m01"] / moments["m00"] / height * 100
            radius = max(4.0, min(24.0, (area / total) ** 0.5 * 100))
            zone_kind = {"mountain": "hill"}.get(kind, kind)
            cx, cy = self.mapper.image_to_map(moments["m10"] / moments["m00"], moments["m01"] / moments["m00"], width, height)
            zones.append(Zone(f"contour {kind} {index + 1}", round(cx, 2), round(cy, 2), round(radius, 2), zone_kind, "이미지 윤곽 추출 영역"))
        zones.sort(key=lambda zone: zone.radius, reverse=True)
        return zones[: self.MAX_ZONES]

    def _extract_with_pillow(self, image_path: Path) -> ContourResult:
        from PIL import Image

        image = Image.open(image_path).convert("RGB").resize((80, 80))
        buckets: dict[str, list[tuple[int, int]]] = {"water": [], "forest": [], "mountain": [], "road": [], "gold": [], "player": [], "food": [], "settlement": []}
        for y in range(80):
            for x in range(80):
                r, g, b = image.getpixel((x, y))
                if b > r + 25 and b > g + 10:
                    buckets["water"].append((x, y))
                elif g > r + 15 and g > b + 5:
                    buckets["forest"].append((x, y))
                elif abs(r - g) < 28 and abs(g - b) < 28 and 70 <= r <= 180:
                    buckets["mountain"].append((x, y))
                elif r > 160 and g > 130 and b < 120:
                    buckets["road"].append((x, y))
                if r > 190 and g > 155 and b < 90:
                    buckets["gold"].append((x, y))
                if r > 170 and g < 95 and b < 95:
                    buckets["player"].append((x, y))
                if 100 <= r <= 175 and 55 <= g <= 130 and b < 90:
                    buckets["food"].append((x, y))
                if r > 205 and g > 205 and b > 190:
                    buckets["settlement"].append((x, y))

        zones: dict[str, list[Zone]] = {}
        for kind, points in buckets.items():
            tuning = self.tuning()
            min_ratio = tuning.object_min_ratio() if kind in {"gold", "player", "food", "settlement"} else tuning.min_ratio()
            if len(points) / 6400 < min_ratio:
                zones[kind] = []
                continue
            zones[kind] = self._pillow_components(kind, points, 80, 80)
        return ContourResult(False, zones=zones, notes=["Pillow 기반 색상 영역 분석을 사용했습니다."], raw=self._summary(zones))

    def _pillow_components(self, kind: str, points: list[tuple[int, int]], width: int, height: int) -> list[Zone]:
        point_set = set(points)
        visited: set[tuple[int, int]] = set()
        components: list[list[tuple[int, int]]] = []
        for point in points:
            if point in visited:
                continue
            stack = [point]
            visited.add(point)
            component: list[tuple[int, int]] = []
            while stack:
                x, y = stack.pop()
                component.append((x, y))
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    neighbor = (nx, ny)
                    if neighbor in point_set and neighbor not in visited:
                        visited.add(neighbor)
                        stack.append(neighbor)
            components.append(component)

        tuning = self.tuning()
        ratio = tuning.object_min_ratio() if kind in {"gold", "player", "food", "settlement"} else tuning.min_ratio()
        min_pixels = max(8, int(width * height * ratio))
        zones: list[Zone] = []
        zone_kind = {"mountain": "hill"}.get(kind, kind)
        for index, component in enumerate(sorted(components, key=len, reverse=True), start=1):
            if len(component) < min_pixels:
                continue
            xs = [point[0] for point in component]
            ys = [point[1] for point in component]
            cx, cy = self.mapper.image_to_map(sum(xs) / len(xs), sum(ys) / len(ys), width, height)
            radius = max(4.0, min(22.0, (len(component) / (width * height)) ** 0.5 * 100.0))
            zones.append(Zone(f"pillow {kind} {index}", round(cx, 2), round(cy, 2), round(radius, 2), zone_kind, "Pillow 연결 영역 분석"))
            if len(zones) >= self.MAX_ZONES:
                break
        return zones

    def _summary(self, zones: dict[str, list[Zone]]) -> dict[str, int]:
        return {key: len(value) for key, value in zones.items()}
