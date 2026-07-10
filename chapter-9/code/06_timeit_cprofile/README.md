# 06 — timeit and cProfile

Demonstrates micro-benchmarking with `timeit` and function-level
profiling with `cProfile`.

## Files

| File | What It Shows |
|---|---|
| `calc_sum.py` | Basic `timeit.timeit()` usage |
| `compare_approaches.py` | Comparing list comprehension vs for loop |
| `time_profile_decorator.py` | Reusable `@time_profile` timing decorator |
| `encrypt_demo.py` | A script to profile with `cProfile` |
| `profile_specific.py` | Programmatic `cProfile` + `pstats` usage |

## Usage

```bash
# Activate venv
python -m venv venv
source venv/bin/activate    # Linux/macOS
venv\Scripts\activate       # Windows

# Run timeit examples
python calc_sum.py
python compare_approaches.py
python time_profile_decorator.py

# Profile with cProfile
python -m cProfile encrypt_demo.py

# Run programmatic profile
python profile_specific.py
```
