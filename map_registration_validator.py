from __future__ import annotations

import re
from pathlib import Path
from xml.etree import ElementTree


class MapRegistrationValidator:
    VALID_FILE = re.compile(r"^[A-Za-z0-9_ -]+\.xs$")

    def validate(self, mod_root: Path) -> dict[str, object]:
        errors: list[str] = []
        warnings: list[str] = []
        fixes: list[str] = []
        mod_root = mod_root.resolve()
        rm2 = mod_root / "rm2"
        xs_candidates = [
            rm2 / "generated_map.xs",
            rm2 / "version1.0" / "generated_map.xs",
            rm2 / "version2.8" / "generated_map.xs",
        ]
        xml_candidates = [
            rm2 / "generated_map.xml",
            rm2 / "version1.0" / "generated_map.xml",
            rm2 / "version2.8" / "generated_map.xml",
        ]

        self._require(mod_root.exists(), "모드 폴더 없음", errors)
        self._require((mod_root / "mod.xml").exists(), "mod.xml 없음", errors)
        self._require(rm2.exists(), "rm2 폴더 없음", errors)
        self._require(any(path.exists() for path in xs_candidates), "generated_map.xs 없음", errors)
        self._require(any(path.exists() for path in xml_candidates), "generated_map.xml 없음", warnings)

        if (mod_root / "mod.xml").exists():
            self._check_xml(mod_root / "mod.xml", "mod.xml", errors)
        for xml in xml_candidates:
            if xml.exists():
                self._check_xml(xml, xml.name, errors)

        for xs in xs_candidates:
            if xs.exists():
                if not self.VALID_FILE.match(xs.name):
                    errors.append(f"파일명 유효성 실패: {xs.name}")
                self._check_utf8(xs, errors)
                if xs.stat().st_size == 0:
                    errors.append(f"빈 XS 파일: {xs}")
                text = xs.read_text(encoding="utf-8", errors="ignore")
                if "void main(void)" not in text:
                    errors.append(f"필수 main 함수 없음: {xs}")
                has_player_placement = any(
                    marker in text
                    for marker in (
                        "rmSetPlayerLocation",
                        "rmPlacePlayersCircular",
                        "rmPlacePlayersSquare",
                    )
                )
                if not has_player_placement:
                    warnings.append(f"플레이어 배치 코드가 보이지 않음: {xs}")
                if not text.lstrip().startswith("//") and "void main(void)" not in text[:200]:
                    warnings.append(f"XS 헤더가 불명확합니다: {xs}")

        set_file = rm2 / "version2.8" / "randommaps.set"
        if not set_file.exists():
            warnings.append("version2.8/randommaps.set 없음")
        elif "generated_map" not in set_file.read_text(encoding="utf-8", errors="ignore"):
            errors.append("randommaps.set에 generated_map 등록이 없습니다.")
        status_file = mod_root.parent / "mod-status.txt"
        if not status_file.exists():
            warnings.append("mod-status.txt 없음: 게임 안에서 모드를 직접 활성화해야 할 수 있습니다.")
        else:
            try:
                status_text = status_file.read_text(encoding="utf-16-le")
                if '"AoM_MapForge_Final"' not in status_text or "Yes" not in status_text:
                    warnings.append("mod-status.txt에 AoM_MapForge_Final 활성화 행이 없습니다.")
            except Exception as exc:
                warnings.append(f"mod-status.txt 읽기 실패: {exc}")

        likely_visible = not errors and rm2.exists() and any(path.exists() for path in xs_candidates) and (mod_root / "mod.xml").exists()
        return {
            "mod_root": str(mod_root),
            "passed": not errors,
            "likely_visible": likely_visible,
            "errors": errors,
            "warnings": warnings,
            "fixes": fixes,
        }

    def _require(self, condition: bool, message: str, errors: list[str]) -> None:
        if not condition:
            errors.append(message)

    def _check_utf8(self, path: Path, errors: list[str]) -> None:
        try:
            path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            errors.append(f"UTF-8 인코딩 오류: {path}")

    def _check_xml(self, path: Path, label: str, errors: list[str]) -> None:
        try:
            ElementTree.fromstring(path.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"{label} XML 파싱 실패: {exc}")
