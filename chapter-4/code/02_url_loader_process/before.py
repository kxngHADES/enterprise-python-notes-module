"""
BEFORE: Sequential URL loading — one URL at a time.

Each URL fetch blocks until the previous one completes.
This is wasteful because network I/O is slow — we're just waiting.
"""
import urllib.request
import time

URLS = [
    'http://www.w3c.org',
    'http://www.google.com',
    'http://www.microsoft.com',
    'http://www.wikipedia.org',
]

def fetch_url(url):
    print(f"[{time.strftime('%H:%M:%S')}] Fetching {url}...")
    with urllib.request.urlopen(url, timeout=10) as resp:
        data = resp.read()
    print(f"[{time.strftime('%H:%M:%S')}]   Received {len(data)} bytes from {url}")
    return data

start = time.time()

for url in URLS:
    fetch_url(url)

elapsed = time.time() - start
print(f"\n=== Sequential Total: {elapsed:.2f}s ===")
print(f"Each URL waited for the previous one to finish.")
print(f"Total = sum of all individual fetch times.")
