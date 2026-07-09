"""
BEFORE: Simulating CSS @import — sequential loading.

Each stylesheet loads one after another because @import blocks
until the previous one finishes.
"""
import time

def load_with_import():
    """Simulate CSS @import — each waits for the previous."""
    stylesheets = [
        "reset.css", "layout.css", "buttons.css",
        "forms.css", "modals.css", "theme.css",
    ]
    total_time = 0

    print("BEFORE: CSS @import (sequential loading)")
    print("-" * 50)

    for css in stylesheets:
        load_time = 0.1  # 100ms per file
        time.sleep(load_time)
        total_time += load_time
        print(f"  Loaded {css}: +{load_time*1000:.0f}ms (total: {total_time*1000:.0f}ms)")

    print(f"\nTotal sequential load time: {total_time*1000:.0f}ms")
    print("Problem: Each file loads AFTER the previous one finishes!")
    print("With 6 files, this is 6x slower than parallel loading.")

if __name__ == "__main__":
    load_with_import()
