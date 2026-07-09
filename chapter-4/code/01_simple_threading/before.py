"""
BEFORE: Sequential counting — one counter finishes before the next starts.

Without concurrency, each countdown runs one after another.
The total time is the sum of all countdowns.
"""
import time

def count_printer(counter, label):
    for i in range(counter, 0, -1):
        print(f"{label}: {i}")
        time.sleep(0.5)

start = time.time()

count_printer(5, "Counter-1")
count_printer(3, "Counter-2")

print(f"\nTotal time: {time.time() - start:.2f}s")
print("Notice: Counter-2 didn't start until Counter-1 finished completely.")
