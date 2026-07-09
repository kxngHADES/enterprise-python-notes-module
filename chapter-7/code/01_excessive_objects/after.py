"""
AFTER: Only passing what's needed — paginated, filtered.

The template only receives a small subset of objects,
dramatically reducing rendering time.
"""
import time

class FakeDB:
    @staticmethod
    def recent(limit=20):
        return [{"id": i, "name": f"Item {i}"} for i in range(limit)]

    @staticmethod
    def count():
        return 10_000

def render_template(objects, template_name, stats=None):
    """Simulate rendering a template with given objects."""
    start = time.time()

    output = f"<html><body><h1>{template_name}</h1>"
    if stats:
        output += f"<p>Total: {stats['total']} | Showing: {len(objects)}</p>"
    output += "<ul>"
    for obj in objects:
        _ = obj["id"]
        _ = obj["name"]
        output += f"<li>{obj['name']}</li>"
    output += "</ul></body></html>"

    elapsed = time.time() - start
    return output, elapsed

def dashboard_after():
    """Render dashboard with only recent objects + pagination."""
    print("AFTER: Passing only 20 recent objects + stats")
    print("-" * 50)

    recent_users = FakeDB.recent(20)
    recent_products = FakeDB.recent(10)
    recent_orders = FakeDB.recent(5)

    stats = {
        "total_users": FakeDB.count(),
        "total_products": FakeDB.count(),
        "total_orders": FakeDB.count(),
    }

    output, elapsed = render_template(recent_users, "users", stats)
    print(f"Users rendering: {elapsed:.3f}s (20 items)")

    output, elapsed = render_template(recent_products, "products")
    print(f"Products rendering: {elapsed:.3f}s (10 items)")

    output, elapsed = render_template(recent_orders, "orders")
    print(f"Orders rendering: {elapsed:.3f}s (5 items)")

    total = elapsed
    print(f"\nTotal time: ~{total*3:.3f}s (35 items total)")
    print("Optimisation: Only 35 objects instead of 30,000!")

if __name__ == "__main__":
    dashboard_after()
