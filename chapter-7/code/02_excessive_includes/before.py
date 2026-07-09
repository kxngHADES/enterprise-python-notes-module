"""
BEFORE: Over-modularised template — 12 includes per page load.

Each include requires a file read from disk, increasing rendering time.
"""
import time
import os

def simulate_render(includes):
    """Simulate rendering a template with N includes."""
    start = time.time()

    output = "<html>"
    for inc in includes:
        # Simulate disk I/O for each include
        time.sleep(0.01)  # 10ms per file read
        output += f"\n  <!-- included: {inc} -->"
    output += "\n</html>"

    elapsed = time.time() - start
    return output, elapsed

def before():
    includes = [
        "header.html", "nav/top.html", "nav/sidebar.html",
        "content/heading.html", "content/body/intro.html",
        "content/body/main.html", "content/body/sidebar.html",
        "content/footer/actions.html", "widgets/chat.html",
        "widgets/analytics.html", "footer/scripts.html",
        "footer/close.html",
    ]

    print("BEFORE: 12 includes per page")
    print("-" * 50)
    output, elapsed = simulate_render(includes)
    print(f"Rendered {len(includes)} includes in {elapsed:.3f}s")
    print(f"Average: {elapsed/len(includes)*1000:.1f}ms per include")
    print("Problem: Each include = disk I/O = slow")

if __name__ == "__main__":
    before()
