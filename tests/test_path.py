from __future__ import annotations

import pytest

from json_parser import (
    delete,
    delete_many,
    get,
    get_all,
    prune,
    rename_key,
    set,
    set_immutable,
    set_many,
    transform,
)
from json_parser.exceptions import KeyNotFoundError, PathError


# --- Read ---

class TestGet:
    def test_simple_key(self):
        assert get({"a": 1}, "a") == 1

    def test_nested_dot_notation(self):
        obj = {"user": {"address": {"city": "Seoul"}}}
        assert get(obj, "user.address.city") == "Seoul"

    def test_bracket_index(self):
        obj = {"items": [10, 20, 30]}
        assert get(obj, "items[1]") == 20

    def test_default_on_missing(self):
        assert get({"a": 1}, "b", default="fallback") == "fallback"

    def test_missing_no_default_raises(self):
        with pytest.raises(KeyNotFoundError):
            get({"a": 1}, "b")

    def test_invalid_path_raises_path_error(self):
        with pytest.raises(PathError):
            get({}, "")


class TestGetAll:
    def test_wildcard_array(self):
        obj = {"users": [{"name": "Alice"}, {"name": "Bob"}]}
        assert get_all(obj, "users[*].name") == ["Alice", "Bob"]

    def test_nested_wildcard(self):
        obj = {"a": {"x": 1}, "b": {"x": 2}}
        assert sorted(get_all(obj, "a.x")) == [1]


# --- Update ---

class TestSet:
    def test_sets_existing_key(self):
        obj = {"a": 1}
        set(obj, "a", 99)
        assert obj["a"] == 99

    def test_auto_create_intermediate(self):
        obj: dict = {}
        set(obj, "a", {"b": 1}, auto_create=True)
        assert obj == {"a": {"b": 1}}

    def test_missing_intermediate_raises_without_auto_create(self):
        obj: dict = {}
        with pytest.raises(KeyNotFoundError):
            set(obj, "a.b", 1, auto_create=False)


class TestSetImmutable:
    def test_returns_new_object(self):
        obj = {"a": 1}
        result = set_immutable(obj, "a", 2)
        assert result == {"a": 2}

    def test_does_not_mutate_original(self):
        obj = {"a": 1}
        set_immutable(obj, "a", 2)
        assert obj["a"] == 1


class TestSetMany:
    def test_applies_all_paths(self):
        obj = {"a": 1, "b": 2}
        set_many(obj, {"a": 10, "b": 20})
        assert obj == {"a": 10, "b": 20}


class TestRenameKey:
    def test_renames_key(self):
        obj = {"old": 42}
        rename_key(obj, "old", "new")
        assert "new" in obj and "old" not in obj

    def test_missing_key_raises(self):
        with pytest.raises(KeyNotFoundError):
            rename_key({"a": 1}, "b", "c")


class TestTransform:
    def test_applies_function(self):
        obj = {"score": 10}
        transform(obj, "score", lambda x: x * 2)
        assert obj["score"] == 20


# --- Delete ---

class TestDelete:
    def test_removes_existing_key(self):
        obj = {"a": 1, "b": 2}
        delete(obj, "a")
        assert "a" not in obj

    def test_silent_on_missing(self):
        obj = {"a": 1}
        delete(obj, "nonexistent", silent=True)  # 예외 없이 통과

    def test_strict_raises_on_missing(self):
        with pytest.raises(KeyNotFoundError):
            delete({"a": 1}, "b", silent=False)

    def test_removes_array_element_by_index(self):
        obj = {"items": [1, 2, 3]}
        delete(obj, "items[1]")
        assert obj["items"] == [1, 3]


class TestDeleteMany:
    def test_removes_multiple_keys(self):
        obj = {"a": 1, "b": 2, "c": 3}
        delete_many(obj, ["a", "b"])
        assert obj == {"c": 3}


class TestPrune:
    def test_removes_matching_values(self):
        obj = {"a": 1, "b": None, "c": 3}
        result = prune(obj, lambda v: v is None)
        assert result == {"a": 1, "c": 3}

    def test_nested_prune(self):
        obj = {"x": {"y": None, "z": 1}}
        result = prune(obj, lambda v: v is None)
        assert result == {"x": {"z": 1}}
