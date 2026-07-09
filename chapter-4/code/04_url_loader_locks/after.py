"""
AFTER: Multiple processes writing to a shared file — WITH LOCK.

The Lock ensures only one process writes to the file at a time.
Other processes wait until the lock is released.
"""
from multiprocessing import Process, Lock
import urllib.request

URLS = [
    'http://www.w3c.org',
    'http://www.google.com',
    'http://www.microsoft.com',
    'http://www.wikipedia.org',
]

def load_url(url, lock):
    """Fetch URL and write to shared file — protected by Lock."""
    url_handle = urllib.request.urlopen(url)
    url_data = url_handle.read()
    url_handle.close()

    # Acquire lock — only one process at a time past this point
    lock.acquire()
    try:
        print(f"[{url}] Acquired lock — writing to file...")
        with open("combinedhtml.txt", 'a+', encoding='utf-8') as outfile:
            outfile.write(f"\n=== Content from {url} ===\n")
            outfile.write(url_data.decode('utf-8'))
            outfile.write("\n=== END ===\n")
    finally:
        lock.release()   # Always release!
    print(f"[{url}] Released lock")

if __name__ == '__main__':
    # Clear the file first
    open("combinedhtml.txt", 'w').close()

    lock = Lock()
    processes = [Process(target=load_url, args=(url, lock)) for url in URLS]
    for p in processes:
        p.start()
    for p in processes:
        p.join()

    print("\nAll processes finished with Lock protection.")
    print("Check combinedhtml.txt — content should be clean and sequential.")
    print("Each URL's content is written fully before the next one starts.")
