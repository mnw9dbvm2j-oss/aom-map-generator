from __future__ import annotations

from pathlib import Path

from map_registration_validator import MapRegistrationValidator
from mod_builder import ModBuilder


class Installer:
    def __init__(self) -> None:
        self.builder = ModBuilder()
        self.registration_validator = MapRegistrationValidator()

    def install_xs(self, xs_code: str, map_name: str, mods_root: Path) -> Path:
        built = self.builder.build(mods_root, xs_code, f"Generated map: {map_name}")
        return built.mod_root / "rm2" / "generated_map.xs"

    def install_file(self, xs_path: Path, mods_root: Path) -> Path:
        if not xs_path.exists():
            raise FileNotFoundError(f"XS 파일을 찾을 수 없습니다: {xs_path}")
        built = self.builder.build(mods_root, xs_path.read_text(encoding="utf-8"), "Generated map installed from XS file.")
        return built.mod_root / "rm2" / "generated_map.xs"

    def validate_registration(self, selected_root: Path) -> dict[str, object]:
        mods_root = self.builder.normalize_mods_root(selected_root)
        return self.registration_validator.validate(mods_root / self.builder.MOD_FOLDER)

    def _normalize_mods_root(self, selected: Path) -> Path:
        return self.builder.normalize_mods_root(selected)

    def _safe_name(self, map_name: str) -> str:
        cleaned = "".join(ch if ch.isalnum() or ch in "_-" else "_" for ch in map_name) or "generated_map"
        return cleaned
