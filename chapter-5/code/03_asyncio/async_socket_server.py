"""
AFTER: AsyncIO-based TCP socket server.

A single-threaded event loop handles all client connections.
No threads per connection — much more scalable.

Run this, then in another terminal:
    python client.py
"""
import asyncio

HOST = "localhost"
PORT = 7000

class MessageProtocol(asyncio.Protocol):
    """Handle incoming client connections asynchronously."""

    def connection_made(self, transport):
        peername = transport.get_extra_info("peername")
        print(f"[SERVER] Connection from {peername}")
        self.transport = transport

    def data_received(self, data):
        message = data.decode().strip()
        print(f"[SERVER] Received: {message}")
        self.transport.write(f"Echo: {message}\n".encode())

    def connection_lost(self, exc):
        print(f"[SERVER] Client disconnected")


async def main():
    loop = asyncio.get_running_loop()
    server = await loop.create_server(MessageProtocol, HOST, PORT)
    print(f"AsyncIO server listening on {HOST}:{PORT}")
    print("Single-threaded event loop handling all connections!")

    async with server:
        await server.serve_forever()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nServer shut down.")
