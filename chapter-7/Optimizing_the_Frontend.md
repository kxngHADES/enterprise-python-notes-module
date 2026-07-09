# Optimizing the Frontend

Now that we understand the problems, let's look at solutions to make
frontends fast and responsive in an enterprise environment.

---

## Optimizing Resources — Pagination

### The Problem

Loading **all** records into a template is unsustainable at scale:

```python
# BEFORE: Loading EVERYTHING
def user_list():
    users = User.query.all()  # Loads 1 million rows!
    return render_template("user_list.html", users=users)
```

```html
<!-- Template loops over ALL records -->
<table>
{% for user in users %}
<tr>
    <td>{{ user.username }}</td>
    <td>{{ user.email }}</td>
    <td>{{ user.status }}</td>
</tr>
{% endfor %}
</table>
```

**Three problems with this approach:**
1. **Slow database queries** — loading 1M records at once is very slow
2. **CPU-intensive decoding** — the template engine must decode every object
3. **Large page size** — transferring millions of records over the network is
   slow and wastes bandwidth

### The Solution: Pagination

Pagination loads only a **subset** of records per page.

```python
# AFTER: Paginated view
from flask.views import MethodView
from flask import render_template, request

class UserListView(MethodView):
    """Paginated user list view."""

    def get(self):
        page = request.args.get('next_page', 1, type=int)
        # SQLAlchemy's paginate() — only loads ONE page's worth of data
        users = User.query.paginate(page=page, per_page=20, error_out=False)

        return render_template(
            'admin/user_list.html',
            users=users.items,           # Only 20 records
            total_records=users.total,   # Total count (for display)
            next_page=page + 1           # For "Next Page" link
        )
```

```html
<!-- AFTER: Paginated template -->
<table>
{% for user in users %}
<tr>
    <td>{{ user.username }}</td>
    <td>{{ user.email }}</td>
    <td>{{ user.status }}</td>
</tr>
{% endfor %}
</table>

<!-- Simple pagination link -->
<a href="{{ url_for('admin_user_list', next_page=next_page) }}">Next Page</a>
```

### SQLAlchemy `paginate()` Parameters

| Parameter | Type | Description |
|---|---|---|
| `page` | int | Page number (starts at 1) |
| `per_page` | int | Number of records per page |
| `error_out` | bool | If `True`, raises 404 when page is out of range |

**Returned Pagination Object Properties:**

| Property | Description |
|---|---|
| `.items` | Records for the current page |
| `.total` | Total number of records |
| `.pages` | Total number of pages |
| `.page` | Current page number |
| `.has_next` | `True` if there's a next page |
| `.has_prev` | `True` if there's a previous page |
| `.next_num` | Next page number |
| `.prev_num` | Previous page number |

### Before vs After Comparison

| Aspect | 1M Records (Before) | 20 Records/Page (After) |
|---|---|---|
| DB query time | ~5-10 seconds | ~50ms |
| Template rendering | ~2-3 seconds | ~5ms |
| Page size | ~500 MB | ~10 KB |
| Memory usage | Very high | Minimal |
| User experience | Unusable | Fast and responsive |

> **Real-world example:** Every major web application uses pagination. Google
> Search shows 10 results per page. Reddit shows 25 posts. Twitter shows 200
> tweets per "page" in its API. Pagination is the standard solution for
> displaying large datasets.

---

## Fetching CSS in Parallel

### The Wrong Way: CSS @import

```css
/* main.css — uses @import (SEQUENTIAL) */
@import url("css/reset.css");
@import url("css/responsive.css");
@import url("css/grid.css");
```

When you use `@import`, the browser must:
1. Load `main.css`
2. Parse it → find `@import` → load `reset.css`
3. Parse `reset.css` → find nothing → go back to `main.css`
4. Find next `@import` → load `responsive.css`
5. Continue... **Each file waits for the previous one.**

### The Right Way: HTML `<link>` Tags

```html
<!-- Using <link> tags (PARALLEL) -->
<link rel="stylesheet" href="css/main.css" />
<link rel="stylesheet" href="css/reset.css" />
<link rel="stylesheet" href="css/responsive.css" />
<link rel="stylesheet" href="css/grid.css" />
```

With `<link>` tags, the browser:
1. Sees all 4 stylesheets in the HTML head
2. Fires off **4 simultaneous requests** to the server
3. All files download in parallel

```text
Loading with @import:
[main.css] → [reset.css] → [responsive.css] → [grid.css]
                  Total: ~400ms (4 × 100ms)

Loading with <link>:
[main.css] ┐
[reset.css] ┤  All at once
[responsive.css] ┘ Total: ~100ms (slowest file)
[grid.css] ┘
```

**Additional benefit:** Most modern browsers don't block page rendering while
waiting for `<link>` stylesheets. They render the page immediately and apply
styles as they arrive — **progressive rendering**.

---

## Bundling JavaScript

### The Problem: Too Many HTTP Requests

Every additional script tag means an extra HTTP request:
- DNS lookup
- TCP handshake
- TLS negotiation (if HTTPS)
- Request/response round trip
- Network latency adds up

```html
<!-- BEFORE: 6 separate script tags → 6 HTTP requests -->
<script src="js/jquery.js"></script>
<script src="js/image-loader.js"></script>
<script src="js/slideshow.js"></script>
<script src="js/input-validator.js"></script>
<script src="js/analytics.js"></script>
<script src="js/chat.js"></script>
<!-- Each request has ~50-200ms of network latency overhead -->
<!-- Total latency overhead: 300-1200ms -->
```

### The Solution: Bundle into One File

Combine all JS files into a single bundle using a tool like **Browserify**,
**Webpack**, or **Rollup**:

```bash
# Browserify: bundle multiple JS files into one
browserify jquery.js image-loader.js slideshow.js input-validator.js \
           analytics.js chat.js > bundle.js
```

```html
<!-- AFTER: Single bundle → 1 HTTP request -->
<script type="text/javascript" src="js/bundle.js"></script>
```

### Trade-off: First Visit vs Subsequent Visits

| Visit | Bundle Size | Experience |
|---|---|---|
| **First visit** | Larger single file (~200 KB) | Slightly slower initial load |
| **Subsequent visits** | Served from browser cache | **Much faster** — zero HTTP requests for scripts |

```text
Before (6 separate files):
  First visit: 6 × (latency + download) = 6 × 200ms = 1200ms
  Subsequent: 6 cache checks (304s) = 6 × 100ms = 600ms

After (1 bundle):
  First visit: 1 × (latency + download) = 1 × 500ms = 500ms
  Subsequent: 1 cache check = 1 × 50ms = 50ms
```

### Modern Bundling with Webpack

While Browserify was popular for its simplicity, **Webpack** is now the
industry standard:

```javascript
// webpack.config.js
const path = require('path');

module.exports = {
    entry: './src/index.js',        // Entry point
    output: {
        path: path.resolve(__dirname, 'dist'),
        filename: 'bundle.js',       // Single output bundle
    },
    mode: 'production',              // Minifies the output
};
```

### Same Principle for CSS

Just like JavaScript, CSS files can also be bundled:

```bash
# Before bundling:
# <link rel="stylesheet" href="reset.css">
# <link rel="stylesheet" href="layout.css">
# <link rel="stylesheet" href="theme.css">

# After bundling with a tool like Gulp or Webpack:
# <link rel="stylesheet" href="bundle.css">
```

> **Real-world example:** LinkedIn reduced their page load time by 50% by
> bundling and minifying their JavaScript. They went from 30+ separate script
> files to 2-3 bundles, dramatically reducing HTTP request overhead.
