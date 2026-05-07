from __future__ import annotations

from typing import Any

from .exceptions import SchemaError

_TYPE_MAP: dict[str, type | tuple[type, ...]] = {
    "string": str,
    "integer": int,
    "number": (int, float),
    "boolean": bool,
    "array": list,
    "object": dict,
    "null": type(None),
}

_DEFAULTS: dict[str, Any] = {
    "string": "",
    "integer": 0,
    "number": 0.0,
    "boolean": False,
    "array": [],
    "object": {},
    "null": None,
}


# --- Create ---

def build(schema: dict[str, Any]) -> Any:
    if "default" in schema:
        return schema["default"]
    schema_type = schema.get("type")
    if schema_type == "object":
        return {key: build(prop) for key, prop in schema.get("properties", {}).items()}
    if schema_type == "array":
        return []
    return _DEFAULTS.get(schema_type)  # type: ignore[arg-type]


# --- Read ---

def validate(obj: Any, schema: dict[str, Any]) -> None:
    schema_type = schema.get("type")

    if schema_type:
        expected = _TYPE_MAP.get(schema_type)
        if expected and not isinstance(obj, expected):
            # bool은 int의 서브클래스이므로 integer 검증 시 별도 처리
            if not (schema_type == "integer" and isinstance(obj, bool)):
                raise SchemaError(
                    f"Expected type '{schema_type}', got '{type(obj).__name__}'"
                )

    if schema_type == "object" and isinstance(obj, dict):
        for field in schema.get("required", []):
            if field not in obj:
                raise SchemaError(f"Missing required field: '{field}'")
        for key, prop_schema in schema.get("properties", {}).items():
            if key in obj:
                validate(obj[key], prop_schema)

    if schema_type == "array" and isinstance(obj, list) and "items" in schema:
        for item in obj:
            validate(item, schema["items"])
