"""
Test client for async_socket_server.py.

Sends messages and shows the echo response.

Usage:
    # Terminal 1:
    python async_socket_server.py

    # Terminal 2:
    python client.py
"""
import socket
import time

HOST = "localhost"
PORT = 7000

def run_client():
    print(f"[CLIENT] Connecting to {HOST}:{PORT}...")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((HOST, PORT))
        print(f"[CLIENT] Connected!")

        messages = ["Hello from AsyncIO!", "How are you?", "Goodbye!"]
        for msg in messages:
            print(f"[CLIENT] Sending: {msg}")
            s.sendall(f"{msg}\n".encode())
            time.sleep(0.5)
            response = s.recv(1024).decode().strip()
            print(f"[CLIENT] Received: {response}")

    print("[CLIENT] Connection closed")

if __name__ == "__main__":
    run_client()
