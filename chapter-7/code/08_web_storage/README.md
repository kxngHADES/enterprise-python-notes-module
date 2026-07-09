# Web Storage — Cookies vs localStorage/sessionStorage

## Files

| File | Purpose |
|---|---|
| `local_storage_demo.html` | Interactive demo — open in browser to test localStorage + sessionStorage |
| `before_cookies.js` | Cookie-based storage — 4 KB limit, sent with every request |
| `after_webstorage.js` | Web Storage API — 10 MB limit, no network overhead |

## How to run

```bash
# Open the HTML demo in your browser
open local_storage_demo.html   # macOS
start local_storage_demo.html  # Windows

# Run JS files with Node.js (or just read them — they're for reference)
node before_cookies.js
node after_webstorage.js
```

## What to observe

**local_storage_demo.html:** Fill in the form, click Save Draft, close the
browser, reopen — the draft is restored. Try the session storage demo —
data clears when you close the tab.

**before_cookies.js:** Cookies are sent with every HTTP request, limited to
4 KB, require manual string parsing.

**after_webstorage.js:** localStorage provides 10 MB, no network overhead,
simple key-value API with JSON support.

## Key takeaway

Web Storage (HTML5) is superior to cookies for client-side data:
- 2500x more storage (10 MB vs 4 KB)
- No bandwidth waste (data stays on the client)
- Clean key-value API (vs cookie string manipulation)
- Choose localStorage for persistent data, sessionStorage for tab-scoped data
