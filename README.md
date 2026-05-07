# json-parser

Python용 CRUD 중심 JSON 파싱 라이브러리. 표준 `json` 모듈을 확장하여 경로 기반 접근, 스키마 검증, 타입 변환, RFC 표준 패치를 제공한다.

---

## 설치

```bash
pip install -e ".[dev]"
```

---

## 빠른 시작

```python
import json_parser as jp

# 파싱
data = jp.parse_string('{"name": "Alice", "age": 30}')

# 경로로 값 읽기
name = jp.get(data, "name")          # "Alice"

# 값 수정
jp.set(data, "age", 31)

# JSON 문자열로 직렬화
text = jp.to_json_string(data)
```

---

## Create — 생성

### `to_json_string(obj, *, indent, ensure_ascii, sort_keys, encoder)`

Python 객체를 JSON 문자열로 변환한다.

```python
jp.to_json_string({"b": 2, "a": 1})
# '{"b": 2, "a": 1}'

jp.to_json_string({"b": 2, "a": 1}, indent=2, sort_keys=True)
# '{\n  "a": 1,\n  "b": 2\n}'
```

커스텀 인코더를 사용하면 기본적으로 직렬화되지 않는 타입도 처리할 수 있다.

```python
import json

class MyEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, set):
            return sorted(obj)
        return super().default(obj)

jp.to_json_string({"tags": {3, 1, 2}}, encoder=MyEncoder)
# '{"tags": [1, 2, 3]}'
```

### `to_json_file(obj, path, *, indent, ensure_ascii, sort_keys, encoder)`

Python 객체를 JSON 파일로 저장한다. 기본 indent는 `2`이다.

```python
jp.to_json_file({"name": "Alice"}, "output.json")
jp.to_json_file({"name": "Alice"}, "output.json", indent=4, sort_keys=True)
```

### `merge(base, patch)`

두 JSON 객체를 RFC 7396(JSON Merge Patch) 방식으로 병합한다.  
`patch`에서 값이 `null`이면 `base`의 해당 키를 삭제한다.

```python
base  = {"name": "Alice", "age": 30, "role": "user"}
patch = {"age": 31, "role": None}

jp.merge(base, patch)
# {"name": "Alice", "age": 31}
```

### `build(schema)`

스키마 정의를 기반으로 기본값이 채워진 빈 JSON 구조를 생성한다.

```python
schema = {
    "type": "object",
    "properties": {
        "name":   {"type": "string"},
        "age":    {"type": "integer"},
        "active": {"type": "boolean", "default": True},
    },
}

jp.build(schema)
# {"name": "", "age": 0, "active": True}
```

---

## Read — 읽기 / 파싱

### `parse_string(text, *, strict, lenient)`

JSON 문자열을 Python 객체로 변환한다.

```python
jp.parse_string('{"key": "value"}')
# {"key": "value"}
```

**`strict=True`** — 중복 키가 있으면 `ParseError`를 발생시킨다.

```python
jp.parse_string('{"a": 1, "a": 2}', strict=True)
# ParseError: Duplicate keys detected in JSON object
```

**`lenient=True`** — 주석과 후행 쉼표를 허용한다.

```python
text = """
{
    // 사용자 정보
    "name": "Alice",  /* 이름 */
    "age": 30,
}
"""
jp.parse_string(text, lenient=True)
# {"name": "Alice", "age": 30}
```

### `parse_file(path, *, strict, lenient)`

JSON 파일을 읽어 Python 객체로 반환한다.

```python
data = jp.parse_file("data.json")
data = jp.parse_file("data.json", strict=True)
```

### `parse_stream(fp, *, strict, lenient)`

파일 객체 또는 스트림을 파싱한다.

```python
with open("data.json", "r") as f:
    data = jp.parse_stream(f)
```

### `get(obj, path, default=...)`

점 표기법 또는 브래킷 표기법으로 중첩된 값을 조회한다.

```python
data = {
    "user": {
        "address": {"city": "Seoul"},
        "scores": [100, 95, 88],
    }
}

jp.get(data, "user.address.city")   # "Seoul"
jp.get(data, "user.scores[1]")      # 95
jp.get(data, "user.email", default="N/A")  # "N/A"
```

키가 없고 `default`도 지정하지 않으면 `KeyNotFoundError`가 발생한다.

### `get_all(obj, pattern)`

와일드카드 `[*]`를 사용해 배열의 모든 요소에서 값을 추출한다.

```python
data = {
    "users": [
        {"name": "Alice", "age": 30},
        {"name": "Bob",   "age": 25},
    ]
}

jp.get_all(data, "users[*].name")   # ["Alice", "Bob"]
jp.get_all(data, "users[*].age")    # [30, 25]
```

### `validate(obj, schema)`

파싱된 객체가 스키마를 만족하는지 검증한다. 실패 시 `SchemaError`를 발생시킨다.

```python
schema = {
    "type": "object",
    "required": ["name", "age"],
    "properties": {
        "name": {"type": "string"},
        "age":  {"type": "integer"},
    },
}

jp.validate({"name": "Alice", "age": 30}, schema)  # 통과

jp.validate({"name": "Alice"}, schema)
# SchemaError: Missing required field: 'age'
```

### `cast(obj, target_type)`

