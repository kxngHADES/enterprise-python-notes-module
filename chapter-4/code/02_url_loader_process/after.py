"""
AFTER: Parallel URL loading — all URLs at once using multiprocessing.

Each URL fetch runs in its own OS process. The GIL does not block because
urllib I/O releases the GIL, and with processes there's no GIL contention.
"""
from multiprocessing import Process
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

if __name__ == '__main__':
    start = time.time()

    processes = []
    for url in URLS:
        p = Process(target=fetch_url, args=(url,))
        processes.append(p)
        p.start()
        print(f"  Spawned process for {url}")

    for p in processes:
        p.join()

    elapsed = time.time() - start
    print(f"\n=== Parallel Total: {elapsed:.2f}s ===")
    print(f"All URLs fetched concurrently across separate processes.")
    print(f"Total time ≈ time of the slowest fetch, not the sum.")
