from functools import wraps
import time

def make_multiplier(factor: int):
    def multiply(x:int)->int:
        return x*factor
    return multiply


def log_xall(fn):
    @wraps(fn)
    def wrapper(*args,**kwargs):
        print(f"[LOG] calling {fn.__name__} with args={args}, kwargs={kwargs}")
        return fn(*args,**kwargs)
    return wrapper


def timed(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        start=time.perf_counter()
        result=fn(*args, **kwargs)
        elapsed=time.perf_counter()- start
        print(f"[TIMED] {fn.__name__} took {elapsed:.6f}s")
        return result
    return wrapper

def retry(max_attempts: int=3):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args,**kwargs):
            for attempt in range(1,max_attempts+1):
                try:
                    return fn(*args, **kwargs)
                except Exception as exc:
                    print(f"[RETRY] Attempt {attempt}/{max_attempts} failed: {exc}")
                    if attempt==max_attempts:
                        raise
        return wrapper
    return decorator


@log_xall
@timed
def add(a,b):
    return a+b

attempts_seen=0
@retry(max_attempts=3)
def flaky_sync():
    global attempts_seen
    attempts_seen += 1
    if attempts_seen < 3:
        raise ConnectionError("Central server unreachable")
    return "Synced OK"


if __name__ == "__main__":
    times3 = make_multiplier(3)
    print("Closure times3(7):", times3(7))
    print("Add result:", add(10, 20))
    print("Flaky sync:", flaky_sync())