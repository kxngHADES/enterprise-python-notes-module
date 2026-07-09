# Engineering the Application for Scalability

## Overview

Most enterprise projects use frameworks (Django, Flask, FastAPI) that handle
request routing, serving, and scaling. But understanding what happens beneath
the framework is essential for making informed architectural decisions.

This section covers:

1. A simple TCP socket server that hands off each connection to a background thread
2. Why spawning unlimited threads per request is unsustainable
3. Why we don't actually need infinite threads
4. Using **thread pools** (`ThreadPoolExecutor`) for controlled concurrency
5. Using **process pools** (`ProcessPoolExecutor`) to bypass the GIL

---

## Simple Socket Server — Thread-per-Connection

The most straightforward approach: accept a connection and immediately hand it
off to a new thread.

```python
# simple_socket_thread.py
import socket
import threading

class Server:
    """A simple TCP server — one thread per connection."""

    def __init__(self, hostname: str, port: int):
        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server.bind((hostname, port))
        self.server.listen(10)  # Max 10 queued connections
        print(f"Server listening on {hostname}:{port}")

    def serve_forever(self):
        """Accept connections and spawn a thread for each."""
        while True:
            client, addr = self.server.accept()
            print(f"Received connection from {addr}")
            client_thread = threading.Thread(
                target=self.handle_client, args=(client,), daemon=True
            )
            client_thread.start()

    def handle_client(self, client: socket.socket):
        """Read data from a connected client."""
        print(f"Accepted client connection")
        with client:
            while True:
                data = client.recv(1024)
                if not data:
                    break
                print(f"Received: {data.decode().strip()}")
        print("Client closed the connection")


if __name__ == "__main__":
    server = Server("localhost", 7000)
    server.serve_forever()
```

**How it works:**
- `server.listen(10)` — allows up to 10 clients to queue while one is being accepted
- `server.accept()` — blocks until a client connects, then returns the client socket
- A new `threading.Thread` is spawned for each connection
- The main thread immediately goes back to `accept()` for the next client

**The problem:** Every connection = one thread. At scale (1000s of connections),
this becomes unsustainable.

---

## Controlling the Concurrency — Why Not Infinite Threads?

### 1. Resource Limitations

Every client connection consumes system resources:

| Resource | What It's Used For | Limit |
|---|---|---|
| File descriptors | Each socket is a file descriptor | ~65K per process (Linux default) |
| Memory | Socket buffers, connection state | ~4-8 KB per connection minimum |
| Thread stack | Pre-allocated per thread | ~8 MB per thread on Linux |

```python
# Estimating resource usage for 1 million threads

# Each thread: ~8 MB stack
memory_per_thread = 8  # MB
threads = 1_000_000
total_memory_gb = (memory_per_thread * threads) / 1024

print(f"Memory for {threads:,} threads: {total_memory_gb:,.0f} GB")
# Output: Memory for 1,000,000 threads: 7,812 GB

# Even with 1 GB RAM:
max_threads_1gb = (1 * 1024) // memory_per_thread
print(f"Max threads with 1 GB RAM: ~{max_threads_1gb}")
# Output: Max threads with 1 GB RAM: ~128
```

**Conclusion:** Physical memory limits thread count long before any other factor.

### 2. Context Switch Thrashing

The OS scheduler constantly switches between runnable threads so each gets
a fair time slice. With too many threads:

```python
import threading
import time

def busy_work():
    """Simulate CPU-bound work."""
    x = 0
    for i in range(2_000_000):
        x += i

# With few threads
start = time.time()
threads = [threading.Thread(target=busy_work) for _ in range(10)]
for t in threads: t.start()
for t in threads: t.join()
print(f"10 threads: {time.time() - start:.2f}s")

# With many threads (context switch overhead dominates)
start = time.time()
threads = [threading.Thread(target=busy_work) for _ in range(500)]
for t in threads: t.start()
for t in threads: t.join()
print(f"500 threads: {time.time() - start:.2f}s")
```

With 10 threads, the CPU spends almost all time on actual work.
With 500 threads, the CPU spends a significant portion just switching
between threads — **thrashing** — and total time increases dramatically.

> **Real-world example:** In the early 2000s, the Apache HTTP server used a
> thread-per-connection model. Under heavy load, Apache would exhaust system
> resources and thrash, causing the server to become unresponsive. This was a
> primary motivation for the Nginx and Node.js event-loop models.

---

## Why We Don't Actually Need Infinite Threads

