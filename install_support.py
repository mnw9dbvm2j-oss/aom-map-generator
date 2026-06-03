from __future__ import annotations

import ctypes
import hashlib
import shutil
import sys
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from xml.sax.saxutils import escape

from map_registry import (
    FINAL_MAPS,
    FINAL_MOD_FOLDER,
    GENERATED_DISPLAY,
    GENERATED_MAP,
    TEST_MAPS,
    TEST_MOD_FOLDER,
    map_xml,
    mod_xml,
    randommaps_set,
)


@dataclass
class InstallVerification:
    output_xs: Path
    installed_xs: Path
    output_sha256: str
    installed_sha256: str
    same: bool
    test_minimal_exists: bool
    randommaps_has_generated: bool
    randommaps_has_test_minimal: bool
    mod_xml_exists: bool
    version28_exists: bool
    writeable: bool
    errors: list[str] = field(default_factory=list)
    recommendations: list[str] = field(default_factory=list)


class InstallSupport:
    MOD_FOLDER = FINAL_MOD_FOLDER
    TEST_MOD_FOLDER = TEST_MOD_FOLDER
    GENERATED = GENERATED_MAP
    TEST_MINIMAL = "TEST_MINIMAL"

    def __init__(self, output_dir: Path) -> None:
        self.output_dir = output_dir

    def is_admin(self) -> bool:
        try:
            return bool(ctypes.windll.shell32.IsUserAnAdmin())
        except Exception:
            return False

    def relaunch_as_admin(self) -> bool:
        try:
            params = " ".join(f'"{arg}"' for arg in sys.argv)
            result = ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, params, None, 1)
            return int(result) > 32
        except Exception:
            return False

    def can_write(self, folder: Path) -> bool:
        try:
            folder.mkdir(parents=True, exist_ok=True)
            probe = folder / ".aom_mapforge_write_test.tmp"
            probe.write_text("ok", encoding="utf-8")
            probe.unlink(missing_ok=True)
            return True
        except Exception:
            return False

    def create_manual_install_package(self, generated_xs: Path, minimal_xs: Path, developer_mode: bool = False) -> Path:
        manual_base = self.output_dir / "manual_install"
        manual_base.mkdir(parents=True, exist_ok=True)
        final_root = self._create_final_package(manual_base, generated_xs)
        if developer_mode:
            self._create_test_package(manual_base, minimal_xs)
        else:
            old_test_root = manual_base / self.TEST_MOD_FOLDER
            if old_test_root.exists():
                shutil.rmtree(old_test_root)
        return final_root

    def _create_final_package(self, manual_base: Path, generated_xs: Path) -> Path:
        final_root = manual_base / self.MOD_FOLDER
        if final_root.exists():
            shutil.rmtree(final_root)
        rm2 = final_root / "rm2"
        version28 = rm2 / "version2.8"
        for folder in [final_root, rm2, version28]:
            folder.mkdir(parents=True, exist_ok=True)
        for folder in [rm2, version28]:
            (folder / f"{self.GENERATED}.xs").write_text(generated_xs.read_text(encoding="utf-8"), encoding="utf-8")
            (folder / f"{self.GENERATED}.xml").write_text(map_xml(GENERATED_DISPLAY), encoding="utf-8")
        (version28 / "randommaps.set").write_text(
            randommaps_set(FINAL_MAPS, GENERATED_DISPLAY, "AoM MapForge final generated map"),
            encoding="utf-8",
        )
        (final_root / "mod.xml").write_text(
            mod_xml(self.MOD_FOLDER, GENERATED_DISPLAY, "Final AoM MapForge generated random map."),
            encoding="utf-8",
        )
        (final_root / "README.txt").write_text(self.readme(False), encoding="utf-8")
        return final_root

    def _create_test_package(self, manual_base: Path, minimal_xs: Path) -> Path:
        test_root = manual_base / self.TEST_MOD_FOLDER
        if test_root.exists():
            shutil.rmtree(test_root)
        rm2 = test_root / "rm2"
        version28 = rm2 / "version2.8"
        for folder in [test_root, rm2, version28]:
            folder.mkdir(parents=True, exist_ok=True)
        source_files = {
            self.TEST_MINIMAL: minimal_xs,
            "TEST_GOLD": self.output_dir / "TEST_GOLD.xs",
            "TEST_FOREST": self.output_dir / "TEST_FOREST.xs",
            "TEST_FOOD": self.output_dir / "TEST_FOOD.xs",
            "TEST_SETTLEMENT": self.output_dir / "TEST_SETTLEMENT.xs",
            "TEST_IMAGE_PLAYERS": self.output_dir / "TEST_IMAGE_PLAYERS.xs",
            "TEST_IMAGE_WATER": self.output_dir / "TEST_IMAGE_WATER.xs",
            "TEST_IMAGE_FOREST": self.output_dir / "TEST_IMAGE_FOREST.xs",
            "TEST_IMAGE_GOLD": self.output_dir / "TEST_IMAGE_GOLD.xs",
            "TEST_IMAGE_FOOD": self.output_dir / "TEST_IMAGE_FOOD.xs",
            "TEST_IMAGE_SETTLEMENT": self.output_dir / "TEST_IMAGE_SETTLEMENT.xs",
        }
        for folder in [rm2, version28]:
            for entry in TEST_MAPS:
                source = source_files[entry.file_name]
                if not source.exists():
                    continue
                (folder / f"{entry.file_name}.xs").write_text(source.read_text(encoding="utf-8"), encoding="utf-8")
                (folder / f"{entry.file_name}.xml").write_text(map_xml(entry.display_name), encoding="utf-8")
        (version28 / "randommaps.set").write_text(
            randommaps_set(TEST_MAPS, "AoMMF Developer Test Maps", "AoM MapForge developer test maps"),
            encoding="utf-8",
        )
        (test_root / "mod.xml").write_text(
            mod_xml(self.TEST_MOD_FOLDER, "AoMMF Developer Test Maps", "Developer-only AoM MapForge load test maps."),
            encoding="utf-8",
        )
        (test_root / "README.txt").write_text(self.readme(True), encoding="utf-8")
        return test_root

    def create_install_commands(self, game_root: Path, manual_root: Path, generated_xs: Path) -> Path:
        mods_root = game_root / "mods"
        target = mods_root / self.MOD_FOLDER
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup = self.output_dir / "backups" / timestamp
        expected_hash = self.sha256(generated_xs)
        command_path = self.output_dir / "install_commands.txt"
        command_path.write_text(
            self._powershell_commands(manual_root, target, backup, expected_hash),
            encoding="utf-8",
        )
        return command_path

    def backup_existing(self, target_mod_root: Path) -> Path:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_root = self.output_dir / "backups" / timestamp
        targets = [
            target_mod_root / "mod.xml",
            target_mod_root / "rm2" / f"{self.GENERATED}.xs",
            target_mod_root / "rm2" / f"{self.TEST_MINIMAL}.xs",
            target_mod_root / "rm2" / "TEST_GOLD.xs",
            target_mod_root / "rm2" / "TEST_FOREST.xs",
            target_mod_root / "rm2" / "TEST_FOOD.xs",
            target_mod_root / "rm2" / "TEST_SETTLEMENT.xs",
            target_mod_root / "rm2" / "TEST_IMAGE_PLAYERS.xs",
            target_mod_root / "rm2" / "TEST_IMAGE_WATER.xs",
            target_mod_root / "rm2" / "TEST_IMAGE_FOREST.xs",
            target_mod_root / "rm2" / "TEST_IMAGE_GOLD.xs",
            target_mod_root / "rm2" / "TEST_IMAGE_FOOD.xs",
            target_mod_root / "rm2" / "TEST_IMAGE_SETTLEMENT.xs",
            target_mod_root / "rm2" / "version2.8" / f"{self.GENERATED}.xs",
            target_mod_root / "rm2" / "version2.8" / f"{self.TEST_MINIMAL}.xs",
            target_mod_root / "rm2" / "version2.8" / "TEST_GOLD.xs",
            target_mod_root / "rm2" / "version2.8" / "TEST_FOREST.xs",
            target_mod_root / "rm2" / "version2.8" / "TEST_FOOD.xs",
            target_mod_root / "rm2" / "version2.8" / "TEST_SETTLEMENT.xs",
            target_mod_root / "rm2" / "version2.8" / "TEST_IMAGE_PLAYERS.xs",
            target_mod_root / "rm2" / "version2.8" / "TEST_IMAGE_WATER.xs",
            target_mod_root / "rm2" / "version2.8" / "TEST_IMAGE_FOREST.xs",
            target_mod_root / "rm2" / "version2.8" / "TEST_IMAGE_GOLD.xs",
            target_mod_root / "rm2" / "version2.8" / "TEST_IMAGE_FOOD.xs",
            target_mod_root / "rm2" / "version2.8" / "TEST_IMAGE_SETTLEMENT.xs",
            target_mod_root / "rm2" / "version2.8" / "randommaps.set",
        ]
        copied = False
        for src in targets:
            if src.exists():
                dest = backup_root / src.relative_to(target_mod_root)
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dest)
                copied = True
        if not copied:
            backup_root.mkdir(parents=True, exist_ok=True)
            (backup_root / "NO_EXISTING_FILES.txt").write_text("No existing AoM MapForge files were found.", encoding="utf-8")
        return backup_root

    def install_test_minimal(self, game_root: Path, manual_root: Path) -> InstallVerification:
        mods_root = game_root / "mods"
        test_manual_root = manual_root.parent / self.TEST_MOD_FOLDER
        if not test_manual_root.exists():
            raise FileNotFoundError("개발자 테스트맵 패키지가 없습니다. 개발자 모드를 켠 뒤 수동 설치 패키지를 다시 만드세요.")
        target = mods_root / self.TEST_MOD_FOLDER
        backup = self.backup_existing(target)
        if not backup.exists():
            raise RuntimeError("백업 생성 실패")
        for item in test_manual_root.rglob("*"):
            if item.is_file():
                dest = target / item.relative_to(test_manual_root)
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(item, dest)
        return self.verify_install(game_root, self.output_dir / "generated_map.xs")

    def verify_install(self, game_root: Path, output_xs: Path) -> InstallVerification:
        mod_root = game_root / "mods" / self.MOD_FOLDER
        installed = mod_root / "rm2" / "version2.8" / f"{self.GENERATED}.xs"
        randommaps = mod_root / "rm2" / "version2.8" / "randommaps.set"
        output_hash = self.sha256(output_xs) if output_xs.exists() else ""
        installed_hash = self.sha256(installed) if installed.exists() else ""
        text = randommaps.read_text(encoding="utf-8", errors="ignore") if randommaps.exists() else ""
        result = InstallVerification(
            output_xs=output_xs,
            installed_xs=installed,
            output_sha256=output_hash,
            installed_sha256=installed_hash,
            same=bool(output_hash and installed_hash and output_hash == installed_hash),
            test_minimal_exists=(game_root / "mods" / self.TEST_MOD_FOLDER / "rm2" / "version2.8" / f"{self.TEST_MINIMAL}.xs").exists(),
            randommaps_has_generated=f"<map>{self.GENERATED}</map>" in text,
            randommaps_has_test_minimal=self._test_randommaps_has(game_root, self.TEST_MINIMAL),
            mod_xml_exists=(mod_root / "mod.xml").exists(),
            version28_exists=(mod_root / "rm2" / "version2.8").exists(),
            writeable=self.can_write(game_root / "mods"),
        )
        self._fill_verification_messages(result)
        return result

    def append_validation_report(self, report_path: Path, verification: InstallVerification | None, cleanup: object | None, admin: bool, writeable: bool) -> None:
        rows = []
        if verification is not None:
            rows.extend([
                ("관리자 권한 여부", "YES" if admin else "NO"),
                ("실제 게임 mods 폴더 쓰기 가능 여부", "YES" if writeable else "NO"),
                ("실제 게임 XS 경로", str(verification.installed_xs)),
                ("설치된 generated_map.xs SHA256", verification.installed_sha256),
                ("output/generated_map.xs SHA256", verification.output_sha256),
                ("두 파일 동일 여부", "YES" if verification.same else "NO"),
                ("TEST_MINIMAL 설치 여부", "YES" if verification.test_minimal_exists else "NO"),
                ("generated_map randommaps.set 등록", "YES" if verification.randommaps_has_generated else "NO"),
                ("TEST_MINIMAL randommaps.set 등록", "YES" if verification.randommaps_has_test_minimal else "NO"),
                ("mod.xml 존재 여부", "YES" if verification.mod_xml_exists else "NO"),
                ("version2.8 폴더 존재 여부", "YES" if verification.version28_exists else "NO"),
            ])
        if cleanup is not None:
            rows.extend([
                ("중첩 모드 구조 발견 여부", "YES" if getattr(cleanup, "nested_mods", []) else "NO"),
                ("중복 generated_map.xs 발견 위치", "<br>".join(escape(str(p)) for p in getattr(cleanup, "generated_map_files", []))),
                ("추천 조치", "<br>".join(escape(str(x)) for x in getattr(cleanup, "recommendations", []))),
            ])
        table = "".join(f"<tr><th>{escape(k)}</th><td>{v}</td></tr>" for k, v in rows)
        section = f"<h2>설치 동기화 검증</h2><table>{table}</table>"
        if not report_path.exists():
            report_path.parent.mkdir(parents=True, exist_ok=True)
            report_path.write_text(f"<!doctype html><html lang=\"ko\"><body>{section}</body></html>", encoding="utf-8")
            return
        text = report_path.read_text(encoding="utf-8")
        if "</body>" in text:
            text = text.replace("</body>", section + "\n</body>")
        else:
            text += section
        report_path.write_text(text, encoding="utf-8")

    def sha256(self, path: Path) -> str:
        h = hashlib.sha256()
        with path.open("rb") as handle:
            for chunk in iter(lambda: handle.read(65536), b""):
                h.update(chunk)
        return h.hexdigest().upper()

    def readme(self, developer_mode: bool) -> str:
        if developer_mode:
            return (
                "AoM MapForge developer test package\n\n"
                "Copy AoM_MapForge_Test into Age of Mythology/mods only when developer mode testing is needed.\n"
                "Each test map has a unique AoMMF - TEST_* display name.\n"
            )
        return (
            "AoM MapForge final install package\n\n"
            "Copy AoM_MapForge_Final into Age of Mythology/mods.\n"
            "The game list should show only AoMMF Generated for this package.\n"
        )

    def _fill_verification_messages(self, result: InstallVerification) -> None:
        if not result.same:
            result.errors.append("실제 게임 폴더의 generated_map.xs가 output/generated_map.xs와 다릅니다.")
            result.recommendations.append("관리자 권한 PowerShell에서 output/install_commands.txt를 실행하세요.")
        if not result.randommaps_has_generated:
            result.errors.append("randommaps.set에 generated_map 등록이 없습니다.")
        if not result.writeable:
            result.recommendations.append("AoM:EE가 Program Files 또는 Steam 보호 경로에 있으면 관리자 권한이 필요할 수 있습니다.")

    def _powershell_commands(self, manual_root: Path, target: Path, backup: Path, expected_hash: str) -> str:
        return f"""# AoM MapForge final map install commands
# Run this in an Administrator PowerShell window.
$Manual = '{manual_root}'
$Target = '{target}'
$Backup = '{backup}'
$ExpectedGeneratedHash = '{expected_hash}'

Write-Host 'AoM MapForge final install starting...'
New-Item -ItemType Directory -Force -Path $Backup | Out-Null

$BackupTargets = @(
  Join-Path $Target 'mod.xml',
  Join-Path $Target 'rm2\\generated_map.xs',
  Join-Path $Target 'rm2\\version2.8\\generated_map.xs',
  Join-Path $Target 'rm2\\version2.8\\randommaps.set'
)

foreach ($Item in $BackupTargets) {{
  if (Test-Path -LiteralPath $Item) {{
    $Relative = $Item.Substring($Target.Length).TrimStart('\\')
    $Dest = Join-Path $Backup $Relative
    New-Item -ItemType Directory -Force -Path (Split-Path $Dest) | Out-Null
    Copy-Item -LiteralPath $Item -Destination $Dest -Force
  }}
}}

if (-not (Test-Path -LiteralPath $Manual)) {{
  throw \"Manual install package not found: $Manual\"
}}

New-Item -ItemType Directory -Force -Path $Target | Out-Null
Copy-Item -LiteralPath (Join-Path $Manual '*') -Destination $Target -Recurse -Force

$Installed = Join-Path $Target 'rm2\\version2.8\\generated_map.xs'
$RandomMaps = Join-Path $Target 'rm2\\version2.8\\randommaps.set'
$InstalledHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $Installed).Hash

Write-Host \"Backup folder: $Backup\"
Write-Host \"Installed generated_map.xs: $Installed\"
Write-Host \"Expected SHA256: $ExpectedGeneratedHash\"
Write-Host \"Installed SHA256: $InstalledHash\"
Write-Host \"generated_map SHA match: $($InstalledHash -eq $ExpectedGeneratedHash)\"
Write-Host \"randommaps.set has generated_map: $((Get-Content -LiteralPath $RandomMaps -Raw) -match '<map>generated_map</map>')\"
Write-Host \"Active map entries in final randommaps.set: $((Select-String -LiteralPath $RandomMaps -Pattern '<map>' -AllMatches).Matches.Count)\"
Write-Host 'AoM MapForge final install finished.'
"""

    def _test_randommaps_has(self, game_root: Path, map_name: str) -> bool:
        randommaps = game_root / "mods" / self.TEST_MOD_FOLDER / "rm2" / "version2.8" / "randommaps.set"
        if not randommaps.exists():
            return False
        return f"<map>{map_name}</map>" in randommaps.read_text(encoding="utf-8", errors="ignore")
