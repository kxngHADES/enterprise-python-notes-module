"""
BEFORE: Loading ALL records — no pagination.

Simulates what happens when you pass 10,000 records to a template:
- Huge memory usage
- Slow database query
- Massive page size
- Terrible user experience
"""
import time

class FakeDB:
    """Simulate a database with 10,000 users."""
    @staticmethod
    def all():
        # Simulate slow DB query
        time.sleep(2)
        return [{"id": i, "username": f"user_{i}", "email": f"user_{i}@test.com", "status": "active"} for i in range(10_000)]

def render_template(users):
    """Simulate template rendering with ALL users."""
    start = time.time()
    html = "<table>\n"
    for u in users:
        html += f"<tr><td>{u['username']}</td><td>{u['email']}</td><td>{u['status']}</td></tr>\n"
    html += "</table>"
    elapsed = time.time() - start
    return html, elapsed

def before():
    print("BEFORE: No Pagination — Loading 10,000 records")
    print("=" * 50)

    print("Querying database...")
    db_start = time.time()
    users = FakeDB.all()
    db_elapsed = time.time() - db_start
    print(f"  DB query: {db_elapsed:.2f}s — Loaded {len(users)} records")

    print("Rendering template...")
    html, render_elapsed = render_template(users)
    page_size_kb = len(html.encode('utf-8')) / 1024
    print(f"  Rendering: {render_elapsed:.3f}s")
    print(f"  Page size: {page_size_kb:.1f} KB")

    print(f"\nTotal time: {db_elapsed + render_elapsed:.2f}s")
    print("Problem: 10,000 records = 2s DB + slow rendering + huge page!")

if __name__ == "__main__":
    before()
