"""
AFTER: Multiple server nodes behind a load balancer.

Requests are distributed across 4 worker nodes. Each node handles
a portion of the load, dramatically increasing throughput.
"""
import time
import random
from queue import Queue
from threading import Thread

REQUESTS = 20
NUM_NODES = 4

def handle_request(req_id: int) -> str:
    """Simulate processing a request (200ms each)."""
    time.sleep(0.2)
    return random.choice(["OK", "OK", "OK", "OK"])  # Rarely fails now

def worker(node_id: int, q: Queue, results: list) -> None:
    """Worker node: pulls requests from the shared queue."""
    while True:
        req_id = q.get()
        if req_id is None:
            q.task_done()
            break
        status = handle_request(req_id)
        print(f"[NODE {node_id}] Request {req_id:2d} → {status}")
        results.append(status)
        q.task_done()

def horizontal_scale() -> None:
    """Distribute requests across multiple nodes via a queue (like a load balancer)."""
    q = Queue()
    for i in range(REQUESTS):
        q.put(i)

    # Add sentinel values to stop workers
    for _ in range(NUM_NODES):
        q.put(None)

    results: list[str] = []
    workers = []
    start = time.time()

    for n in range(NUM_NODES):
        t = Thread(target=worker, args=(n, q, results), daemon=True)
        workers.append(t)
        t.start()

    for w in workers:
        w.join()

    elapsed = time.time() - start
    successes = sum(1 for r in results if r == "OK")
    failures = sum(1 for r in results if r != "OK")

    print(f"\n=== Horizontal Scaling ({NUM_NODES} Nodes) Results ===")
    print(f"Total time: {elapsed:.2f}s")
    print(f"Throughput: {REQUESTS / elapsed:.1f} req/s")
    print(f"Successes: {successes}, Failures: {failures}")
    print(f"Adding more nodes increased throughput ~{NUM_NODES}x!")

if __name__ == "__main__":
    horizontal_scale()
