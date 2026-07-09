# Concurrent Programming with Python

## Overview — Threads vs Processes vs Async

Python provides three fundamentally different mechanisms for concurrency:

| Mechanism | Execution Model | GIL Impact | Best For |
|---|---|---|---|
| **`threading`** | Multiple threads, one interpreter | GIL limits CPU-bound parallelism | I/O-bound tasks (network, file, DB) |
| **`multiprocessing`** | Multiple processes, separate interpreters | No GIL issue — true parallelism | CPU-bound tasks (computation, image processing) |
| **`asyncio`** | Single-threaded cooperative multitasking | No GIL issue — single thread | High-concurrency I/O (thousands of connections) |

The choice depends entirely on the use case. This guide covers `threading` and `multiprocessing`.

---

## Concurrency with Multithreading

### The `threading` Module

Python's `threading` module allows an application to launch multiple threads within a
single interpreter process. Threads share the same memory space, making communication
trivial (shared variables) but also dangerous (race conditions).

**Basic pattern:** Subclass `threading.Thread` or pass a `target` function directly.

```python
# simple_multithreading.py
import threading
import time

class SimpleThread(threading.Thread):
    """A reusable thread that wraps any target function."""
    def __init__(self, exec_target, exec_args):
        threading.Thread.__init__(self, target=exec_target, args=exec_args)

def count_printer(counter):
    """Print numbers from counter down to 1 with a small delay."""
    for i in range(counter, 0, -1):
        print(f"[{threading.current_thread().name}] {i}")
        time.sleep(0.5)

# Create two threads
count_thread1 = SimpleThread(exec_target=count_printer, exec_args=(5,))
count_thread2 = SimpleThread(exec_target=count_printer, exec_args=(3,))

print("Starting thread 1")
count_thread1.start()

print("Starting thread 2")
count_thread2.start()

# Wait for thread 1 to finish before main exits
count_thread1.join()
count_thread2.join()

print("All threads done!")
```

**Output (interleaved — threads run concurrently):**
```
Starting thread 1
Starting thread 2
[Thread-1] 5
[Thread-2] 3
[Thread-1] 4
[Thread-2] 2
[Thread-1] 3
[Thread-2] 1
[Thread-1] 2
[Thread-1] 1
All threads done!
```

### Key Methods

- **`start()`** — registers the thread with the OS scheduler and begins execution.
  Returns immediately; the thread runs independently.
- **`join()`** — blocks the calling thread until the target thread completes.
  Without `join()`, the main thread could exit before child threads finish.

> **Real-world parallel:** When you open a photo gallery app, the GUI runs on the
> main thread. A background thread (or thread pool) traverses the filesystem to load
> thumbnails. The `start()` call returns instantly, so the GUI stays responsive.
> Without threading, the GUI would freeze until every thumbnail is loaded.

### Daemon Threads

Threads can be marked as **daemon** (`daemon=True`). Daemon threads are killed
automatically when all non-daemon threads exit. Useful for background tasks that
shouldn't prevent program shutdown (e.g., periodic cache cleanup).

```python
bg_thread = threading.Thread(target=background_worker, daemon=True)
bg_thread.start()
# Program can exit without explicitly joining bg_thread
```

---

## Real-World Case: Web Crawler — Sequential vs Threaded

### The Problem

A web crawler needs to fetch HTML from multiple URLs. Network I/O is slow —
each request can take 1-3 seconds. Doing them sequentially wastes time waiting
for responses.

### Sequential Version (Without Concurrency)

```python
import urllib.request
import time

URLS = [
    'http://www.w3c.org',
    'http://www.google.com',
    'http://www.microsoft.com',
    'http://www.wikipedia.org',
]

def fetch_url(url):
    print(f"Fetching {url}...")
    with urllib.request.urlopen(url, timeout=5) as resp:
        data = resp.read()
    print(f"  Got {len(data)} bytes from {url}")
    return data

start = time.time()
for url in URLS:
    fetch_url(url)
print(f"\nTotal time (sequential): {time.time() - start:.2f}s")
```

**Total time:** ~8-12 seconds (each URL waits for the previous one).

### Threaded Version (With Concurrency)

