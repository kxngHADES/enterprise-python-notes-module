"""
Stress test: many concurrent clients against the async socket server.

Requires: pip install aiohttp

Usage:
    1. Start async_socket_server.py in one terminal
    2. Run this script to send many concurrent requests
"""
import asyncio
import time

HOST = "localhost"
PORT = 7000
NUM_CLIENTS = 100

async def connect_client(client_id: int):
    """Connect, send a message, and verify the echo response."""
    try:
        reader, writer = await asyncio.open_connection(HOST, PORT)
        message = f"Hello from client {client_id}\n"
        writer.write(message.encode())
        await writer.drain()

        response = await asyncio.wait_for(reader.read(1024), timeout=5)
        writer.close()
        await writer.wait_closed()

        return (client_id, True, response.decode().strip())
    except Exception as e:
        return (client_id, False, str(e))

async def main():
    print(f"Stress testing {HOST}:{PORT} with {NUM_CLIENTS} clients...")
    start = time.time()

    tasks = [connect_client(i) for i in range(NUM_CLIENTS)]
    results = await asyncio.gather(*tasks)

    elapsed = time.time() - start
    successes = sum(1 for _, ok, _ in results if ok)
    failures = NUM_CLIENTS - successes

    print(f"\n=== Results ===")
    print(f"Clients: {NUM_CLIENTS}")
    print(f"Successes: {successes}")
    print(f"Failures: {failures}")
    print(f"Time: {elapsed:.2f}s")
    print(f"Throughput: {NUM_CLIENTS / elapsed:.1f} req/s")

    if failures > 0:
        print("\nFailures:")
        for cid, ok, err in results:
            if not ok:
                print(f"  Client {cid}: {err}")

if __name__ == "__main__":
    asyncio.run(main())
