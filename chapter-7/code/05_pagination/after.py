"""
AFTER: Paginated — loading only 20 records at a time.

Simulates SQLAlchemy's paginate() with 20 records per page.
"""
import time

class FakeDB:
    """Simulate a database with 10,000 users (but only fetch 20)."""
    TOTAL = 10_000

    @staticmethod
    def paginate(page=1, per_page=20):
        # Simulate fast indexed query (LIMIT + OFFSET)
        time.sleep(0.05)
        start = (page - 1) * per_page
        end = start + per_page
        users = [{"id": i, "username": f"user_{i}", "email": f"user_{i}@test.com", "status": "active"}
                 for i in range(start, min(end, FakeDB.TOTAL))]
        return users, FakeDB.TOTAL

def render_template(users):
    """Simulate template rendering with only 20 users."""
    start = time.time()
    html = "<table>\n"
    for u in users:
        html += f"<tr><td>{u['username']}</td><td>{u['email']}</td><td>{u['status']}</td></tr>\n"
    html += "</table>\n"
    html += '<a href="?next_page=2">Next Page</a>'
    elapsed = time.time() - start
    return html, elapsed

def after():
    print("AFTER: Paginated — 20 records per page")
    print("=" * 50)

    page = 1
    per_page = 20

    print(f"Querying database (page {page}, {per_page} per page)...")
    db_start = time.time()
    users, total = FakeDB.paginate(page, per_page)
    db_elapsed = time.time() - db_start
    print(f"  DB query: {db_elapsed:.3f}s — Loaded {len(users)} of {total} total records")

    print("Rendering template...")
    html, render_elapsed = render_template(users)
    page_size_kb = len(html.encode('utf-8')) / 1024
    print(f"  Rendering: {render_elapsed:.4f}s")
    print(f"  Page size: {page_size_kb:.1f} KB")

    total_pages = (total + per_page - 1) // per_page
    print(f"\nTotal time: {db_elapsed + render_elapsed:.3f}s")
    print(f"Total pages: {total_pages}")
    print("Optimisation: Only 20 records loaded instead of 10,000!")
    print(f"Improvement: {(10_000 / per_page):.0f}x less data per page")

if __name__ == "__main__":
    after()