```python
import threading
import urllib.request
import time

URLS = [
    'http://www.w3c.org',
    'http://www.google.com',
    'http://www.microsoft.com',
    'http://www.wikipedia.org',
]

def fetch_url(url):
    print(f"Fetching {url}...")
    with urllib.request.urlopen(url, timeout=5) as resp:
        data = resp.read()
    print(f"  Got {len(data)} bytes from {url}")

start = time.time()
threads = []
for url in URLS:
    t = threading.Thread(target=fetch_url, args=(url,))
    threads.append(t)
    t.start()

for t in threads:
    t.join()

print(f"\nTotal time (threaded): {time.time() - start:.2f}s")
```

**Total time:** ~3-4 seconds (requests overlap — I/O wait is parallelized).

> **Why it matters:** This is why your browser can load multiple images, scripts,
> and stylesheets simultaneously instead of one at a time. Each resource fetch
> runs in its own thread (or async task), so the page loads in seconds instead of
> minutes.

---

## Python Multiprocessing Module

### The `Process` Class

While threads share the same interpreter (and thus the GIL), processes run in
**completely separate** Python interpreters. This means:

- ✅ True parallel execution on multiple CPU cores
- ✅ No GIL contention for CPU-bound work
- ❌ Higher memory overhead (each process has its own Python interpreter)
- ❌ Inter-process communication (IPC) is required — no shared memory

```python
# url_loader.py
from multiprocessing import Process
import urllib.request

def load_url(url):
    """Fetch and print the HTML of a URL."""
    url_handle = urllib.request.urlopen(url)
    url_data = url_handle.read()
    html_data = url_data.decode('utf-8')
    url_handle.close()
    print(html_data[:200])  # Print first 200 chars

if __name__ == '__main__':
    url = 'http://www.w3c.org'
    loader_process = Process(target=load_url, args=(url,))

    print("Spawning a new process to load the url")
    loader_process.start()

    print("Waiting for the spawned process to exit")
    loader_process.join()

    print("Exiting…")
```

> ⚠️ **Important:** On Windows (and recommended on all platforms), the
> `if __name__ == '__main__':` guard is required. Without it, attempting to
> spawn a new process will create an infinite recursion of process spawning.

### Inter-Process Communication with Pipes

Since processes don't share memory, Python provides `Pipe()` and `Queue()` for
communication between processes.

**`Pipe()`** returns a pair of connection objects `(parent_conn, child_conn)`.
Each connection has `send()` and `recv()` methods.

```python
# url_loader_pipe.py
from multiprocessing import Process, Pipe
import urllib.request

def load_url(url, pipe):
    """Fetch URL and send the HTML back through the pipe."""
    url_handle = urllib.request.urlopen(url)
    url_data = url_handle.read()
    html_data = url_data.decode('utf-8')
    url_handle.close()
    pipe.send(html_data)   # Send data back to parent

if __name__ == '__main__':
    url = 'http://www.w3c.org'
    parent_pipe, child_pipe = Pipe()

    loader_process = Process(target=load_url, args=(url, child_pipe))
    print("Spawning a new process to load the url")
    loader_process.start()

    print("Waiting for the spawned process to exit")
    html_data = parent_pipe.recv()   # Receive data from child
    print(html_data[:200])

    loader_process.join()
    print("Exiting…")
```

**Pipe limitations:**
- Only **pickle-able** objects can be sent (basic types, lists, dicts, etc.)
- Simultaneous read/write on the **same end** of a pipe can corrupt data
- Using two different ends (or two separate pipes) avoids this

### Sharing State with Queues

For many producers/consumers, `multiprocessing.Queue` is safer than `Pipe`:

```python
from multiprocessing import Process, Queue

def worker(q):
    q.put("Result from child process")

if __name__ == '__main__':
    q = Queue()
    p = Process(target=worker, args=(q,))
    p.start()
    print(q.get())  # "Result from child process"
    p.join()
```

---

## Real-World Case: Image Processing Pipeline

### The Problem

A service receives user-uploaded images that need to be resized to multiple
resolutions (thumbnail, medium, full). Each resize is CPU-intensive and
independent of others.

### Without Multiprocessing (Sequential)

```python
import time
from PIL import Image  # pip install Pillow

def resize_image(input_path, output_path, size):
    """Resize a single image to the given dimensions."""
    img = Image.open(input_path)
    img_resized = img.resize(size, Image.LANCZOS)
    img_resized.save(output_path)
    print(f"  Saved {output_path}")

def process_image_sequential(input_path):
    """Resize image to three sizes — one at a time."""
    sizes = [
        ("thumbnail.jpg", (150, 150)),
        ("medium.jpg", (800, 600)),
        ("full.jpg", (1920, 1080)),
    ]
    for name, size in sizes:
        resize_image(input_path, name, size)

start = time.time()
process_image_sequential("photo.jpg")
print(f"Sequential: {time.time() - start:.2f}s")
```

