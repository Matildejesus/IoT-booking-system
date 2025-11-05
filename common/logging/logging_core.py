import functools
import time
import threading
from typing import Callable, Any
from flask import request, has_request_context

from common.utils.datetime_utils import DatetimeUtils
from common.exceptions import DatabaseError

log_lock = threading.Lock()

def _log_decorator_core(usage_or_bookings: str, log_func: Callable, user_id_extractor: Callable) -> Callable:
    """
    Common decorator core used by log_call_local and log_call_remote.
    Specific user input values are not logged so as to avoid security vulnerabilities.
    Function names, argument class types, dates, times, routes, user IDs and IP addresses are logged instead.
    Indentation via tabs is used within the created string to nest info for readability. 

    'Usage' is defined as anything done by a logged in user which is not covered by 'Bookings'.
    'Bookings' is defined as anything that creates, updates or deletes records on the bookings database table. 
    """

    def decorator(func: Callable) -> Callable:
        if isinstance(func, staticmethod):
            return staticmethod(decorator(func.__func__))
        if isinstance(func, classmethod):
            return classmethod(decorator(func.__func__))

        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            start = time.time()
            log_line = str(DatetimeUtils.now_melb())
            serialised_args = [type(a) for a in args]
            serialised_kwargs = {k: type(v) for k, v in kwargs.items()}

            parts = []
            if serialised_args:
                parts.append(f"args={serialised_args}")
            if serialised_kwargs:
                parts.append(f"kwargs={serialised_kwargs}")
            if has_request_context():
                parts.append(f"request={request.method} {request.path}")
                parts.append(f"from {request.remote_addr}")

            log_line += f"\n\tEntering {func.__name__}" + "".join(f"\n\t\t{p}" for p in parts)

            try:
                result = func(*args, **kwargs)
                elapsed = (time.time() - start) * 1000
                log_line += f"\n\tExiting {func.__name__}"
                if result:
                    log_line += f" ->\n\t\t{type(result)}"
                log_line += f"\n\t({elapsed:.2f}ms)\n\n"

                with log_lock:
                    log_func(
                        user_id_extractor(),
                        usage_or_bookings,
                        log_line
                    )

                return result
            except Exception as e:
                log_line += f"\n\tError in {func.__name__}: {e}\n\n"
                with log_lock:
                    try:
                        log_func(
                            user_id_extractor(),
                            usage_or_bookings,
                            log_line
                        )
                    except DatabaseError:
                        print("Database error trying to log result")
                raise
        return wrapper
    return decorator
