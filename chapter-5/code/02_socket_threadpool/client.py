"""
Test client for both before_server.py and after_server.py.

Sends multiple messages and shows the echo response.

Usage:
    # Terminal 1: Start before_server or after_server
    python before_server.py   # Port 7000
    # OR
    python after_server.py    # Port 8000

    # Terminal 2: Run client
    python client.py 7000   # Test before_server
    python client.py 8000   # Test after_server
"""
import socket
import sys
import time

def run_client(port: int):
    host = "localhost"
    print(f"[CLIENT] Connecting to {host}:{port}...")

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((host, port))
        print(f"[CLIENT] Connected!")

        messages = ["Hello", "World", "Test", "exit"]

        for msg in messages:
            print(f"[CLIENT] Sending: {msg}")
            s.sendall(f"{msg}\n".encode())
            time.sleep(0.5)
            response = s.recv(1024).decode().strip()
            print(f"[CLIENT] Received: {response}")

    print("[CLIENT] Connection closed")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python client.py <port>")
        print("  e.g., python client.py 7000  (for before_server)")
        print("  e.g., python client.py 8000  (for after_server)")
        sys.exit(1)

    run_client(int(sys.argv[1]))
