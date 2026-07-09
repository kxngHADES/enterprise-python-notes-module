"""
AFTER: Flask app designed to run behind Gunicorn + Nginx.

- Stripped down: no static file serving, no SSL handling
- Designed to be run with multiple Gunicorn workers
- Expects Nginx in front for static files, caching, SSL

Usage:
    pip install flask gunicorn

    # Run with 4 workers (internal port only)
    gunicorn -w 4 -b 127.0.0.1:8000 after_gunicorn_app:app

    # Then configure Nginx (see nginx.conf in this directory)
    # to reverse proxy to http://127.0.0.1:8000
"""
from flask import Flask, jsonify
import time

app = Flask(__name__)

@app.route("/")
def home():
    return jsonify({
        "message": "Hello from Gunicorn worker!",
        "status": "ok"
    })

@app.route("/slow")
def slow():
    """Slow endpoint — Nginx can cache this response."""
    time.sleep(2)
    return jsonify({
        "message": "This took 2 seconds. Nginx will cache it.",
        "cached": True
    })

# Note: No static file routes — Nginx handles those directly.
# Note: No SSL termination — Nginx handles HTTPS.
