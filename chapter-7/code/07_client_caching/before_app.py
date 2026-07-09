"""
BEFORE: Flask app with NO caching.

Every request generates the response from scratch.
No cache headers set — browser re-fetches everything every time.
"""
from flask import Flask, render_template_string, jsonify
import time

app = Flask(__name__)

INDEX_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>No Caching Demo</title>
</head>
<body>
    <h1>No Caching — Every Request is Fresh</h1>
    <p>Generated at: {{ timestamp }}</p>
    <p>Each page load re-fetches everything.</p>
    <p>Check the Network tab in DevTools — no cache headers!</p>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(INDEX_HTML, timestamp=time.time())

@app.route("/api/data")
def api_data():
    """Simulate a slow API endpoint."""
    time.sleep(0.5)  # Simulate DB query
    return jsonify({
        "message": "This response has NO caching",
        "generated_at": time.time(),
        "data": [i for i in range(1000)]
    })

if __name__ == "__main__":
    print("BEFORE: No caching configured")
    print("Every request = fresh data, full response, no cache headers")
    print("Run: python before_app.py")
    app.run(port=5000, debug=True)
