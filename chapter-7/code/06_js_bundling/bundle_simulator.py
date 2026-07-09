"""
Simulate the performance difference between:
- Multiple separate script files (6 HTTP requests)
- Single bundled file (1 HTTP request)

Shows the impact of network latency on page load time.
"""
import time

# Simulated conditions
LATENCY_PER_REQUEST = 0.15  # 150ms per request (DNS + TCP + TLS + round trip)
BANDWIDTH = 1024 * 100      # 100 KB/s download speed

SCRIPTS = [
    ("jquery.js", 87),
    ("image-loader.js", 12),
    ("slideshow.js", 25),
    ("input-validator.js", 8),
    ("analytics.js", 15),
    ("chat.js", 60),
]

def simulate_separate():
    """Simulate loading 6 separate script files."""
    total_time = 0
    print("BEFORE: 6 Separate Script Files")
    print("-" * 50)

    for name, size_kb in SCRIPTS:
        latency = LATENCY_PER_REQUEST
        download_time = size_kb / BANDWIDTH
        request_time = latency + download_time
        total_time += request_time
        print(f"  {name}: {size_kb}KB → {latency*1000:.0f}ms latency + {download_time*1000:.0f}ms download = {request_time*1000:.0f}ms")

    print(f"\n  Total load time: {total_time*1000:.0f}ms")
    print(f"  Total data: {sum(s[1] for s in SCRIPTS)} KB")
    return total_time

def simulate_bundled():
    """Simulate loading 1 bundled script file."""
    print("\nAFTER: 1 Bundled Script File")
    print("-" * 50)

    total_size_kb = sum(s[1] for s in SCRIPTS)
    latency = LATENCY_PER_REQUEST
    download_time = total_size_kb / BANDWIDTH
    total_time = latency + download_time

    print(f"  bundle.js: {total_size_kb}KB → {latency*1000:.0f}ms latency + {download_time*1000:.0f}ms download = {total_time*1000:.0f}ms")
    print(f"\n  Total load time: {total_time*1000:.0f}ms")
    print(f"  Total data: {total_size_kb} KB (same data, fewer requests)")
    return total_time

if __name__ == "__main__":
    separate_time = simulate_separate()
    bundled_time = simulate_bundled()
    speedup = separate_time / bundled_time

    print(f"\n{'='*50}")
    print(f"Speedup: {speedup:.1f}x faster with bundling!")
    print(f"Saves: {(separate_time - bundled_time)*1000:.0f}ms per page load")
    print(f"{'='*50}")
