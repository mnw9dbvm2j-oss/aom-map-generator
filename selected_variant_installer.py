from __future__ import annotations

import hashlib
import json
import shutil
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from map_registry import FINAL_MOD_FOLDER, GENERATED_MAP, map_xml, mod_xml, randommaps_set, variant_display_name, MapEntry


@dataclass
class SelectedInstallResult:
    selected_variant: str
    package_root: Path
    command_path: Path
    installed_path: Path | None = None
    installed: bool = False
    direct_write_available: bool = False
    output_sha256: str = ""
    installed_sha256: str = ""
    same: bool = False
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, object]:
        return {
            "selected_variant": self.selected_variant,
            "package_root": str(self.package_root),
            "command_path": str(self.command_path),
            "installed_path": str(self.installed_path) if self.installed_path else "",
            "installed": self.installed,
            "direct_write_available": self.direct_write_available,
            "output_sha256": self.output_sha256,
            "installed_sha256": self.installed_sha256,
            "same": self.same,
            "errors": self.errors,
            "warnings": self.warnings,
        }


class SelectedVariantInstaller:
    MOD_FOLDER = FINAL_MOD_FOLDER
    MAP_NAME = GENERATED_MAP

    def __init__(self, output_dir: Path) -> None:
        self.output_dir = output_dir

    def create_package(self, variant_folder: Path) -> Path:
        xs_path = variant_folder / "generated_map.xs"
        if not xs_path.exists():
            raise FileNotFoundError(f"후보 XS를 찾을 수 없습니다: {xs_path}")
        package = self.output_dir / "selected_variant" / self.MOD_FOLDER
        if package.exists():
            shutil.rmtree(package)
        rm2 = package / "rm2"
        version28 = rm2 / "version2.8"
        for folder in [package, rm2, version28]:
            folder.mkdir(parents=True, exist_ok=True)
        for folder in [rm2, version28]:
            shutil.copy2(xs_path, folder / f"{self.MAP_NAME}.xs")
            (folder / f"{self.MAP_NAME}.xml").write_text(self.map_xml(variant_folder.name), encoding="utf-8")
        (version28 / "randommaps.set").write_text(self.randommaps_set(variant_folder.name), encoding="utf-8")
        (package / "mod.xml").write_text(self.mod_xml(variant_folder.name), encoding="utf-8")
        (package / "README.txt").write_text(f"Selected AoM MapForge variant: {variant_folder.name}\n", encoding="utf-8")
        return package

    def create_manual_package(self, variant_folder: Path) -> Path:
        source = self.create_package(variant_folder)
        manual = self.output_dir / "selected_variant_manual_install" / self.MOD_FOLDER
        if manual.exists():
            shutil.rmtree(manual)
        shutil.copytree(source, manual)
        return manual

    def create_install_commands(self, game_root: Path, package_root: Path, variant_folder: Path) -> Path:
        target = game_root / "mods" / self.MOD_FOLDER
        backup = self.output_dir / "backups" / datetime.now().strftime("%Y%m%d_%H%M%S_selected_variant")
        expected_hash = self.sha256(variant_folder / "generated_map.xs")
        command_path = self.output_dir / "selected_variant_install_commands.txt"
        command_path.write_text(
            f"""# AoM MapForge selected variant install commands
# Run in Administrator PowerShell.
$Package = '{package_root}'
$Target = '{target}'
$Backup = '{backup}'
$ExpectedHash = '{expected_hash}'
New-Item -ItemType Directory -Force -Path $Backup | Out-Null
$BackupTargets = @(
  Join-Path $Target 'mod.xml',
  Join-Path $Target 'rm2\\generated_map.xs',
  Join-Path $Target 'rm2\\generated_map.xml',
  Join-Path $Target 'rm2\\version2.8\\generated_map.xs',
  Join-Path $Target 'rm2\\version2.8\\generated_map.xml',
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
New-Item -ItemType Directory -Force -Path $Target | Out-Null
Copy-Item -LiteralPath (Join-Path $Package '*') -Destination $Target -Recurse -Force
$Installed = Join-Path $Target 'rm2\\version2.8\\generated_map.xs'
$RandomMaps = Join-Path $Target 'rm2\\version2.8\\randommaps.set'
$InstalledHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $Installed).Hash
Write-Host "Game display name: {variant_display_name(variant_folder.name)}"
Write-Host "Selected variant package: $Package"
Write-Host "Backup folder: $Backup"
Write-Host "Expected SHA256: $ExpectedHash"
Write-Host "Installed SHA256: $InstalledHash"
Write-Host "SHA match: $($InstalledHash -eq $ExpectedHash)"
Write-Host "randommaps.set has generated_map: $((Get-Content -LiteralPath $RandomMaps -Raw) -match '<map>generated_map</map>')"
""",
            encoding="utf-8",
        )
        return command_path

    def install_or_package(self, variant_folder: Path, game_root: Path | None) -> SelectedInstallResult:
        package = self.create_package(variant_folder)
        manual = self.create_manual_package(variant_folder)
        command_path = self.create_install_commands(game_root or Path("E:/ststst/steamapps/common/Age of Mythology"), manual, variant_folder)
        result = SelectedInstallResult(variant_folder.name, package, command_path, output_sha256=self.sha256(variant_folder / "generated_map.xs"))
        if game_root is None:
            result.warnings.append("게임 경로가 없어 수동 설치 패키지만 생성했습니다.")
            return result
        target = game_root / "mods" / self.MOD_FOLDER
        result.direct_write_available = self.can_write(game_root / "mods")
        if not result.direct_write_available:
            result.warnings.append("게임 mods 폴더에 직접 쓸 수 없어 수동 설치 패키지와 명령어를 생성했습니다.")
            return result
        try:
            for item in package.rglob("*"):
                if item.is_file():
                    dest = target / item.relative_to(package)
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(item, dest)
            result.installed_path = target / "rm2" / "version2.8" / "generated_map.xs"
            result.installed = True
            self.verify(result)
        except Exception as exc:
            result.errors.append(str(exc))
        return result

    def verify(self, result: SelectedInstallResult) -> SelectedInstallResult:
        if not result.installed_path or not result.installed_path.exists():
            result.errors.append("실제 게임 폴더 generated_map.xs가 없습니다.")
            return result
        result.installed_sha256 = self.sha256(result.installed_path)
        result.same = result.output_sha256 == result.installed_sha256
        mod_root = result.installed_path.parents[2]
        randommaps = mod_root / "rm2" / "version2.8" / "randommaps.set"
        if not (mod_root / "mod.xml").exists():
            result.errors.append("mod.xml 없음")
        if not (mod_root / "rm2" / "version2.8").exists():
            result.errors.append("version2.8 구조 없음")
        if not randommaps.exists() or "<map>generated_map</map>" not in randommaps.read_text(encoding="utf-8", errors="ignore"):
            result.errors.append("randommaps.set에 generated_map 등록 없음")
        if not result.same:
            result.errors.append("선택 후보 XS와 실제 설치 XS SHA256이 다릅니다.")
        return result

    def can_write(self, folder: Path) -> bool:
        try:
            folder.mkdir(parents=True, exist_ok=True)
            probe = folder / ".aom_mapforge_selected_probe.tmp"
            probe.write_text("ok", encoding="utf-8")
            probe.unlink(missing_ok=True)
            return True
        except Exception:
            return False

    def sha256(self, path: Path) -> str:
        h = hashlib.sha256()
        with path.open("rb") as handle:
            for chunk in iter(lambda: handle.read(65536), b""):
                h.update(chunk)
        return h.hexdigest().upper()

    def mod_xml(self, variant_name: str) -> str:
        display = variant_display_name(variant_name)
        return mod_xml(self.MOD_FOLDER, display, f"Selected candidate map: {variant_name}")

    def map_xml(self, variant_name: str) -> str:
        display = variant_display_name(variant_name)
        return map_xml(display, f"AoM MapForge selected candidate map: {variant_name}")

    def randommaps_set(self, variant_name: str) -> str:
        display = variant_display_name(variant_name)
        return randommaps_set([MapEntry(self.MAP_NAME, display)], display, "AoM MapForge selected map")
