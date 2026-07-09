# Asynchronous Programming with AsyncIO

## Overview — Why AsyncIO?

Threads and processes increase concurrency but come with costs:

| Cost | Threads | Processes | AsyncIO |
|---|---|---|---|
| Memory per unit | ~8 MB stack | ~50 MB interpreter | ~few KB coroutine |
| Context switching | OS-driven (expensive) | OS-driven (very expensive) | Cooperative (cheap) |
| Lock complexity | Shared state needs locks | IPC needed | No shared state |
| Max concurrency | ~thousands | ~hundreds | ~hundreds of thousands |

AsyncIO solves these problems with **cooperative multitasking** on a single thread:
a task runs until it hits an `await` point (typically I/O), then voluntarily yields
control back to the event loop. No OS context switches, no locks, no thread stacks.

```
Thread model:
  ┌────Thread A────┐    ┌────Thread B────┐
  │  Process data  │    │  Process data  │
  │  I/O wait ◄────┼────┤  I/O wait      │  ← OS forces context switch
  │  Process data  │    │  Process data  │
  └────────────────┘    └────────────────┘

AsyncIO model:
  ┌───── Single Thread ────────────────────┐
  │  Task 1 runs → await → Task 2 runs     │
  │  → await → Task 1 resumes → await →    │  ← Cooperative yield
  │  Task 3 runs → Task 2 resumes ...      │     at await points
  └────────────────────────────────────────┘
```

---

## AsyncIO Terminology

### Event Loop

The **event loop** is the central coordinator. It maintains a queue of tasks
and runs them one at a time. When a task hits an `await`, the event loop
pauses it, checks which other tasks are ready to run, and switches to one.

```python
import asyncio

# Get the platform-optimal event loop
loop = asyncio.get_event_loop()

# Modern Python (3.10+) — use asyncio.run() instead
# asyncio.run(main())  # Creates loop, runs, and closes automatically
```

### Coroutines

A **coroutine** is a function defined with `async def`. When called, it returns
a coroutine object — **nothing executes until it's awaited or scheduled**.

```python
async def fetch_url(url: str) -> str:
    """This is a coroutine — it can be suspended and resumed."""
    # ... fetching logic ...
    return html_content

# Calling a coroutine does NOT execute it:
coro = fetch_url("http://example.com")  # Returns coroutine object, not the result

# To execute, you must await it (inside another coroutine) or schedule it as a task
```

The `await` keyword is where the magic happens:
- It **suspends** the current coroutine
- Control goes back to the event loop
- The event loop runs other ready tasks
- When the awaited operation completes, the event loop **resumes** the coroutine

### Tasks

A **task** wraps a coroutine and schedules it on the event loop. Unlike raw
coroutines, tasks run **concurrently** — the event loop interleaves them.

```python
async def say_after(delay: float, message: str):
    await asyncio.sleep(delay)
    print(message)

async def main():
    # Schedule two tasks to run concurrently
    task1 = asyncio.create_task(say_after(2, "Hello"))
    task2 = asyncio.create_task(say_after(1, "World"))

    print("Both tasks scheduled — event loop will interleave them")

    # Wait for both to finish
    await task1
    await task2

# Python 3.7+ recommended way to run
asyncio.run(main())
```

**Output:**
```
Both tasks scheduled — event loop will interleave them
World    (after 1 second)
Hello    (after 2 seconds, but only 1 second after World)
```

**Key insight:** `asyncio.sleep(2)` does NOT block the thread — it yields control.
While task1 sleeps, task2 runs. Total time: ~2 seconds, not 3.

---

## Writing a Simple Python AsyncIO Program

Here's the complete program from the textbook — fetching multiple URLs
asynchronously:

```python
import asyncio
import urllib.request

async def fetch_url(url: str) -> str:
    """Coroutine: fetch a URL (blocking call wrapped for demo)."""
    # In real code, use aiohttp instead of urllib
    response = urllib.request.urlopen(url)
    html = response.read().decode('utf-8')
    response.close()
    return html

async def get_url(url: str) -> str:
    """Coroutine: await the fetch and return the result."""
    return await fetch_url(url)

def process_results(future):
    """Callback: called when a task completes."""
    result = future.result()
    print(f"Got {len(result)} characters")

async def main():
    """Set up the event loop, create tasks, attach callbacks."""
    urls = [
        "http://www.w3c.org",
        "http://www.google.com",
        "http://www.wikipedia.org",
    ]

    # Create tasks
    tasks = []
    for url in urls:
        task = asyncio.create_task(get_url(url))
        task.add_done_callback(process_results)
        tasks.append(task)

    # Wait for all tasks
    await asyncio.gather(*tasks)

if __name__ == "__main__":
    asyncio.run(main())
```

