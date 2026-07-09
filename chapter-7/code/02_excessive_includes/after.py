"""
AFTER: Consolidated templates — 4 includes per page load.

Fewer includes means fewer disk reads, faster rendering.
"""
import time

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

def after():
    includes = [
        "base/header.html",
        "content/page_content.html",
        "widgets/essential.html",
        "base/footer.html",
    ]

    print("AFTER: 4 consolidated includes")
    print("-" * 50)
    output, elapsed = simulate_render(includes)
    print(f"Rendered {len(includes)} includes in {elapsed:.3f}s")
    print(f"Average: {elapsed/len(includes)*1000:.1f}ms per include")
    print(f"Speedup: 3x fewer includes than before")

if __name__ == "__main__":
    after()
