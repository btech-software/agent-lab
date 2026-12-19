from contextlib import contextmanager
from contextvars import ContextVar
from typing import Iterator, Optional

_current_stream_id: ContextVar[Optional[str]] = ContextVar(
    "current_stream_id", default=None
)


def current_stream_id() -> Optional[str]:
    return _current_stream_id.get()


@contextmanager
def bind_stream_id(stream_id: str) -> Iterator[None]:
    token = _current_stream_id.set(stream_id)
    try:
        yield
    finally:
        _current_stream_id.reset(token)
