"""
BEFORE: Passing ALL objects to the template — slows rendering.

Simulates a view that passes thousands of unnecessary objects
to the template, causing slow response times.
"""
import time

# Simulated database
class FakeDB:
    @staticmethod
    def all():
        return [{"id": i, "name": f"Item {i}"} for i in range(10_000)]

def render_template(objects, template_name):
    """Simulate rendering a template with given objects."""
    start = time.time()

    # Simulate template processing overhead
    output = f"<html><body><h1>{template_name}</h1><ul>"
    for obj in objects:
        # Simulate template variable resolution
        _ = obj["id"]
        _ = obj["name"]
        output += f"<li>{obj['name']}</li>"
    output += "</ul></body></html>"

    elapsed = time.time() - start
    return output, elapsed

def dashboard_before():
    """Render dashboard with ALL objects."""
    print("BEFORE: Passing 10,000 objects to template")
    print("-" * 50)

    users = FakeDB.all()
    products = FakeDB.all()
    orders = FakeDB.all()

    output, elapsed = render_template(users, "users")
    print(f"Users rendering: {elapsed:.3f}s")

    output, elapsed = render_template(products, "products")
    print(f"Products rendering: {elapsed:.3f}s")

    output, elapsed = render_template(orders, "orders")
    print(f"Orders rendering: {elapsed:.3f}s")

    total = elapsed  # last one
    print(f"\nTotal time: ~{total*3:.3f}s (3 full datasets)")
    print("Problem: Template is processing 30,000 objects!")

if __name__ == "__main__":
    dashboard_before()
