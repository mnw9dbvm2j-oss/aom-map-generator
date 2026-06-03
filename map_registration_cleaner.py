from __future__ import annotations

import json
import re
import shutil
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from map_registry import (
    FINAL_MAPS,
    FINAL_MOD_FOLDER,
    GENERATED_MAP,
    LEGACY_MOD_FOLDERS,
    TEST_MAPS,
    TEST_MOD_FOLDER,
    randommaps_set,
)


@dataclass
class CleanupResult:
    game_root: Path
    mods_root: Path
    active_map_count_before: int = 0
    active_map_count_after: int = 0
    final_randommaps: Path | None = None
    test_randommaps: Path | None = None
    rewritten_files: list[Path] = field(default_factory=list)
    quarantined_paths: list[Path] = field(default_factory=list)
    duplicate_map_files: list[Path] = field(default_factory=list)
    duplicate_xml_files: list[Path] = field(default_factory=list)
    command_path: Path | None = None
    backup_root: Path | None = None
    direct_cleanup: bool = False
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, object]:
        return {
            "game_root": str(self.game_root),
            "mods_root": str(self.mods_root),
            "active_map_count_before": self.active_map_count_before,
            "active_map_count_after": self.active_map_count_after,
            "final_randommaps": str(self.final_randommaps) if self.final_randommaps else "",
            "test_randommaps": str(self.test_randommaps) if self.test_randommaps else "",
            "rewritten_files": [str(path) for path in self.rewritten_files],
            "quarantined_paths": [str(path) for path in self.quarantined_paths],
            "duplicate_map_files": [str(path) for path in self.duplicate_map_files],
            "duplicate_xml_files": [str(path) for path in self.duplicate_xml_files],
            "command_path": str(self.command_path) if self.command_path else "",
            "backup_root": str(self.backup_root) if self.backup_root else "",
            "direct_cleanup": self.direct_cleanup,
            "warnings": self.warnings,
            "errors": self.errors,
        }

    def to_text(self) -> str:
        lines = [
            f"게임 경로: {self.game_root}",
            f"mods 경로: {self.mods_root}",
            f"정리 전 활성 맵 등록 수: {self.active_map_count_before}",
            f"정리 후 활성 맵 등록 수: {self.active_map_count_after}",
            f"직접 정리 실행: {'YES' if self.direct_cleanup else 'NO'}",
            f"정리 명령어: {self.command_path or '없음'}",
            f"백업 폴더: {self.backup_root or '없음'}",
        ]
        for title, values in [
            ("수정한 randommaps.set", self.rewritten_files),
            ("격리 대상", self.quarantined_paths),
            ("중복 generated_map.xs", self.duplicate_map_files),
            ("중복 generated_map.xml", self.duplicate_xml_files),
            ("경고", self.warnings),
            ("오류", self.errors),
        ]:
            lines.append(title + ":")
            lines.extend(f"- {value}" for value in values) if values else lines.append("- 없음")
        return "\n".join(lines)