### Key Parts Explained

| Component | What It Does |
|---|---|
| `async def fetch_url(url)` | Defines a coroutine (suspendable function) |
| `await fetch_url(url)` | Suspends `get_url` until `fetch_url` completes |
| `asyncio.create_task(coro)` | Wraps coroutine into a Task and schedules it on the loop |
| `task.add_done_callback(fn)` | Registers a callback that fires when the task finishes |
| `await asyncio.gather(*tasks)` | Waits for all tasks to complete |
| `asyncio.run(main())` | Creates event loop, runs main(), closes loop (Python 3.7+) |

### Before vs After — Sequential vs Async URL Fetching

**Sequential (Before):**
```python
import time
import urllib.request

urls = ["http://www.w3c.org", "http://www.google.com", "http://www.wikipedia.org"]

start = time.time()
for url in urls:
    response = urllib.request.urlopen(url)
    data = response.read()
    response.close()
    print(f"{url}: {len(data)} chars")

print(f"Sequential: {time.time() - start:.2f}s")
```

**Async (After):**
```python
import asyncio
import time

async def fetch(url: str) -> str:
    """Async fetch using aiohttp."""
    # pip install aiohttp
    import aiohttp
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            return await response.text()

async def main():
    urls = ["http://www.w3c.org", "http://www.google.com", "http://www.wikipedia.org"]
    start = time.time()

    # Run all fetches concurrently
    results = await asyncio.gather(*[fetch(url) for url in urls])

    for url, data in zip(urls, results):
        print(f"{url}: {len(data)} chars")

    print(f"Async: {time.time() - start:.2f}s")

asyncio.run(main())
```

**Sequential:** ~6 seconds (each URL waits for the previous)
**Async:** ~2 seconds (all URLs fetched concurrently in one thread)

---

## Real-World Case: Node.js vs Apache

The most famous example of async event-loop success is **Node.js**.

### Apache (Thread-per-Connection)

- Each connection = one OS thread
- At 10,000 concurrent connections: 10,000 threads → ~80 GB stack memory → crash
- Memory and context switching are the bottlenecks

### Node.js (Event Loop)

- Single thread with an event loop (just like AsyncIO)
- At 10,000 concurrent connections: 1 thread → ~30 MB total → handles them all
- I/O operations are non-blocking; the event loop cycles through ready callbacks

```text
Apache with 10,000 connections:
┌─────────────────────────────────────────────────────────────┐
│ Thread 1 │ Thread 2 │ Thread 3 │ ... │ Thread 10,000        │
│ 8 MB      │ 8 MB     │ 8 MB     │     │ 8 MB                 │
│           │          │          │     │                      │
│ Total: ~80 GB RAM — server crashes                           │
└─────────────────────────────────────────────────────────────┘

Node.js with 10,000 connections:
┌─────────────────────────────────────────────────────────────┐
│                    Single Event Loop Thread                  │
│ [Conn 1] [Conn 2] [Conn 3] ... [Conn 10,000]                │
│ Total: ~30 MB RAM — handles all                              │
└─────────────────────────────────────────────────────────────┘
```

> **Lesson:** For I/O-bound workloads, an event loop dramatically outperforms
> thread-per-connection because it eliminates context switching and memory
> overhead. This is why Node.js, Nginx, and AsyncIO-based servers are the
> modern standard for high-concurrency web applications.

---

## Implementing a Simple Socket Server with AsyncIO

```python
# async_socket_server.py
import asyncio

class MessageProtocol(asyncio.Protocol):
    """An asyncio Protocol implementation for handling incoming messages."""

    def connection_made(self, transport):
        """Called when a new client connects."""
        peername = transport.get_extra_info("peername")
        print(f"Got a new connection from {peername}")
        self.transport = transport

    def data_received(self, data):
        """Called when data arrives from the client."""
        message = data.decode()
        print(f"Data received: {message.strip()}")
        self.transport.write(b"Message received\n")

    def connection_lost(self, exc):
        """Called when the client disconnects."""
        print("Client disconnected")


async def main():
    """Create and start the async TCP server."""
    loop = asyncio.get_running_loop()

    # Create a TCP server using our Protocol class
    server = await loop.create_server(
        MessageProtocol, "localhost", 7000
    )

    print("Server started on localhost:7000")

    try:
        # Run forever until Ctrl+C
        await server.serve_forever()
    except KeyboardInterrupt:
        print("Shutting down...")
        server.close()
        await server.wait_closed()

if __name__ == "__main__":
    asyncio.run(main())
```

### How It Works

1. **`class MessageProtocol(asyncio.Protocol)`** — defines how the application
   handles socket events

2. **`connection_made(self, transport)`** — event handler: a client connects.
   The `transport` object provides methods to read/write to the socket.