Each resize runs one after another. If each takes 2 seconds, total is 6 seconds.

### With Multiprocessing (Parallel)

```python
from multiprocessing import Process
import time
from PIL import Image

def resize_image(input_path, output_path, size):
    img = Image.open(input_path)
    img_resized = img.resize(size, Image.LANCZOS)
    img_resized.save(output_path)
    print(f"  Saved {output_path}")

def process_image_parallel(input_path):
    """Resize image to three sizes — all at once."""
    sizes = [
        ("thumbnail.jpg", (150, 150)),
        ("medium.jpg", (800, 600)),
        ("full.jpg", (1920, 1080)),
    ]
    processes = []
    for name, size in sizes:
        p = Process(target=resize_image, args=(input_path, name, size))
        processes.append(p)
        p.start()

    for p in processes:
        p.join()

if __name__ == '__main__':
    start = time.time()
    process_image_parallel("photo.jpg")
    print(f"Parallel: {time.time() - start:.2f}s")
```

Each resize runs on a **separate CPU core** in a **separate process** (no GIL
contention). Total time drops from ~6s to ~2s.

> **Real-world example:** Instagram's image processing pipeline uses a similar
> approach (though at scale they use job queues like Celery with worker
> processes). When you upload a photo, it's resized to multiple resolutions,
> thumbnails are generated, and metadata is extracted — all in parallel across
> multiple worker processes.

---

## Synchronizing Processes with Locks

When multiple processes access a **shared resource** (file, database, printer),
their access must be serialized to prevent corruption.

### Without Lock (Race Condition)

```python
from multiprocessing import Process
import urllib.request

def load_url(url):
    """Fetch URL and write to a shared file — no lock."""
    url_handle = urllib.request.urlopen(url)
    url_data = url_handle.read()
    url_handle.close()

    # Multiple processes may write simultaneously → interleaved/corrupt output
    with open("combinedhtml.txt", 'a+') as outfile:
        outfile.write(url_data.decode('utf-8'))

if __name__ == '__main__':
    urls = ['http://www.w3c.org', 'http://www.google.com',
            'http://www.microsoft.com', 'http://www.wikipedia.org']

    processes = [Process(target=load_url, args=(url,)) for url in urls]
    for p in processes:
        p.start()
    for p in processes:
        p.join()
```

**Problem:** Two processes may open the file at the same time. Their writes
interleave, producing corrupted output like:
```
<ht<htmtml>l><he<head>ad...
```

### With Lock (Synchronized)

```python
# url_loader_locks.py
from multiprocessing import Process, Lock
import urllib.request

def load_url(url, lock):
    """Fetch URL and write to a shared file — protected by lock."""
    url_handle = urllib.request.urlopen(url)
    url_data = url_handle.read()
    url_handle.close()

    lock.acquire()
    try:
        with open("combinedhtml.txt", 'a+') as outfile:
            outfile.write(url_data.decode('utf-8'))
    finally:
        lock.release()   # Ensure lock is always released

if __name__ == '__main__':
    urls = ['http://www.w3c.org', 'http://www.google.com',
            'http://www.microsoft.com', 'http://www.wikipedia.org']
    lock = Lock()

    processes = [Process(target=load_url, args=(url, lock)) for url in urls]
    for p in processes:
        p.start()
    for p in processes:
        p.join()

    print("Exiting…")
```

With the lock:
1. Process 1 acquires the lock → writes to file → releases the lock
2. Process 2 acquires the lock → writes to file → releases the lock
3. The file contains clean, sequential HTML content from each URL

> **Real-world example:** Database write conflicts are the same problem at scale.
> When multiple server processes try to update the same row simultaneously,
> database locks (row-level, table-level) serialize access — exactly like
> `multiprocessing.Lock` but at the DB level. PostgreSQL uses MVCC (Multi-Version
> Concurrency Control) to handle this transparently.

---

## Real-World Case: Celery — Distributed Task Queues

In production enterprise applications, raw `threading` and `multiprocessing` are
often replaced by **distributed task queues** like **Celery**.

### Why Celery?

