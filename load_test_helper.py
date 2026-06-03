from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


LOAD_RESULTS = [
    "로드 성공",
    "맵 목록에 안 보임",
    "로딩 중 튕김",
    "자원 배치 이상",
    "시작 위치 이상",
    "기타 오류",
]


@dataclass
class LoadTestSummary:
    checks: dict[str, bool]
    notes: list[str]


class LoadTestHelper:
    def __init__(self, output_dir: Path) -> None:
        self.output_dir = output_dir

    def inspect_install(self, installed_xs: Path | None, allowed_objects: list[str]) -> LoadTestSummary:
        notes = ["프로그램은 게임 내부 로드 성공을 100% 확인할 수 없습니다. 대신 설치 파일과 XS 구조를 자동 검사합니다."]
        xs_text = ""
        if installed_xs and installed_xs.exists():
            try:
                xs_text = installed_xs.read_text(encoding="utf-8")
            except Exception as exc:
                notes.append(f"설치된 XS 파일을 읽지 못했습니다: {exc}")
        checks = {
            "installed_file_exists": bool(installed_xs and installed_xs.exists()),
            "xs_non_empty": bool(installed_xs and installed_xs.exists() and installed_xs.stat().st_size > 0),
            "has_main": "void main(void)" in xs_text,
            "has_player_locations": "rmSetPlayerLocation" in xs_text,
            "has_recent_log": (self.output_dir / "generation_log.json").exists(),
        }
        checks["template_objects_present"] = all(name in xs_text for name in allowed_objects if name)
        return LoadTestSummary(checks, notes)

    def save_feedback(self, result: str, details: str) -> Path:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / "load_test_feedback.json"
        payload = {"result": result, "details": details}
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return path

    def read_feedback(self) -> dict[str, str]:
        try:
            return json.loads((self.output_dir / "load_test_feedback.json").read_text(encoding="utf-8"))
        except Exception:
            return {}
