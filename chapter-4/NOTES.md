# Dealing with Concurrency

## [The Need for Concurrency](The_Need_4_concurrency.md)

- Simple apps don't need concurrency — sequential execution works fine
- As apps grow complex, many tasks can run in the background to improve UX
- Concurrency adds complexity but dramatically improves user experience

### [Concurrency in GUI Applications](The_Need_4_concurrency.md#real-world-case-gui-freezing-photo-gallery--windows-not-responding)

- Modern hardware (quad/octa-core CPUs) supports parallel execution — not using it wastes potential
- **Example — Photo Gallery App:**
  - Main thread: runs the GUI, stays responsive
  - Background thread: loads thumbnails from filesystem
  - Without concurrency: GUI freezes until all thumbnails load → bad UX

### [Concurrency in Enterprise Applications](The_Need_4_concurrency.md#concurrency-the-better-way)

- Enterprise apps handle many user-initiated actions (data retrieval, updates, etc.)
- **Example — BugZot image upload:**
  - User submits bug report with an image attachment
  - Image processing (resizing, compression) is CPU-intensive
  - **Sequential problem:** bug report can't submit until image is processed → long wait
  - **Concurrent solution:** offload image post-processing to a background thread/queue; submit bug report immediately
  - Works because bug report capture ≠ image post-processing — they're independent
- **Other scenarios:** account deletion (remove user records in background), sending activation emails after registration
- See [Real-World Cases](The_Need_4_concurrency.md#real-world-case-instagrams-image-processing-pipeline) for Instagram, Twitter, and GUI examples


## [Concurrent programming with Python](Concurrent_Programming_with_Python.md)

- Python provides multiple ways to achieve concurrency: **threads**, **processes**, and **async**
- Each has its own pros/cons; choice depends on the use case
- **Thread-level concurrency:** multiple threads inside a single Python interpreter process — lightweight
- **Process-level concurrency:** multiple processes, each with its own Python interpreter — bypasses GIL but higher overhead (memory, management)
- **Async I/O:** single-threaded cooperative multitasking (covered separately)

### [Concurrency with multithreading](Concurrent_Programming_with_Python.md#concurrency-with-multithreading)

- **`threading` module** — Python's built-in library for thread-level parallelism
- Threads live inside a single interpreter process → lightweight, shared memory space
- Basic pattern: subclass `threading.Thread` or pass a `target` function
- **`start()`** — begins thread execution
- **`join()`** — blocks the calling thread until the target thread finishes

#### Thread synchronization

##### Re-entrant locks

##### Condition variables

#### Common pitfalls with multithreading

##### Race conditions

##### Deadlocks

### [Concurrency with multiprocessing](Concurrent_Programming_with_Python.md#concurrency-with-multiprocessing)

- **`multiprocessing` module** — spawns separate OS processes, each with its own GIL
- Bypasses the Global Interpreter Lock (GIL) → true parallelism for CPU-bound tasks
- Higher overhead than threads: separate memory space, inter-process communication (IPC) required

#### [Python multiprocessing module](Concurrent_Programming_with_Python.md#python-multiprocessing-module)

- **`Process` class** — analogous to `threading.Thread`; create a process by passing a `target` function
- **`Pipe()`** — two-way communication between parent and child processes via `send()` and `recv()`
  - ⚠️ Only **pickle-able** data can be sent through pipes
  - ⚠️ Simultaneous read/write on the same pipe end can corrupt data

##### [Synchronizing processes](Concurrent_Programming_with_Python.md#synchronizing-processes)

- **`multiprocessing.Lock`** — same concept as `threading.Lock`; serializes access to shared resources across processes
- Pattern: `lock.acquire()` → access resource → `lock.release()` (or use context manager)
