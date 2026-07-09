# Building for Large-Scale Request Handling

## [The problems of accommodating increased concurrency](Scaling_for_Concurrency.md)

![Vertical vs Horizontal Scaling](figures/scaling.png)

- As more users come online, the infrastructure must scale to handle increased concurrency
- Enterprise apps can't assume a fixed user count — the organisation grows
- Two major strategies: **vertical scaling** and **horizontal scaling**

### [The multiple options to scale up](Scaling_for_Concurrency.md#vertical-scaling)

- **Vertical scaling** — add more resources (CPU, RAM, disk) to the existing single machine
  - ✅ Simple — no application changes needed
  - ❌ Has a physical upper limit (max CPU, max RAM the hardware accepts)
  - ❌ Single point of failure — if the machine goes down, the app goes down
- **Horizontal scaling** — add more nodes/machines to share the workload
  - ✅ Virtually unlimited — just add more nodes as demand grows
  - ✅ Fault-tolerant — if one node fails, others keep serving
  - ✅ Popularised by cloud providers (AWS, GCP, Azure)
  - Often uses a **load balancer** to distribute incoming requests across nodes
  - ❌ Requires the application to be designed for distributed deployment
- See [Real-World Cases](Scaling_for_Concurrency.md#real-world-case-netflixs-microservices-architecture) for AWS, Netflix, and Twitter examples


## [Engineering the application for scalability](Engineering_for_Scalability.md)

- Frameworks handle deployment, but understanding scalability techniques is essential
- Two approaches: **thread/process pooling** vs **unlimited threads per request**

### [Controlling the concurrency](Engineering_for_Scalability.md#controlling-the-concurrency)

- **Why not a million threads?**
  - **Resource limits** — every socket/thread consumes file descriptors and memory (finite)
  - **Thread creation cost** — each thread has its own stack and local data
  - **Context switch thrashing** — OS spends more time switching threads than doing work
- **Why we don't need infinite threads:**
  - **Short-lived requests** — most web requests process small data quickly
  - **I/O wait** — threads block on network I/O while others process; ~a few hundred threads suffice
- **Solution:** use a **fixed-size thread/process pool** instead of spawning unlimited threads

### [Using thread pools for handling incoming connections](Engineering_for_Scalability.md#using-thread-pools-for-handling-incoming-connections)

- **`concurrent.futures.ThreadPoolExecutor`** — manage a fixed pool of reusable threads
- **`concurrent.futures.ProcessPoolExecutor`** — same API but uses processes (bypasses GIL)
- **Pool size formulas:**
  - **ThreadPoolExecutor:** `max_workers = 5 × CPU cores` (most threads wait on I/O)
  - **ProcessPoolExecutor:** `max_workers = 2 × CPU cores + 1` (processes are heavier, less overlap)
- **`executor.submit(callable, *args)`** — queues the job for a pool thread to execute
- Benefits: optimal resource usage, increased scalability, reduced wait times



## [Asynchronous programming with AsyncIO](AsyncIO_Programming.md)

- Threads/processes increase concurrency but at a cost: resource usage, context switches, locks
- **AsyncIO** solves this with a **single thread** that swaps tasks when one hits I/O wait
- No context switches, no locks, lower memory — ideal for I/O-bound web apps

### [AsyncIO terminology](AsyncIO_Programming.md#asyncio-terminology)

#### [Event loop](AsyncIO_Programming.md#event-loop)

- The central coordinator that **multiplexes** tasks over a single thread
- Checks periodically which tasks are ready to run and which are blocked on I/O
- `asyncio.get_event_loop()` — returns the platform-optimal event loop

#### [Co-routines](AsyncIO_Programming.md#coroutines)

- Functions defined with `async def` — can be **suspended** and **resumed**
- `await` inside a coroutine yields control back to the event loop until the awaited task completes
- Unlike threads, coroutines are **cooperative** — they only yield at `await` points

#### [Tasks](AsyncIO_Programming.md#tasks)

- A **task** wraps a coroutine and schedules it on the event loop
- `loop.create_task(coroutine)` or `asyncio.create_task(coroutine)` — adds to the run queue
- `task.add_done_callback(callback)` — fires when the task completes
- `task.result()` — gets the return value (or raises the exception)

### [Writing a simple Python AsyncIO program](AsyncIO_Programming.md#writing-a-simple-python-asyncio-program)

- **Pattern:** `async def` → `await` → `loop.create_task()` → `add_done_callback()` → `loop.run_forever()`
- Key difference from threads: tasks voluntarily suspend at `await`; no preemptive scheduling

### [Implementing a simple socket server with AsyncIO](AsyncIO_Programming.md#implementing-a-simple-socket-server-with-asyncio)

- **`asyncio.Protocol`** — base class for streaming protocols (like TCP)
  - `connection_made(transport)` — called when a client connects
  - `data_received(data)` — called when data arrives from the client
- **`loop.create_server(ProtocolClass, host, port)`** — starts an async TCP server
- **`loop.run_until_complete(server)`** — runs the event loop until the server starts
- **`loop.run_forever()`** — runs until `KeyboardInterrupt`
- Benefits: single-threaded, no context switches, lower memory, handles many more concurrent clients

### [Benefits of AsyncIO](AsyncIO_Programming.md#benefits-of-asyncio)

- ✅ Better resource management — single thread, no per-thread stack/memory overhead
- ✅ Faster execution — no CPU-intensive context switches
- ✅ Best suited for I/O-intensive tasks — switches when waiting, uses CPU when available
- ❌ Not suited for CPU-bound tasks — single thread blocks on computation



## [Boosting the application concurrency](Boosting_Application_Concurrency.md)

- Development servers (Flask built-in, Django `runserver`) are **not production-ready**
- A **reverse proxy** sits in front of the web app and offloads key responsibilities
- Benefits: security, connection handling, caching, static file serving

### [Running behind a reverse proxy](Boosting_Application_Concurrency.md#running-behind-a-reverse-proxy)

![Reverse Proxy Architecture](figures/running_behind_reverse_proxy_figure.png)

- Reverse proxy intercepts client requests, forwards them to the backend app, relays responses back
- The backend app runs behind a firewall — not directly accessible

#### [Improved security](Boosting_Application_Concurrency.md#improved-security)

- App runs behind a firewall; attackers cannot reach it directly
- Reverse proxy handles SSL/TLS termination → app deals only with plain HTTP
- Reduced attack surface: DDoS filtering, rate limiting, IP blacklisting at proxy level

#### [Improved connection handling](Boosting_Application_Concurrency.md#improved-connection-handling)

- Browsers open multiple connections for parallel resource download
- Reverse proxy queues connections while the app processes — prevents connection drops
- App doesn't need to manage raw connection state

#### [Resource caching](Boosting_Application_Concurrency.md#resource-caching)

- Reverse proxy caches responses → repeated requests served from cache, not the app
- Dramatically reduces load on the application server
- Examples: Nginx `proxy_cache`, Varnish Cache, CDN caching

#### [Serving static resources](Boosting_Application_Concurrency.md#serving-static-resources)

- Apps serve two kinds of content: **dynamic** (HTML/API responses) and **static** (CSS, JS, images)
- Offloading static files to the reverse proxy frees the app to handle only dynamic requests
- Nginx serves static files at >10,000 req/s — much faster than Python app