Despite the limitations, web applications don't need millions of concurrent
threads. Two reasons:

### Short-Lived Requests

Most HTTP requests are **short-lived** — fetch a few DB rows, render a template,
return JSON. A request typically completes in milliseconds. A few hundred threads
can handle tens of thousands of requests per second by rapidly reusing threads.

### I/O Wait

Web requests spend most of their time waiting on I/O:
- Client sending the request (slow network link)
- Database query executing
- External API response
- File read from disk

While one thread is blocked on I/O, the OS schedules another thread to run.
This means a pool of **~200 threads** can handle **10,000+ concurrent connections**
because most threads are I/O-waiting at any given moment.

```text
Timeline for a single request:
|----[network receive]----[DB query]----[template render]----[network send]----|
                          ^    CPU active during processing    ^
                    |<--- Most of the time is I/O wait --->|
```

---

## Using Thread Pools for Handling Incoming Connections

Instead of creating a new thread per connection, we create a **fixed pool**
of threads that are reused across connections.

### ThreadPoolExecutor

```python
# simple_socket_threadpool.py
from concurrent.futures import ThreadPoolExecutor
import socket

class Server:
    """A simple TCP server — fixed thread pool."""

    def __init__(self, hostname: str, port: int, pool_size: int):
        self.executor_pool = ThreadPoolExecutor(max_workers=pool_size)
        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server.bind((hostname, port))
        self.server.listen(10)
        print(f"Server listening on {hostname}:{port} with pool of {pool_size}")

    def serve_forever(self):
        """Accept connections and submit to thread pool."""
        while True:
            client, addr = self.server.accept()
            print(f"Received connection from {addr}")
            self.executor_pool.submit(self.handle_client, client)

    def handle_client(self, client: socket.socket):
        """Read data from a connected client."""
        print(f"Accepted client connection")
        with client:
            while True:
                data = client.recv(1024)
                if not data:
                    break
                print(f"Received: {data.decode().strip()}")
        print("Client closed the connection")


if __name__ == "__main__":
    server = Server("localhost", 7000, pool_size=20)
    server.serve_forever()
```

**Key changes from the thread-per-connection version:**

1. `ThreadPoolExecutor(max_workers=pool_size)` — creates `pool_size` reusable threads
2. `executor_pool.submit(self.handle_client, client)` — queues the job; a pool
   thread picks it up when free

**Optimal pool size formula (general rule):**

```
ThreadPoolExecutor: max_workers = 5 × CPU cores
```

**Reasoning:** Most threads are I/O-waiting at any time. With 5× cores, roughly
1× cores are doing CPU work while 4× are blocked on I/O.

```python
import os

cpu_cores = os.cpu_count()
thread_pool_size = 5 * cpu_cores
process_pool_size = 2 * cpu_cores + 1

print(f"CPU cores: {cpu_cores}")
print(f"Recommended ThreadPool size: {thread_pool_size}")
print(f"Recommended ProcessPool size: {process_pool_size}")
```

### ProcessPoolExecutor

If your application is **CPU-bound** (or you need to bypass the GIL), swap in
`ProcessPoolExecutor`:

```python
from concurrent.futures import ProcessPoolExecutor

class Server:
    def __init__(self, hostname: str, port: int, pool_size: int):
        self.executor_pool = ProcessPoolExecutor(max_workers=pool_size)
        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server.bind((hostname, port))
        self.server.listen(10)
        # ... rest is identical
```

**Optimal pool size formula:**

```
ProcessPoolExecutor: max_workers = 2 × CPU cores + 1
```

**Reasoning:** Processes are heavier (separate memory space). At any time, assume
half are I/O-waiting while the rest are CPU-active. The `+ 1` prevents all
processes from blocking simultaneously.

### Comparison

| Aspect | ThreadPoolExecutor | ProcessPoolExecutor |
|---|---|---|
| Pool size formula | `5 × cores` | `2 × cores + 1` |
| Memory per worker | Shared (light) | Separate (heavy) |
| GIL impact | Yes (limited) | No (bypassed) |
| Best for | I/O-bound requests | CPU-bound / mixed |
| Communication | Shared variables | IPC (Pipe/Queue) |

---

## Real-World Case: Apache vs Nginx

### Apache's Thread-per-Connection Model

Apache's `mpm_prefork` module spawns a **new process** for every connection.
`mpm_worker` uses threads but still one thread per connection.

