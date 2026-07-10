# 08 — Live Logging Performance Data

Demonstrates collecting live request timing data in a Flask app
using `before_request` and `teardown_request` hooks.

## Files

| File | What It Shows |
|---|---|
| `app.py` | Flask app with per-request timing logs |

## Usage

```bash
# Activate venv
python -m venv venv
source venv/bin/activate    # Linux/macOS
venv\Scripts\activate       # Windows

# Install Flask
pip install flask

# Run the app
python app.py

# In another terminal, hit the endpoints:
curl http://127.0.0.1:5000/
curl http://127.0.0.1:5000/slow

# Check the server terminal for timing logs
```
