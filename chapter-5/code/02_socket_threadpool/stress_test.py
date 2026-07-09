"""
Stress test to compare thread-per-connection vs thread pool.

Spawns 50 concurrent clients connecting to the server.
Counts how many connections succeed and how long it takes.

Usage:
    1. Start before_server or after_server in one terminal
    2. Run this script to compare performance
"""
import socket
import threading
import time
import sys

NUM_CLIENTS = 50

def connect_client(client_id: int, port: int, results: list):
    """Try to connect, send a message, and receive echo."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(5)
            s.connect(("localhost", port))
            s.sendall(f"Hello from client {client_id}\n".encode())
            response = s.recv(1024).decode().strip()
            results.append((client_id, True, response))
    except Exception as e:
        results.append((client_id, False, str(e)))

def stress_test(port: int, label: str):
    """Launch many concurrent clients and measure results."""
    results: list = []
    threads = []
    start = time.time()

    for i in range(NUM_CLIENTS):
        t = threading.Thread(
            target=connect_client, args=(i, port, results), daemon=True
        )
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    elapsed = time.time() - start
    successes = sum(1 for _, ok, _ in results if ok)
    failures = NUM_CLIENTS - successes

    print(f"\n=== {label} ===")
    print(f"Clients: {NUM_CLIENTS}")
    print(f"Successes: {successes}")
    print(f"Failures: {failures}")
    print(f"Time: {elapsed:.2f}s")
    print(f"Throughput: {NUM_CLIENTS / elapsed:.1f} req/s")

    if failures > 0:
        print("\nSample failures:")
        for cid, ok, err in results:
            if not ok:
                print(f"  Client {cid}: {err}")


if __name__ == "__main__":
    print("STRESS TEST: Thread-per-Connection vs ThreadPool")
    print("=" * 50)
    print()
    print("Make sure to run one of these in another terminal:")
    print("  python before_server.py   (Port 7000)")
    print("  python after_server.py    (Port 8000)")
    print()
    port = input("Enter port to test (7000 or 8000): ").strip()

    label = "Thread-per-Connection" if port == "7000" else "ThreadPool"
    stress_test(int(port), label)
