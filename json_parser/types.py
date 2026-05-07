from __future__ import annotations

import dataclasses
from typing import Any, TypeVar, get_type_hints

from .exceptions import TypeCastError

T = TypeVar("T")


# --- Read ---

def cast(obj: Any, target_type: type[T]) -> T:
    """파싱 결과를 지정 Python 타입으로 변환. 실패 시 TypeCastError 발생."""
    try:
        if dataclasses.is_dataclass(target_type) and isinstance(obj, dict):
            fields = {f.name for f in dataclasses.fields(target_type)}  # type: ignore[arg-type]
            kwargs = {k: v for k, v in obj.items() if k in fields}
            return target_type(**kwargs)  # type: ignore[return-value]

        if target_type is bool:
            if isinstance(obj, bool):
                return obj  # type: ignore[return-value]
            if isinstance(obj, str):
                if obj.lower() in ("true", "1", "yes"):
                    return True  # type: ignore[return-value]
                if obj.lower() in ("false", "0", "no"):
                    return False  # type: ignore[return-value]
                raise TypeCastError(f"Cannot cast '{obj}' to bool")
            return bool(obj)  # type: ignore[return-value]

        return target_type(obj)  # type: ignore[call-arg,return-value]
    except TypeCastError:
        raise
    except (ValueError, TypeError) as e:
        raise TypeCastError(
            f"Cannot cast {type(obj).__name__} to {target_type.__name__}: {e}"
        ) from e
