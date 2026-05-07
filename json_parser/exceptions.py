from __future__ import annotations


class JsonParserError(Exception):
    pass


class ParseError(JsonParserError):
    def __init__(self, message: str, line: int | None = None, col: int | None = None) -> None:
        self.line = line
        self.col = col
        location = f" (line {line}, col {col})" if line is not None else ""
        super().__init__(f"{message}{location}")


class SchemaError(JsonParserError):
    pass


class PathError(JsonParserError):
    pass


class KeyNotFoundError(JsonParserError):
    def __init__(self, path: str) -> None:
        super().__init__(f"Key not found: '{path}'")
        self.path = path


class TypeCastError(JsonParserError):
    pass
