from __future__ import annotations

import functools
import time
from typing import Any, Callable, TypeVar, cast

F = TypeVar("F", bound=Callable[..., Any])


def timed(func: F) -> F:
    """Print how long a function takes."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter()
        result = func(*args, **kwargs)
        print(f"{func.__name__} took {time.perf_counter() - start:.4f}s")
        return result
    return cast(F, wrapper)


def retry(max_attempts: int,
          exceptions: tuple[type[BaseException], ...] = (Exception,),
          delay: float = 0.0) -> Callable[[F], F]:
    """Run the function again if it raises one of `exceptions`.

    Waits delay, then 2*delay, ... between attempts. The last attempt is not
    caught, so its error reaches the caller. Any other exception is raised
    straight away.
    """
    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            for attempt in range(1, max_attempts):
                try:
                    return func(*args, **kwargs)
                except exceptions:
                    time.sleep(delay * attempt)
            return func(*args, **kwargs)
        return cast(F, wrapper)
    return decorator