from collections.abc import Callable
from nucleus.interfaces.trace_context import TraceContext as TraceContext, TraceSpan as TraceSpan, clear_trace as clear_trace, get_current_trace as get_current_trace, start_trace as start_trace
from typing import Any, TypeVar

F = TypeVar('F', bound=Callable[..., Any])

def traced(_func: Callable | None = None, *, domain: str = '') -> Callable: ...
