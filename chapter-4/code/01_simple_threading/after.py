"""
AFTER: Concurrent counting — both counters run simultaneously.

With threading, both countdowns execute in parallel.
The total time is roughly the time of the longest countdown.
"""
import threading
import time

def count_printer(counter, label):
    for i in range(counter, 0, -1):
        print(f"{label}: {i}")
        time.sleep(0.5)

start = time.time()

thread1 = threading.Thread(target=count_printer, args=(5, "Counter-1"))
thread2 = threading.Thread(target=count_printer, args=(3, "Counter-2"))

print("Starting both threads...")
thread1.start()
thread2.start()

thread1.join()
thread2.join()

print(f"\nTotal time: {time.time() - start:.2f}s")
print("Notice: Both counters ran at the same time — numbers are interleaved!")
print("Total time is ~2.5s (the longer 5-count) instead of ~4s.")
