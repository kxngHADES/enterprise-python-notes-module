# 07 — memory_profiler

Demonstrates per-line memory profiling with `memory_profiler`.

## Files

| File | What It Shows |
|---|---|
| `simple_profile.py` | Basic `@profile` decorator usage |
| `leaky_vs_clean.py` | Comparing a leaky vs clean function |

## Usage

```bash
# Activate venv
python -m venv venv
source venv/bin/activate    # Linux/macOS
venv\Scripts\activate       # Windows

# Install memory_profiler
pip install memory_profiler

# Run examples
python simple_profile.py
python leaky_vs_clean.py
```
