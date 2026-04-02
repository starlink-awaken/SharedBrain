from collections.abc import Callable
from typing import Any, TypeVar

from nucleus.Z_Spore.interfaces.trace_context import TraceContext as TraceContext
from nucleus.Z_Spore.interfaces.trace_context import TraceSpan as TraceSpan
from nucleus.Z_Spore.interfaces.trace_context import clear_trace as clear_trace
from nucleus.Z_Spore.interfaces.trace_context import get_current_trace as get_current_trace
from nucleus.Z_Spore.interfaces.trace_context import start_trace as start_trace

F = TypeVar("F", bound=Callable[..., Any])

def traced(_func: Callable[..., Any] | None = None, *, domain: str = "") -> Any: ...
