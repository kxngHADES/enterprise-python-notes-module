"""
BEFORE: Thread-per-connection TCP server.

Every incoming client connection spawns a NEW thread.
Under heavy load, this exhausts system resources (memory, file descriptors).

Run this, then in another terminal run:
    python client.py
"""
import socket
import threading

HOST = "localhost"
PORT = 7000

class Server:
    def __init__(self, hostname: str, port: int):
        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server.bind((hostname, port))
        self.server.listen(10)
        print(f"[SERVER] Listening on {hostname}:{port}")
        print(f"[SERVER] WARNING: Creating a new thread per connection!")

    def serve_forever(self):
        while True:
            client, addr = self.server.accept()
            print(f"[SERVER] Connection from {addr} — spawning thread")
            t = threading.Thread(
                target=self.handle_client, args=(client,), daemon=True
            )
            t.start()

    def handle_client(self, client: socket.socket):
        print(f"[THREAD-{threading.get_ident()}] Handling client")
        with client:
            while True:
                data = client.recv(1024)
                if not data:
                    break
                msg = data.decode().strip()
                print(f"[THREAD-{threading.get_ident()}] Received: {msg}")
                client.send(f"Echo: {msg}\n".encode())
        print(f"[THREAD-{threading.get_ident()}] Client disconnected")


if __name__ == "__main__":
    server = Server(HOST, PORT)
    server.serve_forever()