class MapRegistrationCleaner:
    def __init__(self, output_dir: Path) -> None:
        self.output_dir = output_dir

    def cleanup(self, game_root: Path, developer_mode: bool = False) -> CleanupResult:
        game_root = game_root.resolve()
        mods_root = self._mods_root(game_root)
        result = CleanupResult(game_root=game_root, mods_root=mods_root)
        result.active_map_count_before = self.count_active_maps(mods_root)
        result.duplicate_map_files = self._duplicate_files(mods_root, "generated_map.xs")
        result.duplicate_xml_files = self._duplicate_files(mods_root, "generated_map.xml")
        result.backup_root = self.output_dir.resolve() / "backups" / f"{datetime.now():%Y%m%d_%H%M%S}_registry_cleanup"
        result.command_path = self.create_cleanup_commands(game_root, developer_mode, result.backup_root)

        if not self._can_write(mods_root):
            result.warnings.append("게임 mods 폴더에 직접 쓸 수 없어 정리 명령어 파일만 생성했습니다.")
            result.active_map_count_after = result.active_map_count_before
            self._write_result(result)
            return result

        try:
            result.backup_root.mkdir(parents=True, exist_ok=True)
            final_set = self._rewrite_final(mods_root, result.backup_root)
            result.final_randommaps = final_set
            result.rewritten_files.append(final_set)
            if developer_mode:
                test_set = self._rewrite_test(mods_root, result.backup_root)
                result.test_randommaps = test_set
                result.rewritten_files.append(test_set)
            result.quarantined_paths.extend(self._quarantine_legacy(mods_root, result.backup_root))
            result.direct_cleanup = True
            result.active_map_count_after = self.count_active_maps(mods_root)
        except Exception as exc:
            result.errors.append(str(exc))
            result.active_map_count_after = self.count_active_maps(mods_root)

        self._write_result(result)
        return result

    def count_active_maps(self, mods_root: Path) -> int:
        if not mods_root.exists():
            return 0
        total = 0
        for set_file in mods_root.rglob("randommaps.set"):
            try:
                text = set_file.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                continue
            if "AoMMF" in text or "AoM MapForge" in text or "generated_map" in text or "TEST_" in text:
                total += len(set(re.findall(r"<map>\s*([^<]+?)\s*</map>", text)))
        return total

    def create_cleanup_commands(self, game_root: Path, developer_mode: bool, backup_root: Path | None = None) -> Path:
        mods_root = self._mods_root(game_root)
        backup = backup_root or self.output_dir.resolve() / "backups" / f"{datetime.now():%Y%m%d_%H%M%S}_registry_cleanup"
        final_set_text = randommaps_set(FINAL_MAPS, "AoMMF Generated", "AoM MapForge final generated map")
        test_set_text = randommaps_set(TEST_MAPS, "AoMMF Developer Test Maps", "AoM MapForge developer test maps")
        command_path = self.output_dir / "registry_cleanup_commands.txt"
        command_path.write_text(
            self._powershell_cleanup(mods_root, backup, final_set_text, test_set_text, developer_mode),
            encoding="utf-8",
        )
        return command_path

    def _rewrite_final(self, mods_root: Path, backup_root: Path) -> Path:
        path = mods_root / FINAL_MOD_FOLDER / "rm2" / "version2.8" / "randommaps.set"
        self._backup(path, mods_root, backup_root)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(randommaps_set(FINAL_MAPS, "AoMMF Generated", "AoM MapForge final generated map"), encoding="utf-8")
        return path

    def _rewrite_test(self, mods_root: Path, backup_root: Path) -> Path:
        path = mods_root / TEST_MOD_FOLDER / "rm2" / "version2.8" / "randommaps.set"
        self._backup(path, mods_root, backup_root)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(randommaps_set(TEST_MAPS, "AoMMF Developer Test Maps", "AoM MapForge developer test maps"), encoding="utf-8")
        return path

    def _quarantine_legacy(self, mods_root: Path, backup_root: Path) -> list[Path]:
        moved: list[Path] = []
        targets: list[Path] = []
        for folder in LEGACY_MOD_FOLDERS:
            targets.extend(path for path in mods_root.rglob(folder) if path.is_dir())
        targets.extend(path for path in mods_root.rglob("mods") if path.resolve() != mods_root.resolve())
        for target in sorted(set(targets), key=lambda p: len(p.parts), reverse=True):
            if not target.exists():
                continue
            dest = backup_root / "quarantined" / target.relative_to(mods_root)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(target), str(dest))
            moved.append(target)
        return moved

    def _duplicate_files(self, mods_root: Path, filename: str) -> list[Path]:
        if not mods_root.exists():
            return []
        files = sorted(mods_root.rglob(filename))
        keep_roots = {
            (mods_root / FINAL_MOD_FOLDER).resolve(),
            (mods_root / TEST_MOD_FOLDER).resolve(),
        }
        return [path for path in files if not any(root in path.resolve().parents for root in keep_roots)]

    def _backup(self, path: Path, mods_root: Path, backup_root: Path) -> None:
        if path.exists():
            dest = backup_root / path.relative_to(mods_root)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, dest)

    def _mods_root(self, selected: Path) -> Path:
        selected = selected.resolve()
        if selected.name.lower() == "mods":
            return selected
        if (selected / "mods").exists() or (selected / "AoMX.exe").exists():
            return selected / "mods"
        return selected

    def _can_write(self, folder: Path) -> bool:
        try:
            folder.mkdir(parents=True, exist_ok=True)
            probe = folder / ".aom_mapforge_cleanup_probe.tmp"
            probe.write_text("ok", encoding="utf-8")
            probe.unlink(missing_ok=True)
            return True
        except Exception:
            return False

    def _write_result(self, result: CleanupResult) -> None:
        path = self.output_dir / "registry_cleanup_result.json"
        path.write_text(json.dumps(result.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
        (self.output_dir / "registry_cleanup_report.txt").write_text(result.to_text(), encoding="utf-8")

    def _powershell_cleanup(self, mods_root: Path, backup: Path, final_set: str, test_set: str, developer_mode: bool) -> str:
        final_set_literal = final_set.replace("'", "''")
        test_set_literal = test_set.replace("'", "''")
        test_block = ""
        if developer_mode:
            test_block = f"""
$TestSetPath = Join-Path $ModsRoot '{TEST_MOD_FOLDER}\\rm2\\version2.8\\randommaps.set'
New-Item -ItemType Directory -Force -Path (Split-Path $TestSetPath) | Out-Null
if (Test-Path -LiteralPath $TestSetPath) {{
  $Rel = $TestSetPath.Substring($ModsRoot.Length).TrimStart('\\')
  $Dest = Join-Path $Backup $Rel
  New-Item -ItemType Directory -Force -Path (Split-Path $Dest) | Out-Null
  Copy-Item -LiteralPath $TestSetPath -Destination $Dest -Force
}}
@'
{test_set_literal}
'@ | Set-Content -LiteralPath $TestSetPath -Encoding UTF8
"""
        return f"""# AoM MapForge duplicate map cleanup commands
# Run this in an Administrator PowerShell window.
$ModsRoot = '{mods_root}'
$Backup = '{backup}'
New-Item -ItemType Directory -Force -Path $Backup | Out-Null

$LegacyTargets = @(
  Join-Path $ModsRoot 'AoM_MapForge'
)
$NestedMods = Get-ChildItem -LiteralPath $ModsRoot -Directory -Recurse -Filter 'mods' -ErrorAction SilentlyContinue | Where-Object {{ $_.FullName -ne $ModsRoot }}
foreach ($Nested in $NestedMods) {{
  $LegacyTargets += $Nested.FullName
}}
foreach ($Target in $LegacyTargets | Select-Object -Unique) {{
  if (Test-Path -LiteralPath $Target) {{
    $Rel = $Target.Substring($ModsRoot.Length).TrimStart('\\')
    $Dest = Join-Path (Join-Path $Backup 'quarantined') $Rel
    New-Item -ItemType Directory -Force -Path (Split-Path $Dest) | Out-Null
    Move-Item -LiteralPath $Target -Destination $Dest -Force
    Write-Host "Quarantined duplicate MapForge path: $Target"
  }}
}}

$FinalSetPath = Join-Path $ModsRoot '{FINAL_MOD_FOLDER}\\rm2\\version2.8\\randommaps.set'
New-Item -ItemType Directory -Force -Path (Split-Path $FinalSetPath) | Out-Null
if (Test-Path -LiteralPath $FinalSetPath) {{
  $Rel = $FinalSetPath.Substring($ModsRoot.Length).TrimStart('\\')
  $Dest = Join-Path $Backup $Rel
  New-Item -ItemType Directory -Force -Path (Split-Path $Dest) | Out-Null
  Copy-Item -LiteralPath $FinalSetPath -Destination $Dest -Force
}}
@'
{final_set_literal}
'@ | Set-Content -LiteralPath $FinalSetPath -Encoding UTF8
{test_block}
$Count = 0
Get-ChildItem -LiteralPath $ModsRoot -Recurse -Filter 'randommaps.set' -ErrorAction SilentlyContinue | ForEach-Object {{
  $Text = Get-Content -LiteralPath $_.FullName -Raw -ErrorAction SilentlyContinue
  if ($Text -match 'AoMMF|AoM MapForge|generated_map|TEST_') {{
    $Count += ([regex]::Matches($Text, '<map>')).Count
  }}
}}
Write-Host "AoM MapForge active map registrations after cleanup: $Count"
Write-Host "Backup folder: $Backup"
"""
