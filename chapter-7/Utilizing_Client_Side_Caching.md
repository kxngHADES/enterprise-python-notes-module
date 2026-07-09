# Utilizing Client-Side Caching

Caching stores frequently-used resources so the browser doesn't have to
re-fetch them from the server every time.

## Why Enterprise Apps Benefit Most from Caching

| Characteristic | Why It Helps Caching |
|---|---|
| **Slow code changes** | Enterprise codebases change slowly → resources stay valid for long periods |
| **Defined workflows** | Users follow predictable page navigation → same pages visited often |
| **Repeated visitors** | Same employees use the app daily → same resources fetched repeatedly |

```python
# Without caching: 100 page loads = 100 requests for each CSS/JS file
# With caching: 100 page loads = 1 request (cached for subsequent visits)
loads = 100
without_cache = loads * 10  # 10 resources per page
with_cache = 10             # Only first load fetches resources

print(f"Without cache: {without_cache} requests")
print(f"With cache:    {with_cache} requests (99% reduction!)")
```

## Setting Application-Wide Cache Control (Flask)

Flask provides the `@app.after_request` decorator to set cache headers on
**every** response:

```python
# bugzot/application.py
from flask import Flask

app = Flask(__name__)

@app.after_request
def cache_control(response):
    """Set site-wide cache control headers."""
    response.cache_control.max_age = 300    # Cache for 5 minutes
    response.cache_control.public = True     # Allow shared caches (CDN, proxy)
    return response
```

**What these headers do:**

| Header | Value | Meaning |
|---|---|---|
| `Cache-Control: max-age=300` | 300 seconds | Browser can serve the cached response for 5 minutes |
| `Cache-Control: public` | public | Response can be cached by shared caches (CDN, reverse proxy) |
| Combined | `public, max-age=300` | Any cache can store this for up to 5 minutes |

## Setting Request-Level Cache Control

Some pages should **not** be cached publicly (e.g., user profile, dashboard).
Use `make_response()` to build a response with custom headers:

```python
from bugzot.application import app, db
from bugzot.models import User
from flask.views import MethodView
from flask import render_template, request, make_response

class UserListView(MethodView):
    """User list view — private cache only."""

    def get(self):
        page = request.args.get('next_page', 1, type=int)
        users = User.query.paginate(page, 20, False)

        # Build response with make_response()
        resp = make_response(
            render_template('admin/user_list.html',
                          users=users.items,
                          next_page=page + 1)
        )

        # Private: only the user's browser can cache this
        resp.cache_control.public = False
        return resp
```

## Cache Control Strategy Guide

| Content Type | `public` | `max-age` | Rationale |
|---|---|---|---|
| Static files (CSS, JS, images) | `True` | 31536000 (1 year) | Never change; use versioned URLs |
| Public API responses | `True` | 300 (5 min) | Same data for all users |
| User profile page | `False` | 60 (1 min) | User-specific; short cache |
| Dashboard (per-user) | `False` | 0 (no cache) | Real-time data; no caching |
| Login/logout pages | `False` | 0 (no cache) | Security-sensitive |

## Before vs After — Cache Impact

```text
BEFORE (no caching):
  Page load: 10 resources × 200ms = 2000ms
  Server requests: 10 per page load
  Bandwidth: 500 KB per page load

AFTER (with caching):
  First load: 10 resources × 200ms = 2000ms
  Subsequent loads: 0ms (all cached) — instant!
  Server requests: 0 (until cache expires)
  Bandwidth: 0 KB (until cache expires)
```

> **Real-world example:** Facebook's static resources (CSS, JS, images) are
> cached with `max-age=31536000` (1 year). When a developer pushes a change,
> the file URL includes a content hash (e.g., `styles.a3b8c.css`). This means:
> - Browsers cache aggressively (1 year)
> - When the file changes, the URL changes → cache invalidated
> - Users always get the latest version without manual cache-busting
