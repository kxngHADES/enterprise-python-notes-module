"""
Benchmark: Compare direct Flask dev server vs Nginx reverse proxy.

Measures requests per second and latency for:
1. Flask dev server (if running on port 5000)
2. Gunicorn + Nginx (if running on port 80, with Nginx config)

Usage:
    # Terminal 1: Start Flask dev server
    python before_flask_dev.py

    # Terminal 2 (optional): Start Gunicorn + Nginx setup

    # Terminal 3: Run this benchmark
    python benchmark.py
"""
import urllib.request
import time
import sys

NUM_REQUESTS = 50
URLS = {
    "Flask Dev Server (direct)": "http://localhost:5000/",
    "Nginx Reverse Proxy": "http://localhost/",   # If Nginx is configured
}

def benchmark(label: str, url: str) -> dict:
    """Run a benchmark against the given URL."""
    times = []
    successes = 0
    failures = 0

    for i in range(NUM_REQUESTS):
        start = time.time()
        try:
            with urllib.request.urlopen(url, timeout=5) as resp:
                data = resp.read()
            elapsed = time.time() - start
            times.append(elapsed)
            successes += 1
        except Exception as e:
            failures += 1
            print(f"  Request {i} failed: {e}")

    if not times:
        return {"error": "All requests failed", "label": label}

    avg_time = sum(times) / len(times)
    max_time = max(times)
    min_time = min(times)
    throughput = successes / sum(times)

    print(f"\n{'='*50}")
    print(f"{label}")
    print(f"{'='*50}")
    print(f"Requests: {successes}/{NUM_REQUESTS} succeeded")
    print(f"Avg latency: {avg_time*1000:.1f} ms")
    print(f"Min latency: {min_time*1000:.1f} ms")
    print(f"Max latency: {max_time*1000:.1f} ms")
    print(f"Throughput: {throughput:.1f} req/s")

    return {
        "label": label,
        "avg_ms": avg_time * 1000,
        "throughput": throughput,
    }


if __name__ == "__main__":
    print("BENCHMARK: Flask Dev Server vs Nginx Reverse Proxy")
    print("=" * 50)
    print(f"Running {NUM_REQUESTS} requests against each...")

    results = []
    for label, url in URLS.items():
        try:
            result = benchmark(label, url)
            results.append(result)
        except Exception as e:
            print(f"\n  Could not benchmark {label}: {e}")
            print(f"  Make sure the server is running on the expected port.")

    if len(results) == 2:
        r1, r2 = results
        ratio = r2["throughput"] / r1["throughput"] if r1["throughput"] > 0 else 0
        print(f"\n{'='*50}")
        print(f"Speedup: {ratio:.1f}x with reverse proxy")
        print(f"{'='*50}")
