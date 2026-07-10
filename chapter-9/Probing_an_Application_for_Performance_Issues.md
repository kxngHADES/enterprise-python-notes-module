# Probing an Application for Performance Issues

Performance issues are among the most complex problems to debug. There's no
standard way to measure performance of a specific code path, and the full
application flow must be understood to pinpoint bottlenecks.

We can reduce this hardship by:
1. **Writing benchmark tests** that run alongside unit tests
2. **Making the application report its own performance metrics**

This chapter focuses on the first approach using `pytest-benchmark`.

---

## Writing Performance Benchmarks

### What is a Benchmark Test?

A **benchmark test** evaluates the performance of a specific piece of code by
executing it for multiple iterations and averaging the time required.

| Metric | Meaning |
|---|---|
| **Min / Max** | Fastest / slowest single execution |
| **Mean** | Average time across all runs |
| **Median** | Middle value (less affected by outliers) |
| **StdDev** | How much times vary from the mean |
| **OPS** | Operations Per Second (1 / Mean) |
| **Rounds** | Number of times the test was run |
| **Iterations** | Number of calls per round |

### Setting Up pytest-benchmark

```bash
pip install pytest-benchmark
```

Once installed, pytest automatically discovers the `benchmark` fixture — no
additional configuration needed.

### Writing Our First Benchmark

#### The Code to Benchmark

```python
# sort_benchmark.py
import random

def bubble_sort(arr: list) -> list:
    """Inefficient O(n²) sort — used to demonstrate benchmarking."""
    n = len(arr)
    a = arr.copy()
    for i in range(n):
        for j in range(0, n - i - 1):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
    return a

def builtin_sort(arr: list) -> list:
    """Efficient O(n log n) sort."""
    return sorted(arr)

def prepare_data(size: int = 1000) -> list:
    """Generate a shuffled list of integers."""
    data = list(range(size))
    random.shuffle(data)
    return data
```

#### The Benchmark Test

```python
# test_sort_benchmark.py
from sort_benchmark import bubble_sort, builtin_sort, prepare_data


def test_bubble_sort(benchmark):
    """Benchmark bubble sort on 1000 items."""
    data = prepare_data(1000)
    result = benchmark(bubble_sort, data)
    assert result == list(range(1000))  # Verify correctness


def test_builtin_sort(benchmark):
    """Benchmark built-in sort on 1000 items."""
    data = prepare_data(1000)
    result = benchmark(builtin_sort, data)
    assert result == list(range(1000))  # Verify correctness
```

#### Running

```bash
pytest test_sort_benchmark.py -v
```

#### Output (simplified)

```
test_sort_benchmark.py::test_bubble_sort PASSED
test_sort_benchmark.py::test_builtin_sort PASSED

--------------------------------------------------- benchmark: 2 tests --------------------------------------------------
Name (time in ms)          Min      Max     Mean   StdDev   Median    OPS   Rounds  Iterations
-----------------------------------------------------------------------------------------------------------------------
test_bubble_sort       12.3456  15.6789  13.4567  0.8912  13.2123  74.31      10       1
test_builtin_sort       0.1234   0.1567   0.1345  0.0089   0.1321  7434.9     50       1
-----------------------------------------------------------------------------------------------------------------------
```

**Key observation:** Built-in sort is ~100x faster than bubble sort on 1000 items.
The benchmark makes this difference immediately visible.

### Using benchmark.pedantic()

For more control, use `benchmark.pedantic()`:

```python
def test_with_pedantic(benchmark):
    """Run 500 iterations, 10 rounds — more stable results."""
    data = prepare_data(1000)
    result = benchmark.pedantic(
        builtin_sort,
        args=(data,),
        iterations=500,   # Calls per round
        rounds=10,         # Number of rounds
    )
    assert result == list(range(1000))
```

| Parameter | Purpose |
|---|---|
| `iterations` | Number of times to call the function per round |
| `rounds` | Number of times to repeat the measurement |
| `warmup` | Whether to run warmup iterations before measuring |

### Benchmarking Different Algorithms Side by Side

```python
import pytest
import hashlib

@pytest.mark.parametrize('hash_func,data', [
    (hashlib.md5, b'hello' * 1000),
    (hashlib.sha1, b'hello' * 1000),
    (hashlib.sha256, b'hello' * 1000),
    (hashlib.blake2b, b'hello' * 1000),
])
def test_hash_speed(benchmark, hash_func, data):
    """Benchmark different hash algorithms."""
    result = benchmark(hash_func, data)
    assert result is not None
```

This produces a comparison table showing which hash algorithm is fastest
for the given input size.

---

## Writing an API Benchmark

We can combine the Flask `test_client` fixture from Chapter 8 with the
`benchmark` fixture to measure API endpoint performance.

### Fixture Setup

```python
# tests/conftest.py
import os
import sys
import tempfile
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import app as bugzot


@pytest.fixture(scope='module')
def test_client():
    """Module-scoped Flask test client with temp database."""
    db_fd, db_path = tempfile.mkstemp(suffix='.db')

    bugzot.app.config['TESTING'] = True
    bugzot.app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
    bugzot.app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    client = bugzot.app.test_client()

    with bugzot.app.app_context():
        bugzot.db.create_all()

    yield client

    with bugzot.app.app_context():
        bugzot.db.drop_all()
    os.close(db_fd)
    if os.path.exists(db_path):
        os.unlink(db_path)
```

