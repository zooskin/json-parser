# JSON Parsing Library — Claude Code Guide

## 프로젝트 개요

Python으로 작성된 JSON 데이터 파싱 라이브러리. 표준 `json` 모듈을 확장하여 스키마 검증, 경로 기반 접근, 타입 변환, 오류 리포팅 등의 기능을 제공한다.

## 디렉토리 구조

```
json_parsing/
├── json_parser/          # 라이브러리 소스
│   ├── __init__.py
│   ├── parser.py         # 핵심 파싱 로직
│   ├── schema.py         # 스키마 검증
│   ├── path.py           # JSONPath / 경로 접근
│   ├── types.py          # 타입 변환 유틸
│   └── exceptions.py     # 커스텀 예외 클래스
├── tests/
│   ├── __init__.py
│   ├── test_parser.py
│   ├── test_schema.py
│   └── fixtures/         # 테스트용 JSON 샘플 파일
├── pyproject.toml
└── CLAUDE.md
```

## 개발 환경 설정

```bash
# 의존성 설치
pip install -e ".[dev]"

# 테스트 실행
pytest

# 타입 검사
mypy json_parser/

# 린트
ruff check json_parser/
ruff format json_parser/
```

## 빌드 및 테스트 명령어

| 명령어 | 설명 |
|--------|------|
| `pytest` | 전체 테스트 실행 |
| `pytest -x` | 첫 번째 실패 시 중단 |
| `pytest tests/test_parser.py` | 특정 파일만 테스트 |
| `mypy json_parser/` | 정적 타입 검사 |
| `ruff check .` | 린트 검사 |
| `ruff format .` | 코드 포맷 |

## 코드 컨벤션

- **Python 버전**: 3.10+
- **타입 힌트**: 모든 public 함수/메서드에 필수
- **포맷터**: `ruff format` (Black 호환)
- **린터**: `ruff check`
- **테스트 프레임워크**: `pytest`
- **문서화**: 공개 API에만 간결한 docstring 작성 (WHY가 명확한 경우에만)

## 아키텍처 원칙

- **핵심 파싱** (`parser.py`): 입력 수신, 표준 `json` 모듈 위임, 후처리 적용
- **스키마 검증** (`schema.py`): 파싱 결과에 대한 구조/타입 검증, 파싱 로직과 분리
- **경로 접근** (`path.py`): 중첩 구조를 점 표기법 또는 브래킷 표기법으로 탐색
- **예외 계층** (`exceptions.py`): 모든 라이브러리 예외는 `JsonParserError`를 기반으로 함

## 예외 처리 규칙

- 라이브러리 경계(공개 API 입력)에서만 검증 수행
- 내부 함수 간에는 방어적 검증 없이 신뢰하여 호출
- 표준 `json.JSONDecodeError`는 라이브러리 전용 예외로 래핑하여 노출

## 테스트 규칙

- 실제 JSON 문자열 또는 fixture 파일 사용 — mock 기반 파싱 테스트 금지
- `tests/fixtures/`에 경계 케이스용 JSON 샘플을 추가
- 단위 테스트와 통합 테스트를 같은 `tests/` 디렉토리에서 관리

## 하지 말아야 할 것

- 표준 라이브러리 `json` 모듈을 완전히 재구현하지 않는다
- 요청하지 않은 기능을 미리 추가하지 않는다
- 불필요한 추상화 레이어를 만들지 않는다
- 공개 API 변경 시 하위 호환성 shim을 추가하지 않고 직접 수정한다
