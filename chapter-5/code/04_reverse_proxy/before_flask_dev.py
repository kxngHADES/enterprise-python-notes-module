"""
BEFORE: Flask development server (NOT production-ready).

- Single-threaded by default
- Serves everything itself (static files, dynamic content)
- No caching, no connection queueing
- Visible directly on the network

Usage:
    pip install flask
    python before_flask_dev.py

Then visit http://localhost:5000
"""
from flask import Flask, send_file
import os
import time

app = Flask(__name__)

@app.route("/")
def home():
    return "<h1>Home Page</h1><p>This is served by Flask's dev server.</p>"

@app.route("/slow")
def slow():
    """Simulate a slow endpoint (no caching)."""
    time.sleep(2)
    return "<h1>Slow Response</h1><p>This took 2 seconds to generate.</p>"

@app.route("/static/<path:path>")
def serve_static(path):
    """Flask serves static files itself — slow and wasteful."""
    static_dir = os.path.join(os.path.dirname(__file__), "static")
    return send_file(os.path.join(static_dir, path))


if __name__ == "__main__":
    print("WARNING: Flask dev server — do not use in production!")
    print("Single-threaded, no caching, serves everything itself.")
    app.run(host="0.0.0.0", port=5000, debug=True)
