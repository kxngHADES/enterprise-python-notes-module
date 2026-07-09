"""
AFTER: Simulating <link> tags — parallel loading.

All stylesheets load simultaneously. Total time = time of the slowest file.
"""
import time
import threading

loaded_files = []

def load_file(filename, duration):
    """Simulate loading a CSS file."""
    time.sleep(duration)
    loaded_files.append(filename)

def load_with_link():
    """Simulate <link> tags — all load in parallel."""
    stylesheets = [
        ("reset.css", 0.10),
        ("layout.css", 0.08),
        ("buttons.css", 0.12),
        ("forms.css", 0.09),
        ("modals.css", 0.11),
        ("theme.css", 0.07),
    ]

    print("AFTER: CSS <link> tags (parallel loading)")
    print("-" * 50)

    start = time.time()
    threads = []

    for css, duration in stylesheets:
        t = threading.Thread(target=load_file, args=(css, duration))
        threads.append(t)
        t.start()
        print(f"  Started loading {css} ({duration*1000:.0f}ms)")

    for t in threads:
        t.join()

    total_time = time.time() - start
    print(f"\nTotal parallel load time: {total_time*1000:.0f}ms")
    print("Optimisation: All files loaded simultaneously!")
    print(f"Total = time of the slowest file ({max(d for _, d in stylesheets)*1000:.0f}ms)")
    print(f"Speedup vs sequential: ~{sum(d for _, d in stylesheets)/total_time:.0f}x")

if __name__ == "__main__":
    load_with_link()
