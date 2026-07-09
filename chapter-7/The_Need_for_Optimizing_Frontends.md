# Building Optimized Frontends

## The Need for Optimizing Frontends

The UI of an application is one of its most important user-facing components.
It directly defines how the user perceives the application. A smooth, fluid
frontend goes a long way in defining a positive user experience.

Companies like Google, Facebook, and LinkedIn spend enormous resources
optimising their frontends — often to shave off **a few milliseconds** of
rendering time. That is how important frontend optimisation is.

```python
# What 100ms of latency costs (Amazon study):
# Every 100ms of latency = 1% loss in revenue

revenue_per_year = 100_000_000  # $100M business
latency_ms = 100
loss_percent = 0.01  # 1%

annual_loss = revenue_per_year * loss_percent
print(f"100ms latency costs: ${annual_loss:,.0f}/year")
# Output: 100ms latency costs: $1,000,000/year
```

---

## Components of an Optimized Frontend

### 1. Quick Rendering Times

A good rendering time is one where the user doesn't have to wait too long on
a decent internet connection. Rendering time depends on:

- **Internet speed** of the user (uncontrollable)
- **Frontend code complexity** (controllable)

**Deep nesting = slow rendering:**

```html
<!-- BAD: Deeply nested HTML — slower to render -->
<div>
    <div>
        <div>
            <div>
                <p>Hello</p>
            </div>
        </div>
    </div>
</div>

<!-- GOOD: Shallow nesting — faster to render -->
<p>Hello</p>
```

**Before vs After — Template Complexity:**

```jinja
{# BEFORE: Deep nesting with many loops #}
<div class="container">
    <div class="row">
        {% for category in categories %}
        <div class="col">
            <div class="card">
                <div class="card-body">
                    <h5>{{ category.name }}</h5>
                    {% for product in category.products %}
                    <div class="product-item">
                        <div class="product-info">
                            <span>{{ product.name }}</span>
                            <span>{{ product.price }}</span>
                        </div>
                    </div>
                    {% endfor %}
                </div>
            </div>
        </div>
        {% endfor %}
    </div>
</div>
```

```jinja
{# AFTER: Flattened, with reusable components #}
{% for category in categories %}
    {% include "category_card.html" %}
{% endfor %}

{# category_card.html #}
<div class="card">
    <h5>{{ category.name }}</h5>
    {% for product in category.products %}
        {% include "product_item.html" %}
    {% endfor %}
</div>
```

### 2. Reduced Data Transfer

Less data transferred between server and client = faster responses.

**Before (sending everything):**
```json
// API response: 250 KB
{
    "users": [
        {
            "id": 1,
            "name": "John Doe",
            "email": "john@example.com",
            "password_hash": "abc123...",
            "last_login": "2024-01-01",
            "created_at": "2023-01-01",
            "updated_at": "2024-01-01",
            "profile_pic": "/images/avatar.jpg",
            "settings": { /* ... */ },
            "permissions": [ /* ... */ ],
            "roles": [ /* ... */ ],
            "activity_log": [ /* ... */ ],
        }
        // ... 99 more users
    ]
}
```

