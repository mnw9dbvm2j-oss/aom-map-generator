from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from xml.sax.saxutils import escape

from map_registry import FINAL_MOD_FOLDER, GENERATED_DISPLAY


@dataclass
class BuiltMod:
    mod_root: Path
    xs_files: list[Path]
    xml_files: list[Path]
    set_files: list[Path]
    mod_xml: Path
    readme: Path
    status_file: Path | None


class ModBuilder:
    MOD_FOLDER = FINAL_MOD_FOLDER
    MAP_FILE = "generated_map"
    MAP_DISPLAY = GENERATED_DISPLAY

    def build(self, install_root: Path, xs_code: str, description: str = "") -> BuiltMod:
        mods_root = self.normalize_mods_root(install_root)
        mod_root = mods_root / self.MOD_FOLDER
        rm2_root = mod_root / "rm2"
        version10 = rm2_root / "version1.0"
        version28 = rm2_root / "version2.8"

        for folder in [rm2_root, version10, version28]:
            folder.mkdir(parents=True, exist_ok=True)

        xs_files = [
            rm2_root / f"{self.MAP_FILE}.xs",
            version10 / f"{self.MAP_FILE}.xs",
            version28 / f"{self.MAP_FILE}.xs",
        ]
        xml_files = [
            rm2_root / f"{self.MAP_FILE}.xml",
            version10 / f"{self.MAP_FILE}.xml",
            version28 / f"{self.MAP_FILE}.xml",
        ]
        set_files = [
            version28 / "randommaps.set",
            version28 / "randomland.set",
        ]
        for path in xs_files:
            path.write_text(xs_code, encoding="utf-8")
        for path in xml_files:
            path.write_text(self.map_xml(), encoding="utf-8")
        for path in set_files:
            path.write_text(self.randommaps_set(), encoding="utf-8")

        mod_xml = mod_root / "mod.xml"
        mod_xml.write_text(self.mod_xml(description), encoding="utf-8")
        readme = mod_root / "README.txt"
        readme.write_text(self.readme_text(), encoding="utf-8")
        status_file = self.ensure_enabled(mods_root)
        return BuiltMod(mod_root, xs_files, xml_files, set_files, mod_xml, readme, status_file)

    def normalize_mods_root(self, selected: Path) -> Path:
        selected = selected.resolve()
        if selected.name.lower() == "mods":
            return selected
        if selected.name == self.MOD_FOLDER:
            return selected.parent
        if (selected / "mods").exists() or (selected / "AoMX.exe").exists() or (selected / "rm2").exists():
            return selected / "mods"
        return selected

    def mod_xml(self, description: str = "") -> str:
        desc = description or "Generated random map for Age of Mythology: Extended Edition."
        return f"""<?xml version="1.0" encoding="UTF-8"?>
<mod>
  <name>{escape(self.MOD_FOLDER)}</name>
  <displayName>{escape(self.MAP_DISPLAY)}</displayName>
  <version>1.0.0</version>
  <author>AoM MapForge</author>
  <description>{escape(desc)}</description>
  <type>Random Map</type>
</mod>
"""

    def map_xml(self) -> str:
        return f"""<?xml version = "1.0" encoding = "UTF-8"?>
<mapinfo details="AoM MapForge generated fixed random map" imagepath="ui\\ui map random 256x256" displayName="{escape(self.MAP_DISPLAY)}" cannotReplace=""/>
"""

    def randommaps_set(self) -> str:
        return f"""<?xml version = "1.0" encoding = "UTF-8"?>
<randomMaps displayName="{escape(self.MAP_DISPLAY)}" imagepath="ui\\ui map random 256x256" helpText="AoM MapForge generated maps" cannotReplace="">
  <map>{self.MAP_FILE}</map>
</randomMaps>
"""

    def readme_text(self) -> str:
        return (
            "AoM MapForge Generated Map\n"
            "\n"
            "이 모드는 AoM:EE 랜덤맵 목록 표시 가능성을 높이기 위해 다음 파일을 포함합니다.\n"
            "- mod.xml\n"
            "- rm2/generated_map.xs + generated_map.xml\n"
            "- rm2/version1.0/generated_map.xs + generated_map.xml\n"
            "- rm2/version2.8/generated_map.xs + generated_map.xml + randommaps.set\n"
            "\n"
            "게임에서 모드를 활성화한 뒤 랜덤맵 목록에서 'AoMMF Generated'를 확인하세요.\n"
        )

    def ensure_enabled(self, mods_root: Path) -> Path:
        status = mods_root / "mod-status.txt"
        header = "ID        MOD NAME                                                                   PRIORITY  ENABLED   AUTHOR                  WORKSHOPID              TIMESTAMP   TIMESTAMP2  \r\n"
        if status.exists():
            try:
                text = status.read_text(encoding="utf-16-le")
            except Exception:
                text = header
        else:
            text = header
        if f'"{self.MOD_FOLDER}"' not in text:
            existing_ids = []
            for line in text.splitlines():
                parts = line.split()
                if parts and parts[0].isdigit():
                    existing_ids.append(int(parts[0]))
            next_id = max(existing_ids, default=-1) + 1
            line = f'{next_id:<10}"{self.MOD_FOLDER}"'.ljust(76) + "1         Yes       AoM_MapForge            0                       0           0           "
            text = text.rstrip() + "\r\n" + line + "\r\n"
        status.write_text(text, encoding="utf-16-le")
        return status