**Limitations under heavy load:**
- At 10,000 concurrent connections, Apache spawns 10,000 processes/threads
- Memory usage skyrockets (each process ~5-50 MB)
- Context switching dominates CPU time
- Server becomes unresponsive — connections time out

### Nginx's Event-Driven Model

Nginx uses a **fixed number of worker processes** (typically = CPU cores) with
an **event loop** inside each worker. It doesn't use threads at all for handling
connections — it uses asynchronous I/O.

```text
Apache (thread-per-connection):
    Connection 1 ─→ Thread 1 ─→ Busy
    Connection 2 ─→ Thread 2 ─→ Busy
    Connection 3 ─→ Thread 3 ─→ Busy
    ...
    Connection N ─→ Thread N ─→ Running out of memory!

Nginx (event-driven):
    Worker 1 ─→ Event Loop ─→ [Conn 1] [Conn 2] [Conn 3] ... [Conn 5000]
    Worker 2 ─→ Event Loop ─→ [Conn 1] [Conn 2] [Conn 3] ... [Conn 5000]
    Worker 3 ─→ Event Loop ─→ [Conn 1] [Conn 2] [Conn 3] ... [Conn 5000]
    Worker 4 ─→ Event Loop ─→ [Conn 1] [Conn 2] [Conn 3] ... [Conn 5000]
```

**Result:** Nginx handles **10,000+ concurrent connections** with just 4 worker
processes and ~2.5 MB RAM per connection. Apache with the same load would need
thousands of threads and gigabytes of RAM.

> **Lesson:** A fixed pool of workers (threads or processes) with a
> well-chosen size dramatically outperforms unlimited spawning. If your
> workload is mostly I/O (like serving web pages), consider an event-driven
> or async model (asyncio) for even better efficiency.

---

## Before vs After — Resource Pooling

### Before: Thread-per-Connection (Unlimited)

```python
import threading
import time

def handle_connection(conn_id: int, duration: float):
    """Simulate handling a client connection."""
    print(f"[THREAD-{conn_id}] Started (duration={duration}s)")
    time.sleep(duration)
    print(f"[THREAD-{conn_id}] Finished")

# Bad: spawns a thread for every connection
connections = [
    {"id": 1, "duration": 2.0},
    {"id": 2, "duration": 1.0},
    {"id": 3, "duration": 3.0},
    # ... imagine 1000 more
]

threads = []
for conn in connections:
    t = threading.Thread(
        target=handle_connection,
        args=(conn["id"], conn["duration"])
    )
    threads.append(t)
    t.start()

for t in threads:
    t.join()
```

**Problem:** With 1000 connections, 1000 threads are created — consuming
~8 GB of stack memory and causing heavy context switching.

### After: Thread Pool (Fixed Size)

```python
from concurrent.futures import ThreadPoolExecutor
import time

def handle_connection(conn_id: int, duration: float):
    """Simulate handling a client connection."""
    print(f"[WORKER] Started connection {conn_id} (duration={duration}s)")
    time.sleep(duration)
    print(f"[WORKER] Finished connection {conn_id}")

# Good: fixed pool of 4 threads handles all connections
connections = [
    {"id": 1, "duration": 2.0},
    {"id": 2, "duration": 1.0},
    {"id": 3, "duration": 3.0},
    # ... 1000 total
]

with ThreadPoolExecutor(max_workers=4) as executor:
    for conn in connections:
        executor.submit(handle_connection, conn["id"], conn["duration"])
```

**Benefit:** 4 threads handle 1000 connections. Jobs queue up, and each thread
picks up the next job when it finishes the current one. Minimal memory usage,
minimal context switching, maximum throughput.

---

## Summary

- **Thread-per-connection** is simple but does not scale — resource limits and
  context switch overhead prevent infinite concurrency.
- **Short-lived requests** and **I/O wait** mean we don't need infinite threads;
  a few hundred can handle tens of thousands of connections.
- **`ThreadPoolExecutor`** provides a fixed pool of reusable threads.
  Optimal size: `5 × CPU cores` (I/O-bound workload).
- **`ProcessPoolExecutor`** provides a fixed pool of processes, bypassing the
  GIL. Optimal size: `2 × CPU cores + 1`.
- Use `executor.submit(callable, *args)` to queue work.
- **Real-world lesson:** Apache's thread-per-connection model struggled under
  load; Nginx's fixed-worker event-driven model handles 10,000+ concurrent
  connections with minimal resources.
- Runnable code examples are in the `code/` directory.
