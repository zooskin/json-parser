from __future__ import annotations

import io
import json
from pathlib import Path

import pytest

from json_parser import (
    merge,
    parse_file,
    parse_stream,
    parse_string,
    patch,
    strip_empty,
    strip_nulls,
    to_json_file,
    to_json_string,
)
from json_parser.exceptions import ParseError

FIXTURES = Path(__file__).parent / "fixtures"


# --- Create ---

class TestToJsonString:
    def test_basic(self):
        assert to_json_string({"a": 1}) == '{"a": 1}'

    def test_indent_option(self):
        result = to_json_string({"a": 1}, indent=2)
        assert "\n" in result

    def test_sort_keys_option(self):
        result = to_json_string({"b": 2, "a": 1}, sort_keys=True)
        assert result.index('"a"') < result.index('"b"')

    def test_custom_encoder(self):
        class MyEncoder(json.JSONEncoder):
            def default(self, obj: object) -> object:
                if isinstance(obj, set):
                    return sorted(obj)
                return super().default(obj)

        result = to_json_string({"x": {1, 2}}, encoder=MyEncoder)
        assert json.loads(result) == {"x": [1, 2]}


class TestToJsonFile:
    def test_writes_file(self, tmp_path: Path):
        target = tmp_path / "out.json"
        to_json_file({"hello": "world"}, target)
        assert json.loads(target.read_text(encoding="utf-8")) == {"hello": "world"}


class TestMerge:
    def test_rfc7396_null_removes_key(self):
        result = merge({"a": 1, "b": 2}, {"b": None})
        assert result == {"a": 1}

    def test_nested_merge(self):
        base = {"user": {"name": "Alice", "age": 30}}
        result = merge(base, {"user": {"age": 31}})
        assert result == {"user": {"name": "Alice", "age": 31}}


# --- Read ---

class TestParseString:
    def test_valid_json(self):
        assert parse_string('{"key": "value"}') == {"key": "value"}

    def test_invalid_json_raises_parse_error(self):
        with pytest.raises(ParseError):
            parse_string("{bad json}")

    def test_strict_rejects_duplicate_keys(self):
        with pytest.raises(ParseError, match="Duplicate"):
            parse_string('{"a": 1, "a": 2}', strict=True)

    def test_lenient_allows_trailing_comma(self):
        result = parse_string('{"a": 1, "b": 2,}', lenient=True)
        assert result == {"a": 1, "b": 2}

    def test_lenient_allows_comments(self):
        text = '{"a": 1, /* comment */ "b": 2 // end\n}'
        result = parse_string(text, lenient=True)
        assert result == {"a": 1, "b": 2}


class TestParseFile:
    def test_reads_fixture(self):
        result = parse_file(FIXTURES / "simple.json")
        assert result["name"] == "Alice"

    def test_missing_file_raises(self):
        with pytest.raises(FileNotFoundError):
            parse_file("nonexistent.json")


class TestParseStream:
    def test_reads_from_io(self):
        fp = io.StringIO('{"stream": true}')
        assert parse_stream(fp) == {"stream": True}


# --- Update ---

class TestPatch:
    def test_rfc6902_add(self):
        result = patch({"a": 1}, [{"op": "add", "path": "/b", "value": 2}])
        assert result == {"a": 1, "b": 2}

    def test_rfc6902_replace(self):
        result = patch({"a": 1}, [{"op": "replace", "path": "/a", "value": 99}])
        assert result == {"a": 99}

    def test_rfc6902_remove(self):
        result = patch({"a": 1, "b": 2}, [{"op": "remove", "path": "/b"}])
        assert result == {"a": 1}

    def test_rollback_on_failure(self):
        original = {"a": 1}
        with pytest.raises(Exception):
            patch(original, [{"op": "remove", "path": "/nonexistent"}])
        assert original == {"a": 1}


# --- Delete ---

class TestStripNulls:
    def test_removes_null_values(self):
        assert strip_nulls({"a": 1, "b": None}) == {"a": 1}

    def test_nested_nulls(self):
        data = {"x": {"y": None, "z": 3}}
        assert strip_nulls(data) == {"x": {"z": 3}}


class TestStripEmpty:
    def test_removes_empty_string(self):
        assert strip_empty({"a": "hello", "b": ""}) == {"a": "hello"}

    def test_removes_empty_list(self):
        assert strip_empty({"a": [1, 2], "b": []}) == {"a": [1, 2]}

    def test_removes_empty_dict(self):
        assert strip_empty({"a": {"x": 1}, "b": {}}) == {"a": {"x": 1}}
