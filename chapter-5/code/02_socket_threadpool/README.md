# Socket Server — Thread-per-Connection vs ThreadPool

## Files

| File | Purpose |
|---|---|
| `before_server.py` | TCP server — spawns a new thread per connection (port 7000) |
| `after_server.py` | TCP server — uses ThreadPoolExecutor with fixed pool (port 8000) |
| `client.py` | Simple test client — sends messages, prints echo responses |
| `stress_test.py` | Stress test — launches 50 concurrent clients and measures results |

## How to run

### 1. Start a server (in Terminal 1)

```bash
# Before: thread-per-connection
python before_server.py

# OR After: thread pool
python after_server.py
```

### 2. Connect a client (in Terminal 2)

```bash
python client.py 7000   # Test before_server
# OR
python client.py 8000   # Test after_server
```

### 3. Stress test

Start the server, then run:

```bash
python stress_test.py
# Enter port 7000 or 8000 when prompted
```

## What to observe

**before_server.py:** Each connection spawns a new thread. With 50+ clients,
you'll see high memory usage and potential slowdowns.

**after_server.py:** A fixed pool of threads handles all connections. No new
threads are created — connections are queued. Under stress, it uses far less
memory and maintains higher throughput.

## Key takeaway

Thread pooling (or process pooling) is essential for building scalable servers.
It prevents resource exhaustion and context-switch thrashing by reusing a fixed
number of workers instead of creating one per connection.
