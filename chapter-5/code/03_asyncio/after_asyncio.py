"""
AFTER: Async URL fetching — all at once using asyncio + aiohttp.

All requests run concurrently on a single thread. The event loop
switches between tasks when they await I/O.

Requires: pip install aiohttp
"""
import asyncio
import time

URLS = [
    "http://www.w3c.org",
    "http://www.google.com",
    "http://www.microsoft.com",
    "http://www.wikipedia.org",
]

async def fetch_url(session, url: str) -> str:
    print(f"[{time.strftime('%H:%M:%S')}] Fetching {url}...")
    async with session.get(url, timeout=10) as resp:
        data = await resp.text()
    print(f"[{time.strftime('%H:%M:%S')}]   Got {len(data)} bytes")
    return data

async def main():
    import aiohttp
    start = time.time()

    async with aiohttp.ClientSession() as session:
        tasks = [fetch_url(session, url) for url in URLS]
        await asyncio.gather(*tasks)

    elapsed = time.time() - start
    print(f"\n=== Async Total: {elapsed:.2f}s ===")

if __name__ == "__main__":
    asyncio.run(main())
