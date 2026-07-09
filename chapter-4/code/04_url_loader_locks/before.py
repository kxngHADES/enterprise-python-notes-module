"""
BEFORE: Multiple processes writing to a shared file — NO LOCK.

When multiple processes write to the same file simultaneously, their writes
interleave, producing corrupted output.

Run this multiple times — you may see garbled HTML in combinedhtml.txt.
"""
from multiprocessing import Process
import urllib.request

URLS = [
    'http://www.w3c.org',
    'http://www.google.com',
    'http://www.microsoft.com',
    'http://www.wikipedia.org',
]

def load_url(url):
    """Fetch URL and write to shared file — NO lock."""
    url_handle = urllib.request.urlopen(url)
    url_data = url_handle.read()
    url_handle.close()

    # DANGER: Multiple processes write simultaneously → corruption!
    print(f"[{url}] Writing to file...")
    with open("combinedhtml.txt", 'a+', encoding='utf-8') as outfile:
        outfile.write(f"\n=== Content from {url} ===\n")
        outfile.write(url_data.decode('utf-8'))
        outfile.write("\n=== END ===\n")
    print(f"[{url}] Done writing")

if __name__ == '__main__':
    # Clear the file first
    open("combinedhtml.txt", 'w').close()

    processes = [Process(target=load_url, args=(url,)) for url in URLS]
    for p in processes:
        p.start()
    for p in processes:
        p.join()

    print("\nAll processes finished.")
    print("Check combinedhtml.txt — it may be corrupted (mixed-up content).")
    print("Run 'after.py' to see how Lock fixes this.")
