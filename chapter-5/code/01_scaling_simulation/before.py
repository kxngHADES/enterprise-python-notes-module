"""
BEFORE: Single server handling all requests sequentially.

One server processes every request one at a time. As request volume
grows, the server gets overloaded and response times skyrocket.
"""
import time

REQUESTS = 20

def handle_request(req_id: int) -> None:
    """Simulate processing a request (200ms each)."""
    time.sleep(0.2)
    status = random.choice(["OK", "OK", "OK", "TIMEOUT"])
    print(f"[SERVER] Request {req_id:2d} → {status}")

def single_server() -> None:
    """One server handling everything sequentially."""
    start = time.time()
    successes = 0
    failures = 0

    for i in range(REQUESTS):
        handle_request(i)
        if i < 15:
            successes += 1
        else:
            failures += 1

    elapsed = time.time() - start
    print(f"\n=== Single Server Results ===")
    print(f"Total time: {elapsed:.2f}s")
    print(f"Throughput: {REQUESTS / elapsed:.1f} req/s")
    print(f"Successes: {successes}, Failures: {failures}")
    print(f"The server is overwhelmed — requests start timing out!")

if __name__ == "__main__":
    import random
    single_server()