파싱된 값을 지정한 Python 타입으로 변환한다. 실패 시 `TypeCastError`가 발생한다.

```python
jp.cast("42", int)       # 42
jp.cast("3.14", float)   # 3.14
jp.cast("true", bool)    # True
jp.cast("false", bool)   # False
```

dataclass 변환도 지원한다.

```python
from dataclasses import dataclass

@dataclass
class User:
    name: str
    age: int

jp.cast({"name": "Alice", "age": 30}, User)
# User(name='Alice', age=30)
```

---

## Update — 수정

### `set(obj, path, value, *, auto_create)`

경로로 지정한 위치의 값을 변경한다.

```python
data = {"user": {"name": "Alice"}}
jp.set(data, "user.name", "Bob")
# data == {"user": {"name": "Bob"}}
```

`auto_create=True`이면 중간 경로가 없을 때 자동으로 생성한다.

```python
data = {}
jp.set(data, "user.address.city", "Seoul", auto_create=True)
# data == {"user": {"address": {"city": "Seoul"}}}
```

### `set_immutable(obj, path, value, *, auto_create)`

원본을 변경하지 않고 수정된 새 객체를 반환한다.

```python
original = {"a": 1}
modified = jp.set_immutable(original, "a", 99)

# original == {"a": 1}   ← 변경 없음
# modified == {"a": 99}
```

### `set_many(obj, mapping, *, auto_create)`

`{경로: 값}` 딕셔너리로 여러 값을 한 번에 수정한다.

```python
data = {"name": "Alice", "age": 30}
jp.set_many(data, {"name": "Bob", "age": 25})
# data == {"name": "Bob", "age": 25}
```

### `rename_key(obj, old_path, new_key)`

특정 경로의 키 이름을 변경한다.

```python
data = {"user_name": "Alice"}
jp.rename_key(data, "user_name", "name")
# data == {"name": "Alice"}
```

### `transform(obj, path, fn)`

경로의 값에 변환 함수를 적용한다.

```python
data = {"price": 100}
jp.transform(data, "price", lambda x: x * 1.1)
# data == {"price": 110.0}
```

### `patch(obj, json_patch)`

RFC 6902(JSON Patch) 명세에 따라 일련의 연산을 적용한다.  
연산 중 하나라도 실패하면 예외를 발생시키고 원본은 보존된다.

```python
data = {"a": 1, "b": 2}

jp.patch(data, [
    {"op": "add",     "path": "/c",  "value": 3},
    {"op": "replace", "path": "/a",  "value": 99},
    {"op": "remove",  "path": "/b"},
])
# {"a": 99, "c": 3}
```

---

## Delete — 삭제

### `delete(obj, path, *, silent)`

경로로 지정한 키 또는 배열 요소를 삭제한다.  
`silent=True`(기본값)이면 경로가 없어도 예외를 발생시키지 않는다.

```python
data = {"a": 1, "b": 2}
jp.delete(data, "a")
# data == {"b": 2}

# 배열 인덱스 삭제
data = {"items": [10, 20, 30]}
jp.delete(data, "items[1]")
# data == {"items": [10, 30]}

# 없는 키 — silent=False이면 KeyNotFoundError
jp.delete(data, "missing", silent=False)
```

### `delete_many(obj, paths, *, silent)`

경로 목록을 받아 일괄 삭제한다.

```python
data = {"a": 1, "b": 2, "c": 3}
jp.delete_many(data, ["a", "b"])
# data == {"c": 3}
```

### `prune(obj, condition_fn)`

조건 함수가 `True`를 반환하는 모든 값을 재귀적으로 제거하고 새 객체를 반환한다.

```python
data = {"a": 1, "b": None, "c": {"d": None, "e": 5}}

jp.prune(data, lambda v: v is None)
# {"a": 1, "c": {"e": 5}}
```

### `strip_nulls(obj)`

`null` 값을 가진 키를 재귀적으로 모두 제거한다.

```python
data = {"name": "Alice", "email": None, "meta": {"role": None, "active": True}}
jp.strip_nulls(data)
# {"name": "Alice", "meta": {"active": True}}
```

### `strip_empty(obj)`

빈 문자열, 빈 배열, 빈 딕셔너리를 재귀적으로 모두 제거한다.

```python
data = {"name": "Alice", "tags": [], "bio": "", "address": {}}
jp.strip_empty(data)
# {"name": "Alice"}
```

---

## 예외

모든 예외는 `JsonParserError`를 상속한다.

| 예외 | 발생 조건 |
|------|-----------|
| `ParseError` | 잘못된 JSON 문자열 (위치 정보 포함) |
| `SchemaError` | 스키마 검증 실패 |
| `PathError` | 잘못된 경로 표현식 |
| `KeyNotFoundError` | 경로에 해당하는 키 없음 |
| `TypeCastError` | 타입 변환 실패 |

```python
from json_parser.exceptions import ParseError, KeyNotFoundError

try:
    jp.parse_string("{invalid}")
except ParseError as e:
    print(e.line, e.col, str(e))

try:
    jp.get({"a": 1}, "b")
except KeyNotFoundError as e:
    print(e.path)  # "b"
```

---

## 개발

```bash
# 테스트
pytest

# 타입 검사
mypy json_parser/

# 린트 / 포맷
ruff check .
ruff format .
```
