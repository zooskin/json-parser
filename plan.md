# JSON Parsing Library — 기능 계획 (CRUD 중심)

## 개요

본 라이브러리는 JSON 데이터를 Python에서 CRUD(Create · Read · Update · Delete) 방식으로 다룰 수 있도록 설계된다. 각 기능은 독립적인 모듈에 배치되며, 공개 API는 일관된 인터페이스를 유지한다.

---

## C — Create (생성)

Python 객체 또는 원시 데이터를 JSON 형태로 직렬화하여 생성한다.

| 기능 | 설명 | 대상 모듈 |
|------|------|-----------|
| `to_json_string(obj)` | Python 객체를 JSON 문자열로 변환 | `parser.py` |
| `to_json_file(obj, path)` | Python 객체를 JSON 파일로 저장 | `parser.py` |
| `build(schema)` | 스키마 정의를 기반으로 빈 JSON 구조 생성 | `schema.py` |
| `merge(base, patch)` | 두 JSON 객체를 병합하여 새 객체 생성 (RFC 7396) | `parser.py` |

**요구사항**
- `indent`, `ensure_ascii`, `sort_keys` 등 직렬화 옵션 지원
- 커스텀 타입 직렬화를 위한 `encoder` 훅 제공

---

## R — Read (읽기 / 파싱)

JSON 데이터를 파싱하여 Python 객체로 변환하고, 원하는 값을 조회한다.

| 기능 | 설명 | 대상 모듈 |
|------|------|-----------|
| `parse_string(text)` | JSON 문자열 → Python 객체 | `parser.py` |
| `parse_file(path)` | JSON 파일 → Python 객체 | `parser.py` |
| `parse_stream(fp)` | 파일/스트림 객체 → Python 객체 | `parser.py` |
| `get(obj, path)` | 점 표기법 경로로 값 조회 (`"user.address.city"`) | `path.py` |
| `get_all(obj, pattern)` | 와일드카드 패턴으로 다중 값 조회 (`"users[*].name"`) | `path.py` |
| `validate(obj, schema)` | 파싱 결과를 스키마와 대조하여 검증 | `schema.py` |
| `cast(obj, target_type)` | 파싱 결과를 지정 Python 타입으로 변환 | `types.py` |

**요구사항**
- 잘못된 JSON 입력 시 `ParseError` (위치 정보 포함) 발생
- `strict` 모드: 중복 키, 후행 쉼표 등 비표준 문법 차단
- `lenient` 모드: 주석(`//`, `/* */`), 후행 쉼표 허용

---

## U — Update (수정)

이미 파싱된 JSON 구조에서 특정 값을 변경한다.

| 기능 | 설명 | 대상 모듈 |
|------|------|-----------|
| `set(obj, path, value)` | 경로 지정 후 값 변경 | `path.py` |
| `set_many(obj, mapping)` | `{경로: 값}` 딕셔너리로 일괄 수정 | `path.py` |
| `rename_key(obj, old_path, new_key)` | 특정 경로의 키 이름 변경 | `path.py` |
| `transform(obj, path, fn)` | 경로의 값에 변환 함수 적용 | `path.py` |
| `patch(obj, json_patch)` | JSON Patch (RFC 6902) 적용 | `parser.py` |

**요구사항**
- 존재하지 않는 중간 경로는 `auto_create` 옵션으로 자동 생성 여부 결정
- 원본 객체를 변경하지 않는 immutable 버전(`set_immutable`) 제공
- `patch()` 실패 시 원본 상태로 원자적 롤백

---

## D — Delete (삭제)

JSON 구조에서 특정 키, 값, 또는 배열 요소를 제거한다.

| 기능 | 설명 | 대상 모듈 |
|------|------|-----------|
| `delete(obj, path)` | 경로의 키/값 쌍 제거 | `path.py` |
| `delete_many(obj, paths)` | 경로 목록을 받아 일괄 제거 | `path.py` |
| `prune(obj, condition_fn)` | 조건 함수가 `True`를 반환하는 모든 값 제거 | `path.py` |
| `strip_nulls(obj)` | `null` 값을 가진 키 전체 제거 | `parser.py` |
| `strip_empty(obj)` | 빈 문자열, 빈 배열, 빈 객체 제거 | `parser.py` |

**요구사항**
- 존재하지 않는 경로 삭제 시 기본적으로 무시 (`silent=True`)
- `strict=True` 옵션 시 존재하지 않는 경로 삭제는 `KeyNotFoundError` 발생
- 배열 요소 삭제는 인덱스(`[2]`) 및 조건(`[?age > 18]`) 모두 지원

---

## 공통 사항

### 예외 계층

```
JsonParserError
├── ParseError          # 파싱 실패 (위치 정보 포함)
├── SchemaError         # 스키마 검증 실패
├── PathError           # 잘못된 경로 표현식
├── KeyNotFoundError    # 경로에 해당하는 키 없음
└── TypeCastError       # 타입 변환 실패
```

### 우선순위

| 단계 | 기능 | 비고 |
|------|------|------|
| 1단계 | Read 전체 + Create 기본 | 핵심 파싱 기능 |
| 2단계 | Update + Delete | 구조 조작 |
| 3단계 | 스키마 검증, lenient 모드, RFC 패치 | 확장 기능 |
