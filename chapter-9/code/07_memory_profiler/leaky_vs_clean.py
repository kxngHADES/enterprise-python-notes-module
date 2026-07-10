from memory_profiler import profile

def process(item):
    """Simulate processing an item."""
    _ = item["data"]

@profile
def leaky_function():
    cache = []
    for i in range(10000):
        cache.append({"id": i, "data": "x" * 1000})
    return cache

@profile
def clean_function():
    for i in range(10000):
        item = {"id": i, "data": "x" * 1000}
        process(item)

if __name__ == '__main__':
    print("=== Leaky function ===")
    leaky_function()
    print("\n=== Clean function ===")
    clean_function()
