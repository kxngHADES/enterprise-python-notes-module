"""
BEFORE: Sequential URL fetching — one at a time.

Each request blocks until the previous one completes.
Total time = sum of all individual fetch times.
"""
import time
import urllib.request

URLS = [
    "http://www.w3c.org",
    "http://www.google.com",
    "http://www.microsoft.com",
    "http://www.wikipedia.org",
]

def fetch_url(url: str) -> str:
    print(f"[{time.strftime('%H:%M:%S')}] Fetching {url}...")
    with urllib.request.urlopen(url, timeout=10) as resp:
        data = resp.read()
    print(f"[{time.strftime('%H:%M:%S')}]   Got {len(data)} bytes")
    return data

def sequential():
    start = time.time()
    for url in URLS:
        fetch_url(url)
    elapsed = time.time() - start
    print(f"\n=== Sequential Total: {elapsed:.2f}s ===")

if __name__ == "__main__":
    sequential()
