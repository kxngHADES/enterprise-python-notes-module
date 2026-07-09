"""
BEFORE: Process with no IPC — can't get data back from the child.

When a child process finishes, its result is lost because processes don't
share memory. We can see the child printed output, but the main process
cannot receive the HTML data as a value.
"""
from multiprocessing import Process
import urllib.request

URL = 'http://www.w3c.org'

def load_url(url):
    """Fetch URL and print — but can't return data to parent."""
    url_handle = urllib.request.urlopen(url)
    url_data = url_handle.read()
    html_data = url_data.decode('utf-8')
    url_handle.close()
    print(f"[CHILD] Got {len(html_data)} chars of HTML")
    print(f"[CHILD] First 200 chars:\n{html_data[:200]}")
    # This data is lost once the child exits!

if __name__ == '__main__':
    print("[PARENT] Starting child process...")
    loader_process = Process(target=load_url, args=(URL,))
    loader_process.start()
    loader_process.join()

    print("\n[PARENT] Child finished, but I can't access its result.")
    print("[PARENT] The HTML data was printed by the child but is lost to me.")
    print("[PARENT] I need IPC (Pipe/Queue) to receive data from child.")
