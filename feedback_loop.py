from __future__ import annotations


class FeedbackLoop:
    def recommendations(self, feedback: dict[str, str]) -> list[str]:
        result = feedback.get("result", "")
        if result == "맵 목록에 안 보임":
            return ["설치 경로와 mods/AoM_MapForge/rm2 구조를 우선 재검사합니다.", "파일명을 영문/숫자/밑줄 중심으로 단순화합니다."]
        if result == "로딩 중 튕김":
            return ["XS 문법 검사, 오브젝트명, 지형명 검사를 강화합니다.", "templates 파일의 값이 실제 AoM:EE 이름과 맞는지 확인합니다."]
        if result == "자원 배치 이상":
            return ["자동 보정에서 금광, 숲, 사냥감 거리 제한을 더 엄격하게 적용합니다."]
        if result == "시작 위치 이상":
            return ["team_layout 시작 위치를 다시 계산하고 물/절벽 회피 검사를 강화합니다."]
        if result == "로드 성공":
            return ["현재 설정을 유지하고 이미지 유사도 개선에 집중합니다."]
        if result:
            return ["사용자 입력 내용을 generation_log.json과 validation_report.html에 반영해 다음 생성 때 참고합니다."]
        return []
