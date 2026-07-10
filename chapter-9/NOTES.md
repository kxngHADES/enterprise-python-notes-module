# Profiling Applications for Performance

## [Behind the scenes of performance bottlenecks](Behind_the_Scenes_of_Performance_Bottlenecks.md)

- Performance is measured by **time to complete a task** and **resources consumed**
- Production workloads often differ drastically from design-phase assumptions
- Data grows over time; environment side-effects impact execution
- Some workloads remain efficient while others degrade → need identification and optimization

### [Looking at the causes of performance bottlenecks](Behind_the_Scenes_of_Performance_Bottlenecks.md#looking-at-the-causes-of-performance-bottlenecks)

- **Not enough hardware resources:** CPU/memory/IO contention from incorrect capacity planning or unplanned user surges
- **Incorrect design choices:** Repeated object allocation where a single shared object would suffice — stresses GC and causes delays
- **Inefficient algorithms:** O(n²) vs O(n log n) matters at scale; poor algorithm choice on large datasets
- **Memory leaks:** Dead objects held by unexpected references (circular refs, global caches, closures) — gradual memory exhaustion


## [Probing an application for performance issues](Probing_an_Application_for_Performance_Issues.md)

### [Writing performance benchmarks](Probing_an_Application_for_Performance_Issues.md#writing-performance-benchmarks)

- **Benchmark tests** evaluate performance by executing code for multiple iterations and averaging the time
- Use `pytest-benchmark` library: `pip install pytest-benchmark`
- Integrates seamlessly with pytest — adds a `benchmark` fixture

#### [Writing our first benchmark](Probing_an_Application_for_Performance_Issues.md#writing-our-first-benchmark)

```python
def test_my_func(benchmark):
    result = benchmark(my_func)
    assert result is not None
```

- `benchmark` fixture runs the function many times and reports **min, max, mean, median, stddev, OPS**
- Fine-tune with `benchmark.pedantic(my_func, iterations=1000, rounds=5)`

#### [Writing an API benchmark](Probing_an_Application_for_Performance_Issues.md#writing-an-api-benchmark)

```python
def test_index_benchmark(test_client, benchmark):
    resp = benchmark(test_client.get, "/")
    assert resp.status_code == 200
```

- Mix benchmark + assertion in one test — pytest-benchmark measures the call, `assert` validates correctness
- Use same `test_client` fixture from functional tests

### [Doing component-level performance analysis](Probing_an_Application_for_Performance_Issues.md#doing-component-level-performance-analysis)

#### [Measuring slow operations with timeit](Probing_an_Application_for_Performance_Issues.md#measuring-slow-operations-with-timeit)

- `timeit.timeit("func()", setup="from __main__ import func")` — runs `func()` many times, returns total seconds
- Best for micro-benchmarks of small code snippets
- Can also use `%timeit` in IPython/Jupyter

#### [Profiling with cProfile](Probing_an_Application_for_Performance_Issues.md#profiling-with-cprofile)

- Built-in: `python -m cProfile my_script.py`
- Reports **ncalls, tottime, percall, cumtime** for every function call
- `tottime` = total time spent *in* the function (excluding sub-calls)
- `cumtime` = total time spent *in* the function *and* its sub-calls
- Great for finding which function is the actual bottleneck

#### [Profiling for memory usage with memory_profiler](Probing_an_Application_for_Performance_Issues.md#profiling-for-memory-usage-with-memory_profiler)

- Third-party: `pip install memory_profiler`
- `@profile` decorator shows **per-line memory usage** (Mem usage, Increment)
- Helps find memory leaks and unexpected memory growth
- Can also run: `python -m memory_profiler my_script.py`

### [Collecting live performance data](Probing_an_Application_for_Performance_Issues.md#collecting-live-performance-data)

#### [Logging performance metrics](Probing_an_Application_for_Performance_Issues.md#logging-performance-metrics)

- Use Flask `before_request` + `teardown_request` to log request duration
- Store start time in `g.start_time`; log on teardown
- Enables analyzing historical performance trends from log files

## [Avoiding performance bottlenecks](Avoiding_Performance_Bottlenecks.md)

- **Correct design patterns** — singleton for logging, flyweight for repeated objects, etc.
- **Clean up objects** — remove unused entries from lists/dicts/caches
- **Use native libraries** — C extensions (NumPy, `json` with C backend) are faster than pure Python
- **Monitor Garbage Collector** — `gc.get_stats()`, `gc.set_threshold()` for high-allocation apps