from __future__ import annotations

import copy
import json
import re
from pathlib import Path
from typing import IO, Any

from .exceptions import ParseError


# --- Create ---

def to_json_string(
    obj: Any,
    *,
    indent: int | None = None,
    ensure_ascii: bool = True,
    sort_keys: bool = False,
    encoder: type[json.JSONEncoder] | None = None,
) -> str:
    return json.dumps(obj, indent=indent, ensure_ascii=ensure_ascii, sort_keys=sort_keys, cls=encoder)


def to_json_file(
    obj: Any,
    path: str | Path,
    *,
    indent: int | None = 2,
    ensure_ascii: bool = True,
    sort_keys: bool = False,
    encoder: type[json.JSONEncoder] | None = None,
) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=indent, ensure_ascii=ensure_ascii, sort_keys=sort_keys, cls=encoder)


def merge(base: dict[str, Any], patch: dict[str, Any]) -> dict[str, Any]:
    """RFC 7396 JSON Merge Patch — null 값은 해당 키 삭제를 의미한다."""
    result = copy.deepcopy(base)
    for key, value in patch.items():
        if value is None:
            result.pop(key, None)
        elif isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = merge(result[key], value)
        else:
            result[key] = copy.deepcopy(value)
    return result


# --- Read ---

def _strip_comments(text: str) -> str:
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL)
    text = re.sub(r"//[^\n]*", "", text)
    return text


def _strip_trailing_commas(text: str) -> str:
    return re.sub(r",\s*([}\]])", r"\1", text)


def _raise_on_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    keys = [k for k, _ in pairs]
    if len(keys) != len(set(keys)):
        raise ParseError("Duplicate keys detected in JSON object")
    return dict(pairs)


def parse_string(text: str, *, strict: bool = False, lenient: bool = False) -> Any:
    if lenient:
        text = _strip_comments(text)
        text = _strip_trailing_commas(text)
    try:
        if strict:
            return json.loads(text, object_pairs_hook=_raise_on_duplicate_keys)
        return json.loads(text)
    except json.JSONDecodeError as e:
        raise ParseError(e.msg, line=e.lineno, col=e.colno) from e


def parse_file(path: str | Path, *, strict: bool = False, lenient: bool = False) -> Any:
    with open(path, "r", encoding="utf-8") as f:
        return parse_string(f.read(), strict=strict, lenient=lenient)


def parse_stream(fp: IO[str], *, strict: bool = False, lenient: bool = False) -> Any:
    return parse_string(fp.read(), strict=strict, lenient=lenient)


# --- Update ---

def patch(obj: Any, json_patch: list[dict[str, Any]]) -> Any:
    """RFC 6902 JSON Patch. 실패 시 원본 상태로 원자적 롤백."""
    result = copy.deepcopy(obj)
    try:
        for operation in json_patch:
            op = operation["op"]
            parts = [p for p in operation["path"].split("/") if p]

            if op in ("add", "replace"):
                value = copy.deepcopy(operation["value"])
                if not parts:
                    result = value
                    continue
                target = result
                for part in parts[:-1]:
                    target = target[int(part)] if isinstance(target, list) else target[part]
                last = parts[-1]
                if isinstance(target, list):
                    if last == "-":
                        target.append(value)
                    else:
                        target[int(last)] = value
                else:
                    target[last] = value

            elif op == "remove":
                target = result
                for part in parts[:-1]:
                    target = target[int(part)] if isinstance(target, list) else target[part]
                last = parts[-1]
                if isinstance(target, list):
                    del target[int(last)]
                else:
                    del target[last]

            else:
                raise ValueError(f"Unsupported JSON Patch op: {op}")

        return result
    except Exception:
        raise


# --- Delete ---

def strip_nulls(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {k: strip_nulls(v) for k, v in obj.items() if v is not None}
    if isinstance(obj, list):
        return [strip_nulls(item) for item in obj]
    return obj


def strip_empty(obj: Any) -> Any:
    if isinstance(obj, dict):
        result = {}
        for k, v in obj.items():
            cleaned = strip_empty(v)
            if cleaned != "" and cleaned != [] and cleaned != {}:
                result[k] = cleaned
        return result
    if isinstance(obj, list):
        cleaned = [strip_empty(item) for item in obj]
        return [item for item in cleaned if item != "" and item != [] and item != {}]
    return obj
