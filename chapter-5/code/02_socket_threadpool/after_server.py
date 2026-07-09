"""
AFTER: ThreadPoolExecutor TCP server.

A fixed pool of threads handles all incoming connections.
No new thread creation overhead — threads are reused.

Run this, then in another terminal run:
    python client.py
"""
from concurrent.futures import ThreadPoolExecutor
import socket
import os

HOST = "localhost"
PORT = 8000
POOL_SIZE = 5 * os.cpu_count()  # Rule of thumb

class Server:
    def __init__(self, hostname: str, port: int, pool_size: int):
        self.executor = ThreadPoolExecutor(max_workers=pool_size)
        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server.bind((hostname, port))
        self.server.listen(10)
        print(f"[SERVER] Listening on {hostname}:{port}")
        print(f"[SERVER] Using ThreadPool with max_workers={pool_size}")

    def serve_forever(self):
        while True:
            client, addr = self.server.accept()
            print(f"[SERVER] Connection from {addr} — submitting to pool")
            self.executor.submit(self.handle_client, client)

    def handle_client(self, client: socket.socket):
        print(f"[POOL-WORKER] Handling client")
        with client:
            while True:
                data = client.recv(1024)
                if not data:
                    break
                msg = data.decode().strip()
                print(f"[POOL-WORKER] Received: {msg}")
                client.send(f"Echo: {msg}\n".encode())
        print(f"[POOL-WORKER] Client disconnected")


if __name__ == "__main__":
    server = Server(HOST, PORT, POOL_SIZE)
    server.serve_forever()
