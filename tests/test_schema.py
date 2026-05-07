from __future__ import annotations

import pytest

from json_parser import build, validate
from json_parser.exceptions import SchemaError


class TestBuild:
    def test_builds_empty_object_from_schema(self):
        schema = {"type": "object", "properties": {}}
        assert build(schema) == {}

    def test_fills_default_values(self):
        schema = {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "age": {"type": "integer"},
                "active": {"type": "boolean"},
            },
        }
        result = build(schema)
        assert result == {"name": "", "age": 0, "active": False}

    def test_nested_schema(self):
        schema = {
            "type": "object",
            "properties": {
                "address": {
                    "type": "object",
                    "properties": {"city": {"type": "string"}},
                }
            },
        }
        assert build(schema) == {"address": {"city": ""}}


class TestValidate:
    def test_valid_object_passes(self):
        schema = {"type": "object", "properties": {"name": {"type": "string"}}}
        validate({"name": "Alice"}, schema)  # 예외 없음

    def test_missing_required_field_raises(self):
        schema = {"type": "object", "required": ["name"], "properties": {}}
        with pytest.raises(SchemaError, match="name"):
            validate({}, schema)

    def test_wrong_type_raises(self):
        with pytest.raises(SchemaError):
            validate("not a number", {"type": "integer"})

    def test_nested_validation(self):
        schema = {
            "type": "object",
            "properties": {"score": {"type": "integer"}},
        }
        with pytest.raises(SchemaError):
            validate({"score": "high"}, schema)
