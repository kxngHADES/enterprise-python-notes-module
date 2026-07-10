import time
from functools import wraps

def time_profile(func):
    """Decorator: prints execution time of the decorated function."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        value = func(*args, **kwargs)
        end = time.perf_counter()
        total = end - start
        print(f"{func.__name__} took {total:.6f}s to execute")
        return value
    return wrapper

@time_profile
def slow_function():
    total = 0
    for i in range(10_000_000):
        total += i
    return total

if __name__ == '__main__':
    result = slow_function()
    print(f"Result: {result}")