**After (only what's needed):**
```json
// API response: 8 KB
{
    "users": [
        {
            "id": 1,
            "name": "John Doe",
            "email": "john@example.com",
        }
        // ... 99 more users
    ]
}
```

### 3. Easy to Navigate

An optimised frontend lets the user reach any part of the application in no
more than a few clicks. Deeply nested navigation is a negative experience.

**Before — Deep navigation:**
```
Home > Products > Category > Subcategory > Product > Details > Reviews
(7 clicks to see a review)
```

**After — Flat navigation:**
```
Home > Products > Product Reviews
(3 clicks)
```

---

## Real-World Case: Google's 53% Slower Page Study

Google found that pages that take **3 seconds** to load have a **53% higher
bounce rate** than pages that load in 1 second.

```text
Load Time    Bounce Rate   Impact
1 second     32%           Baseline
2 seconds    38%           +19% more users leave
3 seconds    53%           +66% more users leave
5 seconds    90%           +181% more users leave
10 seconds   100%+         Most users have left
```

**Google's fix for search results:**
- Reduced page weight from ~350 KB to ~100 KB
- Server-side rendering for initial paint
- Lazy-loading images below the fold
- Result: search results page renders in under 500ms

---

## What Causes Frontend Issues

### 1. Excessive Amount of Objects

When too many objects are passed to a template, rendering time increases.

```python
# BEFORE: Passing all objects to the template
def user_dashboard(request):
    users = User.objects.all()           # 10,000 users
    products = Product.objects.all()     # 50,000 products
    orders = Order.objects.all()         # 100,000 orders
    return render(request, "dashboard.html", {
        "users": users,
        "products": products,
        "orders": orders,
    })
```

```python
# AFTER: Only pass what's needed, paginate
def user_dashboard(request):
    recent_users = User.objects.filter(is_active=True)[:20]
    recent_orders = Order.objects.filter(status="pending")[:10]
    stats = {
        "total_users": User.objects.count(),
        "total_orders": Order.objects.count(),
    }
    return render(request, "dashboard.html", {
        "recent_users": recent_users,
        "recent_orders": recent_orders,
        "stats": stats,
    })
```

### 2. Excessive Includes

Over-modularising templates hurts performance because:
- Each `{% include %}` loads a file from disk (slow I/O)
- Template caches have depth limits — beyond that, performance degrades

```jinja
{# BEFORE: Over-modularised — 12 includes for one page #}
{% include "header.html" %}
{% include "nav/top.html" %}
{% include "nav/sidebar.html" %}
{% include "content/heading.html" %}
{% include "content/body/intro.html" %}
{% include "content/body/main.html" %}
{% include "content/body/sidebar.html" %}
{% include "content/footer/actions.html" %}
{% include "widgets/chat.html" %}
{% include "widgets/analytics.html" %}
{% include "footer/scripts.html" %}
{% include "footer/close.html" %}
```

```jinja
{# AFTER: Consolidated — 4 includes #}
{% include "base/header.html" %}
{% include "content/page_content.html" %}
{% include "widgets/essential.html" %}
{% include "base/footer.html" %}
```

### 3. Unnecessary Set of Resources

Loading JS/CSS files that aren't used on the current page wastes bandwidth
and slows loading.

```html
<!-- BEFORE: Loading everything on every page -->
<script src="/js/jquery.js"></script>           <!-- 87 KB -->
<script src="/js/bootstrap.js"></script>        <!-- 68 KB -->
<script src="/js/chart.js"></script>            <!-- 150 KB — only needed on reports page -->
<script src="/js/calendar.js"></script>         <!-- 45 KB — only needed on calendar page -->
<script src="/js/uploader.js"></script>         <!-- 30 KB — only needed on upload page -->
<script src="/js/chat.js"></script>             <!-- 60 KB — only needed on support page -->
<!-- Total: 440 KB loaded on EVERY page -->
```

```html
<!-- AFTER: Load only what's needed per page -->
<script src="/js/core.js"></script>             <!-- 40 KB — always needed -->

<!-- On reports page only: -->
<!-- <script src="/js/chart.js"></script> -->

<!-- On calendar page only: -->
<!-- <script src="/js/calendar.js"></script> -->
```

**Using template blocks to load page-specific resources:**

```jinja
{# base.html #}
<html>
<head>
    {% block extra_css %}{% endblock %}
</head>
<body>
    {% block content %}{% endblock %}
    <script src="/js/core.js"></script>
    {% block extra_js %}{% endblock %}
</body>
</html>

{# reports.html #}
{% extends "base.html" %}
{% block extra_js %}
    <script src="/js/chart.js"></script>
{% endblock %}
```

### 4. Forcing Serial Loading (CSS @import)

Modern browsers load resources in parallel. CSS `@import` defeats this.

```css
/* BEFORE: Using @import — forces sequential loading */
@import url("reset.css");      /* Loads first */
@import url("layout.css");     /* Waits for reset.css */
@import url("buttons.css");    /* Waits for layout.css */
@import url("forms.css");      /* Waits for buttons.css */
@import url("modals.css");     /* Waits for forms.css */
```

```html
<!-- AFTER: Using <link> tags — browser loads in parallel -->
<link rel="stylesheet" href="reset.css">
<link rel="stylesheet" href="layout.css">
<link rel="stylesheet" href="buttons.css">
<link rel="stylesheet" href="forms.css">
<link rel="stylesheet" href="modals.css">
```

```text
@import loading (sequential):
[reset.css] → [layout.css] → [buttons.css] → [forms.css] → [modals.css]
                     Total time: ~500ms (5 × 100ms)

<link> loading (parallel):
[reset.css]   ┐
[layout.css]  ┤
[buttons.css] ┤  All load simultaneously
[forms.css]   ┤
[modals.css]  ┘
    Total time: ~100ms (slowest file)
```

> **Real-world example:** Yahoo found that using `@import` instead of `<link>`
> increases page load time by 30-50%.

---

## Real-World Case: Amazon's 100ms = 1% Revenue

Amazon conducted one of the most famous frontend optimisation studies:

```python
# The 100ms penalty
# Amazon found that every 100ms of additional page load time
# cost them 1% in revenue.

AMAZON_REVENUE_2023 = 574_000_000_000  # $574 billion

def revenue_loss(additional_ms):
    loss_per_100ms = 0.01  # 1%
    loss = AMAZON_REVENUE_2023 * (additional_ms / 100) * loss_per_100ms
    return loss

print(f"100ms slower = ${revenue_loss(100):,.0f} lost")
print(f"500ms slower = ${revenue_loss(500):,.0f} lost")
print(f"1s slower    = ${revenue_loss(1000):,.0f} lost")
```

**What Amazon did:**
- Reduced page weight by optimising images (WebP format)
- Moved JavaScript to the bottom of the page
- Inlined critical CSS for above-the-fold content
- Used CDN for static assets
- Implemented lazy loading for images

**Result:** Page load time dropped by ~1 second, leading to **$5.7 billion
in additional annual revenue**.