### Benchmark Test

```python
# tests/test_index_benchmark.py
def test_index_benchmark(test_client, benchmark):
    """Benchmark the index API endpoint."""
    resp = benchmark(test_client.get, "/")
    assert resp.status_code == 200
```

**Important:** We pass `test_client.get` (the method) and `"/"` (the argument)
separately. `benchmark` calls `test_client.get("/")` repeatedly and measures
each call.

### Running

```bash
pytest tests/test_index_benchmark.py -v
```

#### Output

```
------------------------------------------------ benchmark: 1 tests ------------------------------------------------
Name (time in ms)             Min     Max    Mean  StdDev  Median    OPS  Rounds  Iterations
-------------------------------------------------------------------------------------------------------------------
test_index_benchmark       1.2345  2.3456  1.5678  0.1234  1.5432  637.8      50       1
-------------------------------------------------------------------------------------------------------------------
```

### Mixing Assertions with Benchmarks

One of pytest-benchmark's strengths: **you can assert correctness AND
measure performance in a single test**:

```python
def test_create_user_benchmark(test_client, benchmark):
    """Benchmark user creation while validating response."""
    def _create():
        return test_client.post('/users', json={
            'username': 'bench_user',
            'email': 'bench@test.com',
        })

    resp = benchmark(_create)
    assert resp.status_code == 201
    data = resp.get_json()
    assert data['username'] == 'bench_user'
```

---

## Best Practices for Benchmarks

| Practice | Reason |
|---|---|
| **Use `pedantic` for noisy functions** | More iterations = more stable measurements |
| **Warm up the system first** | Cold caches, JIT compilation skew first results |
| **Compare alternatives, not absolutes** | "A is 2x faster than B" is more useful than "A takes 1.2ms" |
| **Run benchmarks in isolation** | Other processes on the same machine add noise |
| **Track benchmarks over time** | CI can flag performance regressions in new commits |
| **Always assert correctness** | A fast function that returns wrong results is useless |

---

## Summary

| Tool | Purpose |
|---|---|
| `pytest-benchmark` | Adds a `benchmark` fixture to pytest for measuring execution time |
| `benchmark(func, *args)` | Runs `func(*args)` multiple times, reports stats |
| `benchmark.pedantic(func, iterations=, rounds=)` | Fine-tuned benchmarking with custom iterations/rounds |
| `benchmark(test_client.get, "/")` | Benchmark Flask API endpoints using the test client |
| **Assert + benchmark** | Validate correctness AND measure performance in one test |

- Benchmarks help catch performance regressions early
- pytest-benchmark integrates seamlessly with existing pytest test suites
- Run benchmarks alongside unit tests in CI to flag regressions automatically
- Runnable examples are in the `code/` directory

---

## Doing Component-Level Performance Analysis

Benchmarks tell you *which* function is slow. Component-level profiling
tells you *why* — down to individual lines, call counts, and memory usage.

---

### Measuring Slow Operations with timeit

Python's built-in `timeit` module runs a small snippet many times and
reports the total time. It's ideal for **micro-benchmarks** comparing
two approaches.

#### Basic Usage

```python
import timeit

def calc_sum():
    total = 0
    for i in range(100):
        total += i
    return total

if __name__ == '__main__':
    setup = "from __main__ import calc_sum"
    result = timeit.timeit("calc_sum()", setup=setup)
    print(f"Total time: {result} seconds")
    # Output: Total time: ~7.25 seconds (1000000 runs by default)
```

`timeit.timeit()` runs the code **1,000,000 times** by default and returns
the total elapsed time. To change the count:

```python
# Run only 10000 times
result = timeit.timeit("calc_sum()", setup=setup, number=10000)
```

#### Comparing Multiple Approaches

```python
import timeit

def approach_a():
    return [i * 2 for i in range(1000)]

def approach_b():
    result = []
    for i in range(1000):
        result.append(i * 2)
    return result

setup = "from __main__ import approach_a, approach_b"
t_a = timeit.timeit("approach_a()", setup=setup, number=100000)
t_b = timeit.timeit("approach_b()", setup=setup, number=100000)
print(f"List comprehension: {t_a:.3f}s")
print(f"For loop:          {t_b:.3f}s")
print(f"Speedup:           {t_b/t_a:.1f}x")
```

#### Custom Timing Decorator

Writing `timeit` setup strings for every function is tedious. Instead,
create a reusable decorator:

```python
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

result = slow_function()
# Output: slow_function took 0.483921s to execute
```

#### Using timeit from IPython/Jupyter

```python
# In a notebook cell:
%timeit [i * 2 for i in range(1000)]
```

---

### Profiling with cProfile

While `timeit` measures total execution, **cProfile** shows you *where*
the time is spent — broken down by every function call.

#### Basic Usage

```bash
python -m cProfile my_script.py
```

#### Profile Output Columns

