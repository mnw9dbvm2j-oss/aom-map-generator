from __future__ import annotations

from dataclasses import dataclass
from xml.sax.saxutils import escape


FINAL_MOD_FOLDER = "AoM_MapForge_Final"
TEST_MOD_FOLDER = "AoM_MapForge_Test"
LEGACY_MOD_FOLDERS = ["AoM_MapForge"]

GENERATED_MAP = "generated_map"
GENERATED_DISPLAY = "AoMMF Generated"


@dataclass(frozen=True)
class MapEntry:
    file_name: str
    display_name: str


FINAL_MAPS = [MapEntry(GENERATED_MAP, GENERATED_DISPLAY)]

TEST_MAPS = [
    MapEntry("TEST_MINIMAL", "AoMMF - TEST_MINIMAL"),
    MapEntry("TEST_GOLD", "AoMMF - TEST_GOLD"),
    MapEntry("TEST_FOREST", "AoMMF - TEST_FOREST"),
    MapEntry("TEST_FOOD", "AoMMF - TEST_FOOD"),
    MapEntry("TEST_SETTLEMENT", "AoMMF - TEST_SETTLEMENT"),
    MapEntry("TEST_IMAGE_PLAYERS", "AoMMF - TEST_IMAGE_PLAYERS"),
    MapEntry("TEST_IMAGE_WATER", "AoMMF - TEST_IMAGE_WATER"),
    MapEntry("TEST_IMAGE_FOREST", "AoMMF - TEST_IMAGE_FOREST"),
    MapEntry("TEST_IMAGE_GOLD", "AoMMF - TEST_IMAGE_GOLD"),
    MapEntry("TEST_IMAGE_FOOD", "AoMMF - TEST_IMAGE_FOOD"),
    MapEntry("TEST_IMAGE_SETTLEMENT", "AoMMF - TEST_IMAGE_SETTLEMENT"),
]


def variant_display_name(variant_folder_name: str) -> str:
    suffix = variant_folder_name.replace("Variant_", "").replace("_", " ").strip()
    if len(suffix) == 1:
        return f"AoMMF Variant {suffix}"
    return f"AoMMF {variant_folder_name.replace('_', ' ')}"


def map_xml(display_name: str, details: str | None = None) -> str:
    safe_display = escape(display_name)
    safe_details = escape(details or display_name)
    return f"""<?xml version = "1.0" encoding = "UTF-8"?>
<mapinfo details="{safe_details}" imagepath="ui\\ui map random 256x256" displayName="{safe_display}" cannotReplace=""/>
"""


def randommaps_set(entries: list[MapEntry], display_name: str, help_text: str) -> str:
    seen: set[str] = set()
    lines: list[str] = []
    for entry in entries:
        if entry.file_name in seen:
            continue
        seen.add(entry.file_name)
        lines.append(f"  <map>{escape(entry.file_name)}</map>")
    maps = "\n".join(lines)
    return f"""<?xml version = "1.0" encoding = "UTF-8"?>
<randomMaps displayName="{escape(display_name)}" imagepath="ui\\ui map random 256x256" helpText="{escape(help_text)}" cannotReplace="">
{maps}
</randomMaps>
"""


def mod_xml(folder_name: str, display_name: str, description: str) -> str:
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<mod>
  <name>{escape(folder_name)}</name>
  <displayName>{escape(display_name)}</displayName>
  <version>1.0.0</version>
  <author>AoM MapForge</author>
  <description>{escape(description)}</description>
  <type>Random Map</type>
</mod>
"""
