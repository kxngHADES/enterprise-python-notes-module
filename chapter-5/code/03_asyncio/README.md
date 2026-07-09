# AsyncIO — Sequential vs Async

## Files

| File | Purpose |
|---|---|
| `before_sequential.py` | Sequential URL fetches — one at a time |
| `after_asyncio.py` | Async URL fetches — all concurrent (requires aiohttp) |
| `async_socket_server.py` | AsyncIO TCP server — single-threaded event loop (port 7000) |
| `client.py` | Test client for the async socket server |
| `stress_test.py` | Stress test — 100 concurrent clients |

## How to run

### URL fetching comparison

```bash
pip install aiohttp  # Only needed for after_asyncio.py

python before_sequential.py   # ~8-12 seconds
python after_asyncio.py        # ~2-3 seconds
```

### AsyncIO socket server

```bash
# Terminal 1:
python async_socket_server.py

# Terminal 2:
python client.py          # Single client
# OR
python stress_test.py     # 100 concurrent clients
```

## What to observe

**before_sequential.py:** Each URL fetch blocks until the previous finishes.
Total = sum of all fetch times.

**after_asyncio.py:** All URL fetches run concurrently on one thread via
the event loop. Total = time of the slowest fetch.

**async_socket_server.py:** A single-threaded event loop handles all clients.
Unlike the thread-per-connection server (02_socket_threadpool), no threads
are spawned — the event loop multiplexes all connections.

## Key takeaway

AsyncIO achieves high concurrency with minimal resources by using cooperative
multitasking. It's ideal for I/O-bound workloads where tasks spend most of
their time waiting.
