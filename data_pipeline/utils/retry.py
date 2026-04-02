import time
import functools
from typing import Callable


def retry(max_retries: int = 1, wait_seconds: float = 0):
    def decorator(func: Callable):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            attempts = 0
            last_exc = None
            while attempts < max_retries:
                try:
                    return func(*args, **kwargs)
                except Exception as exc:
                    last_exc = exc
                    attempts += 1
                    wait = wait_seconds * (2 ** (attempts - 1))
                    time.sleep(wait)
            raise last_exc

        return wrapper

    return decorator
