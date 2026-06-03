from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from coordinate_mapper import CoordinateMapper
from map_schema import MapData, ObjectPoint, PlayerStart, Zone


@dataclass(frozen=True)
class ImageStage:
    key: str
    file_name: str
    enabled_features: set[str]


class ImageStageGenerator:
    STAGES = [
        ImageStage("image_players", "TEST_IMAGE_PLAYERS.xs", {"players"}),
        ImageStage("image_water", "TEST_IMAGE_WATER.xs", {"water"}),
        ImageStage("image_forest", "TEST_IMAGE_FOREST.xs", {"forest"}),
        ImageStage("image_gold", "TEST_IMAGE_GOLD.xs", {"gold"}),
        ImageStage("image_food", "TEST_IMAGE_FOOD.xs", {"food"}),
        ImageStage("image_settlement", "TEST_IMAGE_SETTLEMENT.xs", {"settlement"}),
        ImageStage("generated", "generated_map.xs", {"players", "water", "terrain", "chokepoint", "forest", "gold", "food", "settlement"}),
    ]

    def __init__(self, output_dir: Path) -> None:
        self.output_dir = output_dir
        self.mapper = CoordinateMapper()

    def write_outputs(self, data: MapData) -> dict[str, Path]:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        outputs: dict[str, Path] = {}
        for stage in self.STAGES:
            path = self.output_dir / stage.file_name
            path.write_text(self.render(data, stage.enabled_features), encoding="utf-8")
            outputs[stage.key] = path
        return outputs

    def render(self, data: MapData, features: set[str]) -> str:
        lines: list[str] = [
            "void main(void)",
            "{",
            '   rmSetStatusText("", 0.01);',
            "   rmSetMapSize(200, 200);",
            '   rmTerrainInitialize("GrassA");',
            "",
        ]
        lines.extend(self._player_setup(data.player_starts, data.water, features))
        lines.extend(self._water_areas(data.water, features))
        lines.extend(self._terrain_areas(data.terrain, features))
        lines.extend(self._chokepoint_areas(data.chokepoints, features))
        lines.append("   rmBuildAllAreas();")
        lines.append("")
        lines.extend(self._safe_baseline())
        lines.extend(self._image_forests(data.forests, features))
        lines.extend(self._image_objects(data.gold_mines, features, "gold", "image gold", "gold mine", 1, 1.0))
        lines.extend(self._image_objects(data.animals, features, "food", "image food", "goat", 2, 2.0))
        lines.extend(self._image_objects(data.settlements, features, "settlement", "image settlement", "Settlement", 1, 0.0))
        lines.extend([
            '   rmSetStatusText("", 1.0);',
            "}",
            "",
        ])
        return "\n".join(lines)

    def _player_setup(self, starts: list[PlayerStart], water: list[Zone], features: set[str]) -> list[str]:
        if "players" not in features or not starts:
            return ["   rmPlacePlayersCircular(0.35, 0.35, 0.0);", ""]
        lines = []
        for start in starts[:8]:
            x, y = self._safe_point(start.x, start.y, water, margin=12.0)
            lines.append(f"   if (cNumberNonGaiaPlayers >= {start.player}) rmSetPlayerLocation({start.player}, {self.coord(x)}, {self.coord(y)});")
        lines.append("")
        return lines

    def _terrain_areas(self, zones: list[Zone], features: set[str]) -> list[str]:
        if "terrain" not in features:
            return []
        lines: list[str] = []
        for index, zone in enumerate(zones[:10], start=1):
            var = f"structureTerrainArea{index}"
            terrain = "GrassDirt25" if zone.kind in {"hill", "mountain", "cliff"} else "GrassA"
            lines.extend([
                f'   int {var} = rmCreateArea("structure terrain {index}");',
                f"   rmSetAreaLocation({var}, {self.coord(zone.x, 4.0)}, {self.coord(zone.y, 4.0)});",
                f"   rmSetAreaSize({var}, {self.area_size(zone.radius)}, {self.area_size(zone.radius * 1.2)});",
                f'   rmSetAreaTerrainType({var}, "{terrain}");',
            ])
            lines.extend([
                f"   rmSetAreaCoherence({var}, 0.70);",
                "",
            ])
        return lines

    def _chokepoint_areas(self, zones: list[Zone], features: set[str]) -> list[str]:
        if "chokepoint" not in features:
            return []
        lines: list[str] = []
        for index, zone in enumerate(zones[:12], start=1):
            var = f"structurePassArea{index}"
            lines.extend([
                f'   int {var} = rmCreateArea("structure pass {index}");',
                f"   rmSetAreaLocation({var}, {self.coord(zone.x, 4.0)}, {self.coord(zone.y, 4.0)});",
                f"   rmSetAreaSize({var}, {self.area_size(max(3.0, zone.radius))}, {self.area_size(max(4.0, zone.radius * 1.35))});",
                f'   rmSetAreaTerrainType({var}, "RoadA");',
                f"   rmSetAreaCoherence({var}, 0.85);",
                "",
            ])
        return lines

    def _water_areas(self, zones: list[Zone], features: set[str]) -> list[str]:
        if "water" not in features:
            return []
        lines: list[str] = []
        for index, zone in enumerate(zones[:8], start=1):
            var = f"imageWaterArea{index}"
            lines.extend([
                f'   int {var} = rmCreateArea("image water {index}");',
                f"   rmSetAreaLocation({var}, {self.coord(zone.x, 4.0)}, {self.coord(zone.y, 4.0)});",
                f"   rmSetAreaSize({var}, {self.area_size(zone.radius)}, {self.area_size(zone.radius * 1.25)});",
                f'   rmSetAreaWaterType({var}, "Greek River");',
                f"   rmSetAreaCoherence({var}, 0.65);",
                "",
            ])
        return lines

    def _safe_baseline(self) -> list[str]:
        return [
            '   int startingSettlementID = rmCreateObjectDef("starting settlement");',
            '   rmAddObjectDefItem(startingSettlementID, "Settlement Level 1", 1, 0.0);',
            "   rmSetObjectDefMinDistance(startingSettlementID, 0.0);",
            "   rmSetObjectDefMaxDistance(startingSettlementID, 0.0);",
            "   rmPlaceObjectDefPerPlayer(startingSettlementID, true);",
            "",
            '   int closeGoldID = rmCreateObjectDef("close gold");',
            '   rmAddObjectDefItem(closeGoldID, "gold mine", 1, 1.0);',
            "   rmSetObjectDefMinDistance(closeGoldID, 16.0);",
            "   rmSetObjectDefMaxDistance(closeGoldID, 24.0);",
            "   rmPlaceObjectDefPerPlayer(closeGoldID, true, 1);",
            "",
            '   int closeTreeID = rmCreateObjectDef("close trees");',
            '   rmAddObjectDefItem(closeTreeID, "oak tree", 1, 0.0);',
            "   rmSetObjectDefMinDistance(closeTreeID, 8.0);",
            "   rmSetObjectDefMaxDistance(closeTreeID, 16.0);",
            "   rmPlaceObjectDefPerPlayer(closeTreeID, false, 6);",
            "",
            '   int closeFoodID = rmCreateObjectDef("close food");',
            '   rmAddObjectDefItem(closeFoodID, "goat", 2, 2.0);',
            "   rmSetObjectDefMinDistance(closeFoodID, 10.0);",
            "   rmSetObjectDefMaxDistance(closeFoodID, 18.0);",
            "   rmPlaceObjectDefPerPlayer(closeFoodID, true, 1);",
            "",
            '   int extraSettlementID = rmCreateObjectDef("extra settlement");',
            '   rmAddObjectDefItem(extraSettlementID, "Settlement", 1, 0.0);',
            "   rmSetObjectDefMinDistance(extraSettlementID, 32.0);",
            "   rmSetObjectDefMaxDistance(extraSettlementID, 45.0);",
            "   rmPlaceObjectDefPerPlayer(extraSettlementID, false, 1);",
            "",
        ]

    def _image_forests(self, forests: list[Zone], features: set[str]) -> list[str]:
        if "forest" not in features:
            return []
        points = [
            ObjectPoint(name=zone.name, x=zone.x, y=zone.y, count=max(3, min(8, int(zone.radius))), notes=zone.notes)
            for zone in forests[:12]
        ]
        return self._image_objects(points, features, "forest", "image forest", "oak tree", 4, 4.0)

    def _image_objects(
        self,
        points: list[ObjectPoint],
        features: set[str],
        feature: str,
        label: str,
        object_name: str,
        default_count: int,
        spacing: float,
    ) -> list[str]:
        if feature not in features:
            return []
        lines: list[str] = []
        for index, point in enumerate(points[:16], start=1):
            var = f"{feature}ImageDef{index}"
            count = max(1, min(8, int(point.count or default_count)))
            if feature == "forest":
                count = max(count, default_count)
            lines.extend([
                f'   int {var} = rmCreateObjectDef("{label} {index}");',
                f'   rmAddObjectDefItem({var}, "{object_name}", {count}, {spacing:.1f});',
                f"   rmPlaceObjectDefAtLoc({var}, 0, {self.coord(point.x)}, {self.coord(point.y)}, 1);",
                "",
            ])
        return lines

    def _safe_point(self, x: float, y: float, water: list[Zone], margin: float) -> tuple[float, float]:
        sx = self.mapper.clamp_map(x, margin)
        sy = self.mapper.clamp_map(y, margin)
        for zone in water:
            dx = sx - zone.x
            dy = sy - zone.y
            distance = (dx * dx + dy * dy) ** 0.5
            if distance < zone.radius + 6.0:
                if sx <= 50:
                    sx = self.mapper.clamp_map(zone.x - zone.radius - 8.0, margin)
                else:
                    sx = self.mapper.clamp_map(zone.x + zone.radius + 8.0, margin)
                sy = self.mapper.clamp_map(sy + (8.0 if sy <= 50 else -8.0), margin)
        return sx, sy

    def coord(self, value: float, margin: float = 2.0) -> str:
        return self.mapper.map_to_xs(value, margin)

    def area_size(self, radius: float) -> str:
        return f"{max(0.001, min(0.08, (radius / 100.0) ** 2)):.4f}"
