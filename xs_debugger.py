from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path


SAFE_FUNCTIONS = {
    "void",
    "int",
    "if",
    "for",
    "rmSetStatusText",
    "rmSetMapSize",
    "rmTerrainInitialize",
    "rmPlacePlayersCircular",
    "rmPlacePlayersSquare",
    "rmSetPlayerLocation",
    "rmBuildAllAreas",
    "rmCreateArea",
    "rmSetAreaLocation",
    "rmSetAreaSize",
    "rmSetAreaTerrainType",
    "rmSetAreaForestType",
    "rmSetAreaWaterType",
    "rmSetAreaCoherence",
    "rmCreateObjectDef",
    "rmAddObjectDefItem",
    "rmSetObjectDefMinDistance",
    "rmSetObjectDefMaxDistance",
    "rmPlaceObjectDefPerPlayer",
    "rmPlaceObjectDefAtLoc",
}

SAFE_OBJECTS = {
    "Settlement Level 1",
    "Settlement",
    "gold mine",
    "Gold mine",
    "goat",
    "chicken",
    "oak tree",
    "relic",
}

SAFE_TERRAINS = {"GrassA", "DirtA", "GrassDirt25", "RoadA", "Greek River", "ForestFloorPine", "oak forest"}


@dataclass
class XSDebugResult:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    risky_functions: list[str] = field(default_factory=list)
    risky_objects: list[str] = field(default_factory=list)
    risky_terrains: list[str] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return not self.errors

    def to_text(self) -> str:
        lines = [f"passed: {self.passed}"]
        for title, values in [
            ("errors", self.errors),
            ("warnings", self.warnings),
            ("risky_functions", self.risky_functions),
            ("risky_objects", self.risky_objects),
            ("risky_terrains", self.risky_terrains),
        ]:
            lines.append(title + ":")
            if values:
                lines.extend(f"- {value}" for value in values)
            else:
                lines.append("- none")
        return "\n".join(lines)


class XSDebugger:
    def inspect(self, xs_path: Path) -> XSDebugResult:
        result = XSDebugResult()
        text = xs_path.read_text(encoding="utf-8")
        lines = text.splitlines()
        if text.count("{") != text.count("}"):
            result.errors.append("brace count mismatch")
        if "void main(void)" not in text:
            result.errors.append("missing void main(void)")
        for required in ["rmSetStatusText", "rmSetMapSize", "rmTerrainInitialize", "rmCreateObjectDef", "rmAddObjectDefItem", "rmPlaceObjectDefPerPlayer"]:
            if required not in text:
                result.errors.append(f"missing {required}")
        if "rmPlacePlayersCircular" not in text and "rmSetPlayerLocation" not in text and "rmPlacePlayersSquare" not in text:
            result.errors.append("missing verified player placement")

        for line_no, line in enumerate(lines, start=1):
            stripped = line.strip()
            if not stripped or stripped.startswith("//") or stripped in {"{", "}"} or stripped.startswith("void "):
                continue
            if stripped.endswith("{") or stripped.endswith("}"):
                continue
            if not stripped.endswith(";"):
                result.errors.append(f"line {line_no}: possible missing semicolon")
            call = re.match(r"(?:if\s*\([^)]*\)\s*)?([A-Za-z_][A-Za-z0-9_]*)\s*\(", stripped)
            if call:
                name = call.group(1)
                if name not in SAFE_FUNCTIONS and name not in result.risky_functions:
                    result.risky_functions.append(name)

        for obj in re.findall(r'rmAddObjectDefItem\([^,]+,\s*"([^"]+)"', text):
            if obj not in SAFE_OBJECTS and obj not in result.risky_objects:
                result.risky_objects.append(obj)
        for terrain in re.findall(r'rmTerrainInitialize\("([^"]+)"', text):
            if terrain not in SAFE_TERRAINS and terrain not in result.risky_terrains:
                result.risky_terrains.append(terrain)
        for terrain in re.findall(r'rmSetAreaWaterType\([^,]+,\s*"([^"]+)"', text):
            if terrain not in SAFE_TERRAINS and terrain not in result.risky_terrains:
                result.risky_terrains.append(terrain)
        for terrain in re.findall(r'rmSetAreaTerrainType\([^,]+,\s*"([^"]+)"', text):
            if terrain not in SAFE_TERRAINS and terrain not in result.risky_terrains:
                result.risky_terrains.append(terrain)
        if result.risky_functions:
            result.warnings.append("risky functions found")
        if result.risky_objects:
            result.warnings.append("risky objects found")
        if result.risky_terrains:
            result.warnings.append("risky terrains found")
        return result
