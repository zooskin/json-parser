from __future__ import annotations

import copy
import re
from typing import Any, Callable

from .exceptions import KeyNotFoundError, PathError

_SENTINEL = object()


def _parse_path(path: str) -> list[str | int]:
    if not path:
        raise PathError("Path cannot be empty")
    tokens: list[str | int] = []
    # "a.b[0].c[*]" → ["a", "b", 0, "c", "*"]
    for part in re.split(r"\.|\[|\]\.?", path):
        part = part.strip()
        if not part:
            continue
        if part == "*":
            tokens.append("*")
        elif re.fullmatch(r"\d+", part):
            tokens.append(int(part))
        elif re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*|\*", part):
            tokens.append(part)
        else:
            raise PathError(f"Invalid path segment: '{part}'")
    if not tokens:
        raise PathError(f"Invalid path: '{path}'")
    return tokens


def _navigate(obj: Any, tokens: list[str | int]) -> Any:
    current = obj
    for token in tokens:
        try:
            current = current[token]
        except (KeyError, IndexError, TypeError):
            return _SENTINEL
    return current


def _collect(obj: Any, tokens: list[str | int]) -> list[Any]:
    if not tokens:
        return [obj]
    token, rest = tokens[0], tokens[1:]
    if token == "*":
        items = obj.values() if isinstance(obj, dict) else (obj if isinstance(obj, list) else [])
        results: list[Any] = []
        for item in items:
            results.extend(_collect(item, rest))
        return results
    try:
        return _collect(obj[token], rest)
    except (KeyError, IndexError, TypeError):
        return []


def _set_at(obj: Any, tokens: list[str | int], value: Any, auto_create: bool) -> None:
    token = tokens[0]
    if len(tokens) == 1:
        obj[token] = value
        return
    try:
        child = obj[token]
    except (KeyError, IndexError, TypeError):
        if not auto_create:
            raise KeyNotFoundError(str(token))
        child: dict[str, Any] = {}
        obj[token] = child
    _set_at(child, tokens[1:], value, auto_create)


# --- Read ---

def get(obj: Any, path: str, default: Any = _SENTINEL) -> Any:
    tokens = _parse_path(path)
    result = _navigate(obj, tokens)
    if result is _SENTINEL:
        if default is _SENTINEL:
            raise KeyNotFoundError(path)
        return default
    return result


def get_all(obj: Any, pattern: str) -> list[Any]:
    tokens = _parse_path(pattern)
    return _collect(obj, tokens)


# --- Update ---

def set(obj: Any, path: str, value: Any, *, auto_create: bool = False) -> None:
    tokens = _parse_path(path)
    _set_at(obj, tokens, value, auto_create)


def set_immutable(obj: Any, path: str, value: Any, *, auto_create: bool = False) -> Any:
    result = copy.deepcopy(obj)
    set(result, path, value, auto_create=auto_create)
    return result


def set_many(obj: Any, mapping: dict[str, Any], *, auto_create: bool = False) -> None:
    for path, value in mapping.items():
        set(obj, path, value, auto_create=auto_create)


def rename_key(obj: Any, old_path: str, new_key: str) -> None:
    tokens = _parse_path(old_path)
    parent = _navigate(obj, tokens[:-1]) if len(tokens) > 1 else obj
    old_key = tokens[-1]
    if parent is _SENTINEL or not isinstance(parent, dict) or old_key not in parent:
        raise KeyNotFoundError(old_path)
    parent[new_key] = parent.pop(old_key)


def transform(obj: Any, path: str, fn: Callable[[Any], Any]) -> None:
    tokens = _parse_path(path)
    current = _navigate(obj, tokens)
    if current is _SENTINEL:
        raise KeyNotFoundError(path)
    _set_at(obj, tokens, fn(current), False)


# --- Delete ---

def delete(obj: Any, path: str, *, silent: bool = True) -> None:
    tokens = _parse_path(path)
    parent = _navigate(obj, tokens[:-1]) if len(tokens) > 1 else obj
    last = tokens[-1]
    if parent is _SENTINEL:
        if not silent:
            raise KeyNotFoundError(path)
        return
    try:
        if isinstance(parent, list):
            del parent[int(last)]
        else:
            del parent[last]
    except (KeyError, IndexError):
        if not silent:
            raise KeyNotFoundError(path)


def delete_many(obj: Any, paths: list[str], *, silent: bool = True) -> None:
    for path in paths:
        delete(obj, path, silent=silent)


def prune(obj: Any, condition_fn: Callable[[Any], bool]) -> Any:
    if isinstance(obj, dict):
        return {k: prune(v, condition_fn) for k, v in obj.items() if not condition_fn(v)}
    if isinstance(obj, list):
        return [prune(item, condition_fn) for item in obj if not condition_fn(item)]
    return obj