| Column | Meaning |
|---|---|
| `ncalls` | Number of calls to this function |
| `tottime` | Total time spent *in* this function (excluding sub-calls) |
| `percall` (first) | `tottime` / `ncalls` |
| `cumtime` | Total time spent *in* this function **and** all sub-calls |
| `percall` (second) | `cumtime` / `ncalls` |
| `filename:lineno(function)` | Location of the function |

#### Example

```python
import hashlib

def encrypt_password(password: str, salt: bytes) -> str:
    return hashlib.pbkdf2_hmac(
        'sha256', password.encode('utf-8'), salt, 100000
    ).hex()

if __name__ == '__main__':
    salt = b'\x00' * 8
    for _ in range(100):
        encrypt_password("test_password", salt)
```

```bash
python -m cProfile encrypt_demo.py
```

Output:
```
ncalls  tottime  percall  cumtime  percall  filename:lineno(function)
   100    1.523    0.015    1.523    0.015  {built-in method _hashlib.pbkdf2_hmac}
   100    0.000    0.000    0.000    0.000  {method 'encode' of 'str' objects}
     1    0.000    0.000    1.523    1.523  encrypt_demo.py:4(encrypt_password)
```

**Key insight:** `pbkdf2_hmac` accounts for virtually all the time
(1.523s of 1.523s total). The `encode` call is negligible. This tells
us that optimizing the loop or the string encoding won't help — the
bottleneck is the hash function itself.

#### Sorting the Output

```bash
# Sort by cumulative time (most expensive first)
python -m cProfile -s cumulative my_script.py

# Sort by total time in function
python -m cProfile -s time my_script.py

# Limit to top N lines
python -m cProfile -s time my_script.py | head -20
```

#### Profiling Specific Functions

```python
import cProfile, pstats

def run_all():
    for i in range(100):
        encrypt_password(f"password_{i}", b'\x00' * 8)

profiler = cProfile.Profile()
profiler.enable()
run_all()
profiler.disable()

stats = pstats.Stats(profiler)
stats.sort_stats('cumtime')
stats.print_stats(10)  # Top 10
```

---

### Profiling for Memory Usage with memory_profiler

cProfile tells you about time, but not about memory. **memory_profiler**
tracks per-line memory consumption to find leaks and unexpected allocations.

#### Installation

```bash
pip install memory_profiler
```

#### Basic Usage

```python
from memory_profiler import profile

@profile
def calc_sum():
    total = 0
    for i in range(100):
        total += i
    print(total)

if __name__ == '__main__':
    calc_sum()
```

#### Output

```
Line #    Mem usage    Increment   Line Contents
================================================
     3     11.6 MiB     11.6 MiB   @profile
     4                                 def calc_sum():
     5     11.6 MiB      0.0 MiB       total = 0
     6     11.6 MiB      0.0 MiB       for i in range(100):
     7     11.6 MiB      0.0 MiB           total += i
     8     11.7 MiB      0.1 MiB       say_hello()
     9     11.7 MiB      0.0 MiB       print(total)
```

| Column | Meaning |
|---|---|
| `Mem usage` | Memory used after executing this line |
| `Increment` | Change in memory caused by this line |
| `Line Contents` | The source code |

#### Finding Memory Leaks

```python
@profile
def leaky_function():
    """Creates objects but holds references — memory grows."""
    cache = []
    for i in range(10000):
        cache.append({"id": i, "data": "x" * 1000})
    return cache

@profile
def clean_function():
    """Processes items without accumulating references."""
    for i in range(10000):
        item = {"id": i, "data": "x" * 1000}
        process(item)
```

The `@profile` output will clearly show `leaky_function` consuming
~100MB while `clean_function` stays flat.

#### Running Without Modifying Code

```bash
python -m memory_profiler my_script.py
```

---

### Collecting Live Performance Data

Profiling tools are great for development. In production, you need
**continuous monitoring** of request times to catch regressions.

#### Logging Performance Metrics

The simplest approach: log the execution time of every HTTP request
using Flask's `before_request` and `teardown_request` hooks.

```python
import time
import logging
from flask import Flask, g, request

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

@app.before_request
def before_request_handler():
    """Store the start time before each request."""
    g.start_time = time.time()

@app.teardown_request
def teardown_request_handler(exception=None):
    """Log the execution time after each request."""
    if hasattr(g, 'start_time'):
        execution_time = time.time() - g.start_time
        app.logger.info(
            f"Request URL: {request.url} took {execution_time:.4f}s"
        )

@app.route('/')
def index():
    return {"message": "Welcome!"}

@app.route('/slow')
def slow():
    import time as t
    t.sleep(0.5)
    return {"message": "Done slowly"}
```

#### Output

```
INFO in app: Request URL: http://127.0.0.1:5000/ took 0.0021s
INFO in app: Request URL: http://127.0.0.1:5000/slow took 0.5018s
```

#### Analyzing Logs

Collect logs into a central system (ELK, Datadog, etc.) to:
- Find the **slowest endpoints** (p99 latency)
- Track **performance trends** over time
- Alert when an endpoint's latency **doubles** compared to baseline

---
