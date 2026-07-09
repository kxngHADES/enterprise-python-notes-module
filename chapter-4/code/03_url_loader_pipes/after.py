"""
AFTER: Process with Pipe — child sends data back to parent.

The Pipe() provides a communication channel: the child sends HTML data
through the pipe, and the parent receives it. This is Inter-Process
Communication (IPC).
"""
from multiprocessing import Process, Pipe
import urllib.request

URL = 'http://www.w3c.org'

def load_url(url, pipe_conn):
    """Fetch URL and send HTML back through the pipe."""
    url_handle = urllib.request.urlopen(url)
    url_data = url_handle.read()
    html_data = url_data.decode('utf-8')
    url_handle.close()
    print(f"[CHILD] Sending {len(html_data)} chars of HTML through pipe...")
    pipe_conn.send(html_data)    # Send result to parent
    pipe_conn.close()            # Signal that we're done sending

if __name__ == '__main__':
    # Create a pipe: returns (parent_end, child_end)
    parent_pipe, child_pipe = Pipe()

    print("[PARENT] Starting child process with pipe...")
    loader_process = Process(target=load_url, args=(URL, child_pipe))
    loader_process.start()

    # Receive data from child through the pipe (blocks until data arrives)
    print("[PARENT] Waiting to receive data from child...")
    html_data = parent_pipe.recv()
    print(f"[PARENT] Received {len(html_data)} chars through pipe!")
    print(f"[PARENT] First 200 chars:\n{html_data[:200]}")

    loader_process.join()
    print("[PARENT] Done — data successfully transferred from child via Pipe!")
