# AoM MapForge

AoM MapForge는 맵 이미지와 설명을 바탕으로 Age of Mythology: Extended Edition용 랜덤맵 스크립트 `.xs`를 생성하는 도구입니다.

## 현재 버전의 범위

- `.xs` 랜덤맵 스크립트 생성
- `.scx` 시나리오 파일 직접 생성은 제외
- 0~100 좌표계 기반 JSON 중간 포맷 저장
- 2명 기준 안정 배치, 4/6/8명 시작 위치 템플릿 포함
- 오브젝트명과 지형명은 `templates/`에서 수정 가능
- 한국어 기본 UI와 언어 전환 기능 제공
- 오류 방지용 템플릿 검사, 자동 보정, XS 구조 검사
- 2D 미리보기 이미지와 HTML 검증/유사도 리포트 생성
- Vision/OCR/OpenCV 선택 모듈 어댑터와 안전 fallback
- AoM:EE 설치 경로 자동 탐색 및 mods 설치 보조
- 로드 테스트 피드백 저장과 다음 생성용 원인 추정
- `mod.xml`, 랜덤맵 `.xml`, `randommaps.set`, `mod-status.txt` 자동 생성으로 게임 목록 표시 우선 지원

## 실행 방법

```bash
cd AoM_MapForge
python main.py
```

Windows에서 `python` 명령이 잡히지 않으면 `run_mapforge.bat`를 실행하거나 Python 설치 시 `py -3` 실행기를 활성화하세요.

## 사용 방법

1. `이미지 불러오기`로 스케치나 미니맵 이미지를 선택합니다.
2. 맵 이름과 플레이어 수를 정합니다.
3. 설명 칸에 설계 의도를 적습니다.
   - 예: `양 진영이 공평함`
   - 예: `중앙 금광은 위험하지만 보상이 큼`
   - 예: `북쪽은 방어에 유리함`
4. `이미지 분석 및 JSON 생성`으로 중간 설계를 확인합니다.
5. `맵 검증 + 미리보기 생성`을 누르면 자동 보정, 밸런스 검사, XS 구조 검사, 미리보기 생성, 리포트 생성이 한 번에 실행됩니다.
6. `AoM 설치 경로 찾기`로 설치 폴더를 자동 탐색하거나 직접 선택합니다.
7. `AoM에 설치`를 누르고 게임의 `mods` 폴더 또는 게임 폴더를 선택합니다.
8. `게임 등록 검사`를 눌러 `YES`가 나오는지 확인합니다.
9. 게임에서 테스트한 뒤 `게임 테스트 결과`를 저장하면 다음 생성 리포트에 원인 추정이 반영됩니다.

## 생성 파일

전체 생성 흐름은 `output/` 폴더에 다음 파일을 만듭니다.

```text
generated_map.json
generated_map.xs
generated_preview.png
validation_report.html
similarity_report.html
generation_log.json
load_test_feedback.json
```

`generated_map.json`에는 원본 이미지 분석 결과, 텍스트 요구사항, 자동 보정 내역, 검증 결과, 유사도 점수가 함께 저장됩니다.

## AoM:EE 랜덤맵 등록 구조

AoM MapForge는 목록 표시 가능성을 높이기 위해 다음 구조를 생성합니다.

```text
mods/
  AoM_MapForge/
    mod.xml
    README.txt
    rm2/
      generated_map.xs
      generated_map.xml
      version1.0/
        generated_map.xs
        generated_map.xml
      version2.8/
        generated_map.xs
        generated_map.xml
        randommaps.set
        randomland.set
```

또한 `mods/mod-status.txt`에 `AoM_MapForge` 활성화 행을 추가합니다. 게임에서 여전히 보이지 않으면 Mods 메뉴에서 `AoM_MapForge`가 활성화되어 있는지 확인하세요.

## 언어 설정

기본 언어는 한국어입니다. 프로그램 오른쪽 위의 언어 선택 상자에서 영어로 바꿀 수 있습니다.

언어 파일은 UTF-8 JSON으로 관리합니다.

```text
language/
  ko_KR.json
  en_US.json
```

일본어 또는 중국어를 추가하려면 같은 키 구조로 `ja_JP.json`, `zh_CN.json` 같은 파일을 추가하면 됩니다.

## 저장 위치

프로그램 안에서 mods 폴더를 선택하면 아래 구조로 저장합니다.

```text
mods/
  AoM MapForge/
    rm2/
      version2.8/
        custom_map.xs
```

설치 환경에 따라 `version2.8` 대신 `version1.0` 또는 다른 폴더가 필요할 수 있습니다. 그런 경우 `installer.py`의 저장 경로를 수정하세요.

## 게임에서 테스트

1. Age of Mythology: Extended Edition을 실행합니다.
2. Mods 메뉴에서 `AoM MapForge` 모드를 활성화합니다.
3. 랜덤맵 게임 생성 화면에서 생성한 맵 이름이 보이는지 확인합니다.
4. 우선 2명 플레이어로 테스트합니다.
5. 맵이 뜨지 않으면 게임을 재시작하고 `.xs` 파일 위치와 폴더명을 확인합니다.

## 오류가 났을 때 먼저 볼 곳

- `templates/aom_objects.txt`: `Gold mine`, `deer`, `Settlement`, `relic` 같은 오브젝트명 수정
- `templates/aom_terrains.txt`: `GrassA`, `Greek River`, `RoadA` 같은 지형명 수정
- `language/ko_KR.json`: 한국어 UI 문구 수정
- `validation_report.html`: 자동 보정 내역과 XS 구조 검사 결과 확인
- `similarity_report.html`: 이미지 유사도 항목별 점수 확인
- `xs_generator.py`: 사용 중인 AoM:EE 랜덤맵 함수 호출 수정
- `installer.py`: mods 내부 `rm2/version2.8` 경로 수정

## 확장 계획

- OpenAI Vision API 연결로 이미지 색상, 화살표, 텍스트 메모 자동 분석
- OCR 모듈 연결
- 실제 이미지 색상 기반 물, 숲, 산, 길 영역 추출
- AoM:EE 설치 경로 자동 탐색
- 생성된 `.xs` 검증기 추가
- `.scx` 시나리오 파일 생성은 고급 기능으로 별도 연구 후 추가