| Problem | Raw `threading`/`multiprocessing` | Celery |
|---|---|---|
| Process lifecycle | Manual start/join | Managed worker pool |
| Scaling | Tied to application server | Separate worker machines |
| Retries | Must implement yourself | Built-in retry with backoff |
| Monitoring | None | Flower dashboard |
| Persistence | No | Results stored in backend (Redis/DB) |

### Celery Example (Conceptual)

```python
# tasks.py
from celery import Celery

app = Celery('tasks', broker='redis://localhost:6379')

@app.task
def process_uploaded_image(image_path: str):
    """Resize, thumbnail, and store — runs on a worker."""
    # ... image processing logic ...
    return {"status": "completed", "path": image_path}

# In your web app — returns immediately, processing happens in background
from tasks import process_uploaded_image
process_uploaded_image.delay("/uploads/photo.jpg")  # Non-blocking!
```

> **Real-world example:** When you upload an image to Facebook, the HTTP response
> is almost instantaneous. Behind the scenes, a Celery-like task queue handles
> face detection, compression, thumbnail generation, and CDN distribution —
> all on separate worker machines.

---

## Decision Guide — Threads vs Processes

| Factor | `threading` | `multiprocessing` |
|---|---|---|
| Memory usage | Low (shared) | High (per-process copy) |
| GIL restriction | Yes | No |
| CPU-bound tasks | ❌ Poor (GIL serializes) | ✅ Excellent |
| I/O-bound tasks | ✅ Excellent | ✅ Good (but overkill) |
| Communication | Shared memory (easy) | Pipe/Queue (IPC overhead) |
| Start time | Fast (microseconds) | Slow (process spawn) |
| Crash isolation | One thread crash kills all | Process crash is isolated |

### Quick Rule of Thumb

- **I/O-bound** (waiting for network, disk, DB) → `threading` or `asyncio`
- **CPU-bound** (computation, image processing, data crunching) → `multiprocessing`
- **Need both** → Thread pool with process pool, or use `concurrent.futures`

```python
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor

# I/O-bound: ThreadPoolExecutor
with ThreadPoolExecutor(max_workers=10) as executor:
    results = executor.map(fetch_url, list_of_urls)

# CPU-bound: ProcessPoolExecutor
with ProcessPoolExecutor(max_workers=4) as executor:
    results = executor.map(process_image, list_of_images)
```

---

## Common Pitfalls

### 1. The GIL Surprise

```python
import threading
import time

def cpu_intensive():
    """Infinite loop — will NOT speed up with threads."""
    x = 0
    for i in range(50_000_000):
        x += i

start = time.time()
threads = [threading.Thread(target=cpu_intensive) for _ in range(4)]
for t in threads:
    t.start()
for t in threads:
    t.join()
print(f"Time: {time.time() - start:.2f}s")  # Same as sequential!
```

The GIL ensures only one thread executes Python bytecode at a time. CPU-bound
code gets **no benefit** from threading. Use `multiprocessing` instead.

### 2. Race Conditions

```python
counter = 0

def increment():
    global counter
    for _ in range(1_000_000):
        counter += 1  # Not atomic! Two threads can read the same value

threads = [threading.Thread(target=increment) for _ in range(2)]
for t in threads:
    t.start()
for t in threads:
    t.join()
print(counter)  # Expected: 2_000_000, Actual: ~1_200_000 (varies!)
```

Fix with `threading.Lock` or use thread-safe data structures.

### 3. Deadlocks

```python
lock1 = threading.Lock()
lock2 = threading.Lock()

def thread_a():
    with lock1:
        with lock2:  # Might wait forever if B holds lock2
            pass

def thread_b():
    with lock2:
        with lock1:  # Might wait forever if A holds lock1
            pass
```

**Deadlock:** Thread A holds lock1, waits for lock2. Thread B holds lock2,
waits for lock1. Neither can progress.

**Fix:** Always acquire locks in the same order across all threads.

---

## Summary

- **`threading`** is for I/O-bound concurrency — light weight, shared memory,
  but limited by the GIL for CPU work.
- **`multiprocessing`** is for CPU-bound parallelism — separate processes,
  no GIL, but higher overhead and explicit IPC needed.
- **`Pipe()`** and **`Queue()`** enable process communication.
- **`Lock`** prevents race conditions when accessing shared resources.
- In production, consider **task queues** (Celery, RQ) instead of raw
  threads/processes for better reliability and observability.
- **Before/after code examples** showing all these patterns are available in
  the `code/` directory.
