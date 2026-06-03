from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class ModCleanupReport:
    mods_root: Path
    nested_mods: list[Path] = field(default_factory=list)
    generated_map_files: list[Path] = field(default_factory=list)
    randommaps_sets: list[Path] = field(default_factory=list)
    generated_map_registrations: list[Path] = field(default_factory=list)
    test_minimal_registrations: list[Path] = field(default_factory=list)
    active_mod_lines: list[str] = field(default_factory=list)
    recommendations: list[str] = field(default_factory=list)

    def to_text(self) -> str:
        lines = [f"mods_root: {self.mods_root}"]
        for title, values in [
            ("nested_mods", self.nested_mods),
            ("generated_map_files", self.generated_map_files),
            ("randommaps_sets", self.randommaps_sets),
            ("generated_map_registrations", self.generated_map_registrations),
            ("test_minimal_registrations", self.test_minimal_registrations),
            ("active_mod_lines", self.active_mod_lines),
            ("recommendations", self.recommendations),
        ]:
            lines.append(title + ":")
            if values:
                lines.extend(f"- {value}" for value in values)
            else:
                lines.append("- none")
        return "\n".join(lines)


class ModCleanupChecker:
    def inspect(self, game_root: Path) -> ModCleanupReport:
        mods_root = self._mods_root(game_root)
        report = ModCleanupReport(mods_root=mods_root)
        if not mods_root.exists():
            report.recommendations.append("mods 폴더를 찾지 못했습니다. AoM:EE 설치 경로를 다시 지정하세요.")
            return report

        report.nested_mods = sorted(
            path for path in mods_root.rglob("mods") if path.resolve() != mods_root.resolve()
        )
        report.generated_map_files = sorted(mods_root.rglob("generated_map.xs"))
        report.randommaps_sets = sorted(mods_root.rglob("randommaps.set"))

        for set_file in report.randommaps_sets:
            text = set_file.read_text(encoding="utf-8", errors="ignore")
            if "<map>generated_map</map>" in text:
                report.generated_map_registrations.append(set_file)
            if "<map>TEST_MINIMAL</map>" in text:
                report.test_minimal_registrations.append(set_file)

        status = mods_root / "mod-status.txt"
        if status.exists():
            try:
                text = status.read_text(encoding="utf-16-le")
            except Exception:
                text = status.read_text(encoding="utf-8", errors="ignore")
            report.active_mod_lines = [
                line for line in text.splitlines()
                if "Yes" in line and (
                    '"AoM_MapForge"' in line
                    or '"AoM_MapForge_Final"' in line
                    or '"AoM_MapForge_Test"' in line
                    or '"BalancedSymmetricalPlains"' in line
                )
            ]

        self._recommend(report)
        return report

    def _mods_root(self, selected: Path) -> Path:
        selected = selected.resolve()
        if selected.name.lower() == "mods":
            return selected
        if (selected / "mods").exists():
            return selected / "mods"
        return selected

    def _recommend(self, report: ModCleanupReport) -> None:
        if report.nested_mods:
            report.recommendations.append("mods 폴더 안에 다시 mods 폴더가 있습니다. 해당 중첩 모드는 백업 후 비활성화하거나 정리하세요.")
        if len(report.generated_map_files) > 3:
            report.recommendations.append("generated_map.xs가 여러 위치에 있습니다. AoM_MapForge_Final 단일 실사용 모드 경로만 남기는 것을 권장합니다.")
        if len(report.generated_map_registrations) > 1:
            report.recommendations.append("generated_map 등록이 여러 randommaps.set에 있습니다. 활성 모드 우선순위 충돌 가능성이 있습니다.")
        if not report.test_minimal_registrations:
            report.recommendations.append("TEST_MINIMAL 등록이 없습니다. 개발자 모드가 필요할 때만 AoM_MapForge_Test 패키지를 설치하세요.")
        if any("BalancedSymmetricalPlains" in line and "Yes" in line for line in report.active_mod_lines):
            report.recommendations.append("BalancedSymmetricalPlains가 활성화되어 있습니다. 테스트 중에는 AoM_MapForge_Final만 활성화해 충돌을 줄이세요.")
