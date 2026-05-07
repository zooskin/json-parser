from __future__ import annotations

import dataclasses

import pytest

from json_parser import cast
from json_parser.exceptions import TypeCastError


@dataclasses.dataclass
class User:
    name: str
    age: int


class TestCast:
    def test_cast_to_int(self):
        assert cast("42", int) == 42

    def test_cast_to_float(self):
        assert cast("3.14", float) == pytest.approx(3.14)

    def test_cast_to_bool(self):
        assert cast("true", bool) is True
        assert cast("false", bool) is False

    def test_cast_to_dataclass(self):
        result = cast({"name": "Alice", "age": 30}, User)
        assert result.name == "Alice"
        assert result.age == 30

    def test_incompatible_type_raises(self):
        with pytest.raises(TypeCastError):
            cast("not-a-number", int)
