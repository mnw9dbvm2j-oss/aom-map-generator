from __future__ import annotations

import re

from map_schema import MapData


class XSValidator:
    ALLOWED_PREFIXES = {
        "if",
        "for",
        "int",
        "void",
        "rmSetStatusText",
        "rmGetNumberPlayers",
        "rmSetMapSize",
        "rmTerrainInitialize",
        "rmSetLightingSet",
        "rmSetPlayerLocation",
        "rmPlacePlayersCircular",
        "rmPlacePlayersSquare",
        "rmCreateArea",
        "rmSetAreaLocation",
        "rmSetAreaSize",
        "rmSetAreaTerrainType",
        "rmSetAreaForestType",
        "rmSetAreaBaseHeight",
        "rmSetAreaWaterType",
        "rmSetAreaCoherence",
        "rmBuildAllAreas",
        "rmCreateObjectDef",
        "rmAddObjectDefItem",
        "rmSetObjectDefMinDistance",
        "rmSetObjectDefMaxDistance",
        "rmPlaceObjectDefPerPlayer",
        "rmPlaceObjectDefAtLoc",
        "rmGetPlayerLocationX",
        "rmGetPlayerLocationZ",
    }

    def validate(self, xs_code: str, data: MapData) -> dict[str, list[str]]:
        errors: list[str] = []
        warnings: list[str] = []

        if xs_code.count("{") != xs_code.count("}"):
            errors.append("중괄호 개수가 맞지 않습니다.")
        if "void main(void)" not in xs_code:
            errors.append("void main(void) 블록이 없습니다.")
        if "rmBuildAllAreas();" not in xs_code:
            errors.append("rmBuildAllAreas(); 호출이 없습니다.")

        if "rmPlacePlayersCircular" not in xs_code and "rmPlacePlayersSquare" not in xs_code:
            for start in data.player_starts:
                token = f"rmSetPlayerLocation({start.player},"
                if token not in xs_code:
                    errors.append(f"플레이어 {start.player} 시작 위치 호출이 누락되었습니다.")

        variable_names = re.findall(r"\bint\s+([A-Za-z_][A-Za-z0-9_]*)\s*=", xs_code)
        duplicates = sorted({name for name in variable_names if variable_names.count(name) > 1})
        for name in duplicates:
            errors.append(f"중복 변수명이 있습니다: {name}")

        for line_no, line in enumerate(xs_code.splitlines(), start=1):
            stripped = line.strip()
            if not stripped or stripped.startswith("//") or stripped in {"{", "}"} or stripped.startswith("void "):
                continue
            if stripped.endswith("{") or stripped.endswith("}"):
                continue
            if not stripped.endswith(";"):
                errors.append(f"{line_no}행: 세미콜론이 누락되었을 수 있습니다.")
            match = re.match(r"(?:if\s*\([^)]*\)\s*)?([A-Za-z_][A-Za-z0-9_]*)", stripped)
            if match and match.group(1) not in self.ALLOWED_PREFIXES:
                warnings.append(f"{line_no}행: 검증 목록에 없는 함수 또는 구문입니다: {match.group(1)}")

        return {"errors": errors, "warnings": warnings}
