# pytest-benchmark — Writing Performance Benchmarks

## Files

| File | Purpose |
|---|---|
| `sort_algorithms.py` | Bubble sort and built-in sort implementations |
| `test_sort_benchmark.py` | Benchmark tests comparing algorithm performance |

## How to run

```bash
pip install pytest pytest-benchmark

# Run all benchmarks
pytest test_sort_benchmark.py -v

# Run only sort benchmarks (not hash benchmarks)
pytest test_sort_benchmark.py -k "sort" -v

# Run pedantic benchmark only
pytest test_sort_benchmark.py -k "pedantic" -v
```

## What to observe

**Benchmark output** includes:
- Min / Max / Mean / Median time per call
- StdDev (how consistent the timing is)
- OPS (Operations Per Second)
- Rounds and Iterations

Expected results:
- Bubble sort (O(n²)) is ~100x slower than built-in sort (O(n log n))
- Hash algorithms: MD5 > SHA1 > SHA256 > BLAKE2b (from fastest to slowest)
- `benchmark.pedantic()` produces more stable results by running more iterations

## pytest-benchmark fixtures

| Fixture | Purpose |
|---|---|
| `benchmark(func, *args)` | Run `func(*args)` multiple times, report stats |
| `benchmark.pedantic(func, args=(), iterations=, rounds=)` | Custom iterations and rounds for stable results |

## Key takeaway

Benchmarks make performance differences measurable. Always assert
correctness inside the benchmark test so you catch both regressions
AND wrong results.
