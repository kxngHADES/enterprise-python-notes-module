# Utilizing Web Storage

## Overview — Beyond Cookies

Cookies are the traditional mechanism for storing small amounts of data on the
client side. They're simple but have critical limitations:

| Limitation | Cookie | Web Storage |
|---|---|---|
| **Max size** | 4 KB | 10 MB |
| **Sent with every request** | Yes — adds to bandwidth | No — data stays on client |
| **Persistence** | Per-domain, TTL-based | Local (persists) or session (cleared on close) |
| **API** | `document.cookie` (string manipulation) | `localStorage.setItem/getItem` (key-value) |

Web Storage (part of HTML5) solves all three:

1. **10 MB storage** — enough for intermediate form data, cached API responses, user preferences
2. **No network overhead** — data never leaves the browser unless explicitly sent
3. **Flexible persistence** — local storage survives browser restarts; session storage clears on tab close

### Why Enterprise Apps Benefit

Enterprise applications often involve **multi-step workflows** — filling out a
bug report, completing a purchase order, stepping through a wizard. Without
web storage, if the user accidentally closes the tab or navigates away, all
progress is lost.

Web storage lets you:
- Save intermediate form data locally
- Restore it when the user returns
- Submit only when all steps are complete
- Reduce server round-trips for intermediate saves

```python
# Without web storage: every intermediate step = a server request
# With web storage: save locally, submit once at the end
steps = 5
server_requests_without_storage = steps  # Save every step
server_requests_with_storage = 1         # Submit once at the end

print(f"Without storage: {server_requests_without_storage} requests")
print(f"With storage:    {server_requests_with_storage} request (80% reduction!)")
```

---

## Working with Local Web Storage

`localStorage` persists data even after the browser is closed and reopened.

### Browser Support Check

```javascript
if (localStorage) {
    // localStorage is supported — safe to use
} else {
    alert("The browser does not support local web storage");
}
```

### Basic CRUD Operations

```javascript
// ===== CREATE / UPDATE =====
localStorage.setItem("username", "joe_henry");
localStorage.setItem("uid", "28372");
localStorage.setItem("user_email", "joe@example.com");

// ===== READ =====
var username = localStorage.getItem("username");   // "joe_henry"
var email = localStorage.getItem("user_email");     // "joe@example.com"
var missing = localStorage.getItem("not_set");      // null

// ===== DELETE =====
localStorage.removeItem("user_email");              // Remove one key
// localStorage.clear();                            // Remove ALL keys

// ===== ITERATE =====
for (var i = 0; i < localStorage.length; i++) {
    var key = localStorage.key(i);
    var value = localStorage.getItem(key);
    console.log(key + ": " + value);
}
```

### Real-World Use Case: Bug Report Draft

```javascript
// BugZot: Save bug report as draft in local storage

// Auto-save on field change
function autoSaveDraft() {
    var draft = {
        title: document.getElementById("bug-title").value,
        description: document.getElementById("bug-desc").value,
        severity: document.getElementById("bug-severity").value,
        project: document.getElementById("bug-project").value,
        savedAt: new Date().toISOString()
    };
    localStorage.setItem("bugzot_draft", JSON.stringify(draft));
}

// Restore draft on page load
function restoreDraft() {
    var saved = localStorage.getItem("bugzot_draft");
    if (saved) {
        var draft = JSON.parse(saved);
        document.getElementById("bug-title").value = draft.title;
        document.getElementById("bug-desc").value = draft.description;
        document.getElementById("bug-severity").value = draft.severity;
        document.getElementById("bug-project").value = draft.project;
        console.log("Draft restored from " + draft.savedAt);
    }
}

// Clear draft after successful submission
function clearDraft() {
    localStorage.removeItem("bugzot_draft");
    alert("Bug report submitted! Draft cleared.");
}

// Wire up events
window.onload = restoreDraft;
document.querySelectorAll("input, textarea, select")
    .forEach(el => el.addEventListener("change", autoSaveDraft));
```

---

## Working with Session Storage

`sessionStorage` stores data only for the duration of the page session. Data
is cleared when:
- The browser tab is closed
- The user logs out
- The session is explicitly invalidated

