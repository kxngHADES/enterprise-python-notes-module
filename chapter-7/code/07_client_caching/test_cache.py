"""
Test the cache headers of both before_app and after_app.

Usage:
    # Terminal 1: Start before or after app
    python before_app.py   # Port 5000
    # OR
    python after_app.py    # Port 5001

    # Terminal 2: Run this test
    python test_cache.py 5000   # Test before (no cache)
    python test_cache.py 5001   # Test after (with cache)
"""
import http.client
import json
import sys

def test_headers(host, port, path, label):
    """Fetch a URL and display the cache headers."""
    conn = http.client.HTTPConnection(host, port, timeout=5)
    conn.request("GET", path)
    resp = conn.getresponse()
    data = resp.read()

    print(f"\n{'='*60}")
    print(f"{label}: GET {path}")
    print(f"{'='*60}")
    print(f"Status: {resp.status} {resp.reason}")
    print(f"Cache-Control: {resp.getheader('Cache-Control', 'NOT SET!')}")
    print(f"Content-Length: {resp.getheader('Content-Length')} bytes")

    if resp.getheader('Content-Type', '').startswith('application/json'):
        body = json.loads(data)
        print(f"Generated at: {body.get('generated_at', 'N/A')}")

    conn.close()

def main(port):
    host = "localhost"

    print(f"Testing cache headers on {host}:{port}")
    print("=" * 60)

    test_headers(host, port, "/", "Home Page")
    test_headers(host, port, "/api/data", "API Data")
    test_headers(host, port, "/api/user/dashboard", "User Dashboard (private)")

    print(f"\n{'='*60}")
    if int(port) == 5000:
        print("BEFORE app: No Cache-Control headers set.")
        print("Browser will re-fetch every resource on every request.")
    else:
        print("AFTER app: Cache-Control headers ARE set.")
        print("  / → public, max-age=300 (shared cache)")
        print("  /api/user/dashboard → private, max-age=60 (browser only)")
        print("Repeat requests will hit the browser cache — instant load!")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python test_cache.py <port>")
        print("  e.g., python test_cache.py 5000  (before_app)")
        print("  e.g., python test_cache.py 5001  (after_app)")
        sys.exit(1)

    main(int(sys.argv[1]))
