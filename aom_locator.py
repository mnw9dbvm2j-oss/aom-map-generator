from __future__ import annotations

import json
import re
from pathlib import Path


class AoMLocator:
    DEFAULTS = [
        Path(r"C:\Program Files (x86)\Steam\steamapps\common\Age of Mythology"),
        Path(r"C:\Program Files\Steam\steamapps\common\Age of Mythology"),
    ]

    def __init__(self, config_path: Path) -> None:
        self.config_path = config_path

    def locate(self, user_path: Path | None = None) -> tuple[Path | None, list[str]]:
        notes: list[str] = []
        candidates: list[Path] = []
        if user_path:
            candidates.append(user_path)
        saved = self._load_saved()
        if saved:
            candidates.append(saved)
        candidates.extend(self.DEFAULTS)
        candidates.extend(self._steam_libraries(notes))

        for candidate in candidates:
            if self._is_aom_root(candidate):
                self.save(candidate)
                notes.append(f"AoM:EE 설치 경로를 찾았습니다: {candidate}")
                return candidate, notes
        notes.append("AoM:EE 설치 경로를 자동으로 찾지 못했습니다. 사용자가 직접 mods 폴더 또는 게임 폴더를 선택해야 합니다.")
        return None, notes

    def mods_root_from_game_root(self, game_root: Path) -> Path:
        return game_root / "mods"

    def save(self, path: Path) -> None:
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        self.config_path.write_text(json.dumps({"aom_path": str(path)}, ensure_ascii=False, indent=2), encoding="utf-8")

    def _load_saved(self) -> Path | None:
        try:
            data = json.loads(self.config_path.read_text(encoding="utf-8"))
            value = data.get("aom_path")
            return Path(value) if value else None
        except Exception:
            return None

    def _steam_libraries(self, notes: list[str]) -> list[Path]:
        steam_roots = [Path(r"C:\Program Files (x86)\Steam"), Path(r"C:\Program Files\Steam")]
        candidates: list[Path] = []
        for steam in steam_roots:
            vdf = steam / "steamapps" / "libraryfolders.vdf"
            if not vdf.exists():
                continue
            try:
                text = vdf.read_text(encoding="utf-8", errors="ignore")
                for match in re.finditer(r'"path"\s+"([^"]+)"', text):
                    library = Path(match.group(1).replace("\\\\", "\\"))
                    candidates.append(library / "steamapps" / "common" / "Age of Mythology")
            except Exception as exc:
                notes.append(f"Steam 라이브러리 목록을 읽지 못했습니다: {exc}")
        return candidates

    def _is_aom_root(self, path: Path) -> bool:
        return path.exists() and ((path / "aomx.exe").exists() or (path / "AoMEE.exe").exists() or (path / "rm2").exists())