3. **`data_received(self, data)`** — event handler: data arrives from the client.
   `data` is a `bytes` object. The transport determines buffering.

4. **`loop.create_server(ProtocolClass, host, port)`** — creates a TCP server.
   Returns a coroutine that resolves to a `Server` object.

5. **`await server.serve_forever()`** — runs the server event loop.

### Testing the Server

```python
# client.py — run in another terminal
import socket

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.connect(("localhost", 7000))
    s.sendall(b"Hello AsyncIO Server!\n")
    response = s.recv(1024)
    print(f"Server says: {response.decode().strip()}")
```

**Output:**
```
Server says: Message received
```

### Before vs After — TCP Server Comparison

| Aspect | Thread-per-Connection (before) | AsyncIO (after) |
|---|---|---|
| Threads per connection | 1 thread | 0 threads |
| Max connections (1 GB RAM) | ~128 | 100,000+ |
| Context switching | OS-driven (expensive) | None (cooperative) |
| Lock complexity | Shared state needs locks | No shared state |
| Code complexity | Simple (familiar) | Requires async mindset |

---

## Real-World Case: FastAPI — AsyncIO in Production

**FastAPI** is a modern Python web framework built entirely on AsyncIO.
It can handle thousands of concurrent requests with a single worker process.

```python
from fastapi import FastAPI
import asyncio
import httpx  # Async HTTP client (pip install httpx)

app = FastAPI()

@app.get("/fetch")
async def fetch_multiple():
    """Fetch multiple URLs concurrently — all in one thread."""
    urls = [
        "https://api.github.com",
        "https://api.twitter.com",
        "https://jsonplaceholder.typicode.com/posts/1",
    ]

    async with httpx.AsyncClient() as client:
        # Fire all requests concurrently
        tasks = [client.get(url) for url in urls]
        responses = await asyncio.gather(*tasks)

    return [
        {"url": url, "status": resp.status_code, "size": len(resp.text)}
        for url, resp in zip(urls, responses)
    ]
```

**Why this matters:**
- Traditional Django/Flask: each request blocks a thread → limited by thread pool
- FastAPI/AsyncIO: each request is a coroutine → limited only by event loop capacity
- Result: FastAPI handles **10,000+ concurrent requests** with a single worker
  while Django needs multiple workers and more memory

> **Real-world adoption:** Uber, Netflix, and Microsoft use AsyncIO-based
> services in production. Microsoft's **Starlette** (the underlying framework
> for FastAPI) powers high-throughput APIs that handle millions of requests
> per day on minimal hardware.

---

## Benefits of AsyncIO

| Benefit | Explanation |
|---|---|
| **Better resource management** | Single thread → no per-thread stack (~8 MB saved per "connection") |
| **Faster execution** | No OS context switches — cooperative yield at `await` is ~1000× cheaper |
| **I/O-bound ideal** | AsyncIO shines when tasks spend most time waiting (network, disk, DB) |
| **High concurrency** | Handle 10,000+ concurrent connections on a single thread |
| **No lock complexity** | No shared memory between coroutines → no race conditions, no deadlocks |

### When NOT to Use AsyncIO

| Scenario | Why AsyncIO Fails | Better Alternative |
|---|---|---|
| CPU-bound work (video encoding, ML) | Single thread blocks; no parallelism | `multiprocessing` / `ProcessPoolExecutor` |
| Simple CRUD API with low traffic | AsyncIO adds complexity with no benefit | Flask / Django (thread-per-request) |
| Mixed CPU + I/O | The CPU task blocks the event loop | Use `loop.run_in_executor()` with a thread pool |

```python
import asyncio
from concurrent.futures import ProcessPoolExecutor

async def handle_request():
    """Mix async I/O with CPU-bound work."""
    # I/O part — async
    data = await fetch_from_db()

    # CPU part — offload to process pool so event loop isn't blocked
    loop = asyncio.get_running_loop()
    with ProcessPoolExecutor() as pool:
        result = await loop.run_in_executor(pool, cpu_intensive_function, data)

    return result
```

---

## Summary

- **AsyncIO** uses a single thread with an event loop and cooperative
  multitasking to achieve high concurrency without the costs of threads/processes
- **`async def`** defines a coroutine (can be suspended)
- **`await`** yields control back to the event loop until the awaited op completes
- **`asyncio.create_task()`** schedules a coroutine to run concurrently
- **`asyncio.Protocol`** provides event-driven socket handling
- AsyncIO is **ideal for I/O-bound** applications and can handle 10,000+
  concurrent connections on a single thread
- **Real-world examples:** Node.js, Nginx, and FastAPI all use the event-loop
  model to outperform thread-per-connection architectures
- Runnable code examples are in the `code/` directory
