# Building Optimized Frontends

## [The need for optimizing frontends](The_Need_for_Optimizing_Frontends.md)

- The UI is one of the most important user-facing components — it defines user perception
- Companies like Google, Facebook, LinkedIn spend huge resources shaving off milliseconds of rendering time
- A smooth, fluid frontend = positive user experience

### [Components of an optimized frontend](The_Need_for_Optimizing_Frontends.md#components-of-an-optimized-frontend)

- **Quick rendering times** — reduce page load time; depends on internet speed AND frontend code complexity
  - Deeply nested HTML takes longer to render than shallow structures
- **Reduced data transfer** — minimise data sent between server and client → faster responses
- **Easy to navigate** — user should reach any part of the app in a few clicks
  - Deeply nested navigation is a negative UX experience

### [What causes frontend issues](The_Need_for_Optimizing_Frontends.md#what-causes-frontend-issues)

- **Excessive objects** — too many objects passed to a template → slow rendering
- **Excessive includes** — over-modularised templates → each include loads a file from disk (slow)
  - Template caches have depth limits; after that, performance degrades
- **Unnecessary resources** — loading JS/CSS files not used on the current page → wastes bandwidth, slows load
- **Serial loading** — e.g., CSS `@import` forces sequential loading instead of browser's parallel loading
  - Browsers optimised for parallel resource loading; CSS imports defeat this


## [Optimizing the frontend](Optimizing_the_Frontend.md)

### [Optimizing resources — Pagination](Optimizing_the_Frontend.md#optimizing-resources--pagination)

- Loading 1M+ records into a template kills performance: slow DB query + CPU-intensive decoding + huge page size
- **Solution:** pagination — load only a subset of records per page
- **SQLAlchemy:** `User.query.paginate(page, per_page, error_out)` returns a pagination object
  - `paginate.total` = total record count
  - `paginate.items` = records for current page
- Template: loop over `paginate.items` + "Next Page" link with `?next_page=N`

### [Fetching CSS in parallel](Optimizing_the_Frontend.md#fetching-css-in-parallel)

- Use `<link rel="stylesheet">` tags instead of CSS `@import`
- Browsers load `<link>` resources **in parallel** (multiple simultaneous requests)
- `@import` forces **sequential** loading — each waits for the previous
- Also: browsers can render the page before all CSS arrives (progressive rendering)

### [Bundling JavaScript](Optimizing_the_Frontend.md#bundling-javascript)

- Multiple JS files = multiple HTTP requests = network latency overhead
- **Solution:** bundle all JS into a single file with a tool like **Browserify** or **Webpack**
- `browserify jquery.js image-loader.js slideshow.js > bundle.js`
- Include with single `<script src="js/bundle.js"></script>`
- First visit may be slower (larger single file), but **cached** subsequent loads are much faster
- Same technique works for bundling CSS files



## [Utilizing client-side caching](Utilizing_Client_Side_Caching.md)

- Enterprise apps are ideal for caching: code changes slowly, defined workflows, repeated visitors
- **Client-side caching** stores resources in the browser — avoids re-fetching unchanged files
- Benefits: faster page loads, reduced network usage, lower server load

### [Setting application-wide cache control](Utilizing_Client_Side_Caching.md#setting-application-wide-cache-control-flask)

- **Flask:** use `@app.after_request` decorator to set cache headers on every response
- `response.cache_control.max_age = 300` — cache for 5 minutes (300 seconds)
- `response.cache_control.public = True` — shared cache (CDNs, proxies can cache)

### [Setting request-level cache control](Utilizing_Client_Side_Caching.md#setting-request-level-cache-control)

- Use `make_response(render_template(...))` to build a response object
- Set `resp.cache_control.public = False` for private pages (user profiles, dashboards)
- Static files can have longer `max_age`; dynamic pages shorter or private



## [Utilizing web storage](Utilizing_Web_Storage.md)

- Cookies have limits: 4 KB max, sent with every request
- **Web Storage (HTML5)** provides 10 MB, no network overhead, simple key-value API
- **`localStorage`** — persists across browser restarts; data stays until explicitly removed
- **`sessionStorage`** — cleared when tab/browser closes; per-session data

### [Working with local web storage](Utilizing_Web_Storage.md#working-with-local-web-storage)

- **`localStorage.setItem(key, value)`** — store a value
- **`localStorage.getItem(key)`** — retrieve a value (returns `null` if missing)
- **`localStorage.removeItem(key)`** — delete one key
- **`localStorage.clear()`** — delete all keys
- **Enterprise use:** save bug report drafts so users don't lose progress on accidental close

### [Working with session storage](Utilizing_Web_Storage.md#working-with-session-storage)

- Identical API: `sessionStorage.setItem/getItem/removeItem/clear()`
- Data cleared when tab closes or user logs out
- **Enterprise use:** multi-step form wizards — save intermediate steps per session