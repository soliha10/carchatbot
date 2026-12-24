import functools
import threading
import time
from collections import OrderedDict

MAX_ENTRIES = 256


def ttl_cache(seconds: float):
    def decorator(fn):
        store: OrderedDict = OrderedDict()
        lock = threading.Lock()

        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            key = (args, tuple(sorted(kwargs.items())))
            now = time.monotonic()
            with lock:
                hit = store.get(key)
                if hit and now - hit[0] < seconds:
                    store.move_to_end(key)
                    return hit[1]
            value = fn(*args, **kwargs)
            with lock:
                store[key] = (now, value)
                store.move_to_end(key)
                while len(store) > MAX_ENTRIES:
                    store.popitem(last=False)
            return value

        wrapper.cache_clear = store.clear
        return wrapper

    return decorator
