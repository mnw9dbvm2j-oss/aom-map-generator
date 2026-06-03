from __future__ import annotations

from pathlib import Path
from typing import Protocol

from map_schema import MapData, ObjectPoint, Zone


class Translator(Protocol):
    def t(self, key: str, **kwargs: object) -> str:
        ...


class XSGenerator:
    def __init__(self, template_dir: Path, translator: Translator | None = None) -> None:
        self.template_dir = template_dir
        self.translator = translator
        self.objects = self._load_key_values(template_dir / "aom_objects.txt")
        self.terrains = self._load_key_values(template_dir / "aom_terrains.txt")

    def generate(self, data: MapData) -> str:
        lines: list[str] = []
        lines.append(f"// {self.t('xs.comment_generated')}")
        lines.append(f"// {self.t('xs.comment_target')}")
        lines.append(f"// {self.t('xs.comment_coordinates')}")
        lines.append(f"// {self.t('xs.comment_templates')}")
        lines.append("")
        lines.append("void main(void)")
        lines.append("{")
        lines.append(f"   // {self.t('xs.comment_map')}: {data.map_name}")
        lines.append("   int numPlayers = rmGetNumberPlayers();")
        lines.append(f"   rmSetStatusText(\"{self.t('xs.status_initializing')}\", 0.01);")
        lines.append("   int mapSize = 260;")
        lines.append("   if (cNumberNonGaiaPlayers > 4) mapSize = 300;")
        lines.append("   if (cNumberNonGaiaPlayers > 6) mapSize = 340;")
        lines.append(f"   rmSetMapSize(mapSize, mapSize);")
        lines.append(f"   rmTerrainInitialize(\"{self.terrain('base_land')}\", 0.0);")
        lines.append("   rmSetLightingSet(\"default\");")
        lines.append("")
        lines.append(f"   // {self.t('xs.comment_player_starts')}")
        for start in data.player_starts:
            lines.append(f"   if (numPlayers >= {start.player}) rmSetPlayerLocation({start.player}, {self.f(start.x)}, {self.f(start.y)});")
        lines.append("")
        lines.extend(self._areas(data.terrain, "terrain"))
        lines.extend(self._areas(data.water, "water"))
        lines.extend(self._areas(data.forests, "forest"))
        lines.extend(self._areas(data.chokepoints, "chokepoint"))
        lines.append("   rmBuildAllAreas();")
        lines.append("")
        lines.extend(self._starting_objects())
        lines.extend(self._objects(data.gold_mines, "gold_mine", "Gold mine"))
        lines.extend(self._objects(data.animals, "huntable", "Huntable"))
        lines.extend(self._objects(data.settlements, "settlement", "Settlement"))
        lines.extend(self._objects(data.relics, "relic", "Relic"))
        lines.append("")
        lines.append(f"   rmSetStatusText(\"{self.t('xs.status_complete')}\", 1.0);")
        lines.append("}")
        return "\n".join(lines) + "\n"

    def _areas(self, zones: list[Zone], group: str) -> list[str]:
        lines: list[str] = []
        for index, zone in enumerate(zones, start=1):
            area_var = f"{group}Area{index}"
            terrain = self._terrain_for_zone(zone)
            lines.append(f"   // {zone.name}: {zone.notes}")
            lines.append(f"   int {area_var} = rmCreateArea(\"{zone.name}\");")
            lines.append(f"   rmSetAreaLocation({area_var}, {self.f(zone.x)}, {self.f(zone.y)});")
            lines.append(f"   rmSetAreaSize({area_var}, {self.area_size(zone.radius)}, {self.area_size(zone.radius * 1.25)});")
            if zone.kind == "forest":
                lines.append(f"   rmSetAreaForestType({area_var}, \"{self.terrain('forest_type')}\");")
            else:
                lines.append(f"   rmSetAreaTerrainType({area_var}, \"{terrain}\");")
            if zone.kind in {"hill", "cliff"}:
                lines.append(f"   rmSetAreaBaseHeight({area_var}, 3.0);")
            if zone.kind in {"water", "river", "lake"}:
                lines.append(f"   rmSetAreaWaterType({area_var}, \"{terrain}\");")
            lines.append(f"   rmSetAreaCoherence({area_var}, 0.65);")
            lines.append("")
        return lines

    def _starting_objects(self) -> list[str]:
        lines: list[str] = []
        lines.append(f"   // {self.t('xs.comment_starting_objects')}")
        lines.append("   int startingSettlementDef = rmCreateObjectDef(\"starting settlement\");")
        lines.append(f"   rmAddObjectDefItem(startingSettlementDef, \"{self.object('starting_settlement')}\", 1, 0.0);")
        lines.append("   int startingTowerDef = rmCreateObjectDef(\"starting tower\");")
        lines.append(f"   rmAddObjectDefItem(startingTowerDef, \"{self.object('starting_tower')}\", 1, 0.0);")
        lines.append("   int startingFoodDef = rmCreateObjectDef(\"starting food\");")
        lines.append(f"   rmAddObjectDefItem(startingFoodDef, \"{self.object('starting_food')}\", 6, 4.0);")
        lines.append("   int i = 0;")
        lines.append("   for (i = 1; i <= numPlayers; i++) {")
        lines.append("      rmPlaceObjectDefAtLoc(startingSettlementDef, i, rmGetPlayerLocationX(i), rmGetPlayerLocationZ(i));")
        lines.append("      rmPlaceObjectDefAtLoc(startingTowerDef, i, rmGetPlayerLocationX(i), rmGetPlayerLocationZ(i));")
        lines.append("      rmPlaceObjectDefAtLoc(startingFoodDef, 0, rmGetPlayerLocationX(i), rmGetPlayerLocationZ(i));")
        lines.append("   }")
        lines.append("")
        return lines

    def _objects(self, points: list[ObjectPoint], template_key: str, label: str) -> list[str]:
        lines: list[str] = []
        object_name = self.object(template_key)
        for index, point in enumerate(points, start=1):
            def_var = f"{template_key}Def{index}"
            lines.append(f"   // {point.name}: {point.notes}")
            lines.append(f"   int {def_var} = rmCreateObjectDef(\"{label} {index}\");")
            lines.append(f"   rmAddObjectDefItem({def_var}, \"{object_name}\", {point.count}, 2.0);")
            lines.append(f"   rmPlaceObjectDefAtLoc({def_var}, 0, {self.f(point.x)}, {self.f(point.y)});")
            lines.append("")
        return lines

    def _terrain_for_zone(self, zone: Zone) -> str:
        if zone.kind in {"water", "river", "lake"}:
            return self.terrain("water")
        if zone.kind == "forest":
            return self.terrain("forest_floor")
        if zone.kind in {"hill", "cliff"}:
            return self.terrain("hill")
        if zone.kind in {"pass", "ford", "chokepoint"}:
            return self.terrain("road")
        return self.terrain("base_land")

    def object(self, key: str) -> str:
        return self.objects.get(key, key)

    def terrain(self, key: str) -> str:
        return self.terrains.get(key, key)

    def t(self, key: str, **kwargs: object) -> str:
        if self.translator is None:
            return key
        return self.translator.t(key, **kwargs)

    def f(self, value: float) -> str:
        return f"{max(0.0, min(1.0, value / 100.0)):.3f}"

    def area_size(self, radius: float) -> str:
        size = max(0.001, min(0.15, (radius / 100.0) ** 2))
        return f"{size:.4f}"

    def _load_key_values(self, path: Path) -> dict[str, str]:
        values: dict[str, str] = {}
        if not path.exists():
            return values
        for raw_line in path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip()
        return values