### API (Identical to localStorage)

```javascript
// Check support
if (sessionStorage) {
    // sessionStorage is supported
}

// CREATE / UPDATE
sessionStorage.setItem("username", "joe_henry");
sessionStorage.setItem("uid", "28372");

// READ
var username = sessionStorage.getItem("username");   // "joe_henry"

// DELETE
sessionStorage.removeItem("uid");
// sessionStorage.clear();
```

### Real-World Use Case: Multi-Step Form Wizard

```javascript
// BugZot: Multi-step bug report wizard using session storage

// Step 1: Basic info
function saveStep1() {
    sessionStorage.setItem("step1_title", document.getElementById("title").value);
    sessionStorage.setItem("step1_project", document.getElementById("project").value);
    window.location.href = "/report/step2";
}

// Step 2: Description
function saveStep2() {
    sessionStorage.setItem("step2_desc", document.getElementById("description").value);
    sessionStorage.setItem("step2_steps", document.getElementById("steps").value);
    window.location.href = "/report/step3";
}

// Step 3: Review and submit
function submitReport() {
    var report = {
        title: sessionStorage.getItem("step1_title"),
        project: sessionStorage.getItem("step1_project"),
        description: sessionStorage.getItem("step2_desc"),
        steps: sessionStorage.getItem("step2_steps"),
    };

    // POST the complete report to the server
    fetch("/api/bugs", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(report)
    }).then(function(response) {
        if (response.ok) {
            sessionStorage.clear();  // Clear wizard data
            window.location.href = "/report/complete";
        }
    });
}
```

---

## localStorage vs sessionStorage

| Feature | `localStorage` | `sessionStorage` |
|---|---|---|
| Persists after browser close | Yes | No |
| Persists after page reload | Yes | Yes |
| Data shared across tabs | Yes (same origin) | No (per tab) |
| Cleared on logout | Manual | Manual |
| Capacity | ~10 MB | ~10 MB |
| Accessible from | Same origin | Same tab + origin |
| Use case | Drafts, preferences, cached data | Wizard steps, one-time form data |

### When to Use Which

| Scenario | Storage | Why |
|---|---|---|
| Bug report draft (survive browser restart) | `localStorage` | User may come back tomorrow |
| Multi-step form wizard (single session) | `sessionStorage` | Data irrelevant after submission |
| User theme preference | `localStorage` | Remember across visits |
| Shopping cart (guest user) | `localStorage` | Survives accidental tab close |
| CSRF token (per-tab) | `sessionStorage` | Different tab = different token |
| OAuth state parameter | `sessionStorage` | Only needed during auth flow |

---

## Security Considerations

1. **Web Storage is not encrypted** — never store passwords, tokens, or
   sensitive PII in localStorage/sessionStorage
2. **XSS attacks** — malicious scripts can read all web storage data.
   Always sanitize user input and avoid injecting untrusted data
3. **No server-side access** — web storage is client-only. If the server
   needs the data, it must be sent explicitly via form/API
4. **Same-origin policy** — only scripts from the same origin can access
   the storage. This is a security feature

```javascript
// UNSAFE: Never store sensitive data in web storage
localStorage.setItem("password", "supersecret123");     // BAD!
localStorage.setItem("session_token", "abc123...");     // BAD!

// SAFE: Store non-sensitive UI state
localStorage.setItem("sidebar_collapsed", "true");      // OK
localStorage.setItem("draft_title", "Bug in login");    // OK
```

---

## Summary

- **Web Storage** (HTML5) overcomes cookie limitations: 10 MB, no network
  overhead, simple key-value API
- **`localStorage`** — persists across browser restarts; ideal for drafts,
  preferences, cached data
- **`sessionStorage`** — cleared when tab closes; ideal for multi-step wizards,
  one-time workflows
- **API:** `setItem(key, value)`, `getItem(key)`, `removeItem(key)`, `clear()`
- **Enterprise use case:** BugZot bug report drafts saved in localStorage,
  multi-step wizard data in sessionStorage
- **Security:** Never store passwords, tokens, or sensitive data in web storage
