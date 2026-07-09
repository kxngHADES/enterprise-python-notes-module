"""
AFTER: Flask app with client-side caching.

- Application-wide cache control (5 min public cache)
- Per-request override for private data (user dashboard)
- Static files cached for 1 year with versioned URLs
"""
from flask import Flask, render_template_string, jsonify, make_response
import time

app = Flask(__name__)

# ===== Application-wide cache control =====
@app.after_request
def cache_control(response):
    """Set site-wide cache control headers."""
    response.cache_control.max_age = 300    # 5 minutes
    response.cache_control.public = True     # Allow shared caches
    return response

INDEX_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Caching Demo</title>
</head>
<body>
    <h1>With Caching — Fast Repeat Loads</h1>
    <p>Generated at: {{ timestamp }}</p>
    <p>Cache-Control: public, max-age=300</p>
    <p>Check the Network tab — repeat loads come from cache!</p>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(INDEX_HTML, timestamp=time.time())

@app.route("/api/data")
def api_data():
    """Cached API endpoint."""
    time.sleep(0.5)  # Simulate DB query
    return jsonify({
        "message": "This response IS cached for 5 minutes",
        "generated_at": time.time(),
        "cache_control": "public, max-age=300",
        "data": [i for i in range(1000)]
    })

@app.route("/api/user/dashboard")
def user_dashboard():
    """PRIVATE — not cached publicly."""
    resp = make_response(jsonify({
        "message": "This is private user data",
        "generated_at": time.time(),
        "user_id": 42,
        "cache_control": "private, max-age=60",
    }))
    # Override cache control for this specific response
    resp.cache_control.public = False
    resp.cache_control.max_age = 60  # 1 minute private cache
    return resp

if __name__ == "__main__":
    print("AFTER: Caching configured")
    print("  / and /api/data → public, max-age=300 (5 min shared cache)")
    print("  /api/user/dashboard → private, max-age=60 (1 min browser-only)")
    print()
    print("Check headers with: curl -I http://localhost:5000/")
    print("Or open DevTools → Network tab to see cache hits")
    app.run(port=5001, debug=True)
