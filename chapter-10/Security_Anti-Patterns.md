# Security Anti-Patterns

Certain development practices routinely land applications in the vulnerability
zone. Understanding these anti-patterns is essential to avoid introducing
security holes.

---

## Not Filtering User Input

Trusting users to provide well-behaved input is one of the most common and
dangerous assumptions an application developer can make.

### SQL Injection Example

```python
# BEFORE — unsanitized input
username = request.args.get('username')
email = request.args.get('email')
password = request.args.get('password')
user_record = User(username=username, email=email, password=password)
db.session.add(user_record)
db.session.commit()
```

This generates an `INSERT` statement like:

```sql
INSERT INTO users(username, email, password) VALUES(username, email, password);
```

If a user submits the following as input to any field:

```
(select password from mysql.user where user='root')
```

The resulting SQL can expose the database root password.

### XSS Example

If a user submits:

```html
<script>alert('XSS attack');</script>
```

And the application stores it and renders it without escaping, the browser
executes the script. A real attacker would craft something more malicious,
such as stealing session cookies.

### Mitigation

- **Parameterize all queries** — use ORM parameterized queries or prepared statements
- **Validate and sanitize** — reject or escape unexpected input
- **Escape output** — use template engines with auto-escaping (e.g., Jinja2)

---

## Storing Sensitive Data Unencrypted

Storing passwords in plaintext may seem convenient for development, but it is
catastrophic in production.

### The Problem

```python
# BEFORE — plaintext storage
user = User(username="alice", password="my_secret_pwd")
db.session.add(user)
db.session.commit()

# Authentication check — direct string comparison
if user.password == input_password:
    grant_access()
```

### Why It's Dangerous

A single database breach exposes all credentials in cleartext. Since many
users reuse passwords across services, the damage extends far beyond your
application.

### Mitigation

```python
# AFTER — hashed password with bcrypt
import bcrypt

def hash_password(password: str) -> bytes:
    """Hash a password with a salt using bcrypt."""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode('utf-8'), salt)

def check_password(password: str, hashed: bytes) -> bool:
    """Verify a password against its hash."""
    return bcrypt.checkpw(password.encode('utf-8'), hashed)
```

---

## Ignoring Bound-Checking

When a program accesses memory outside its allocated region, it causes a
**buffer overflow**. This is common in languages with manual memory
management, but can also affect Python via native extensions or `ctypes`.

### Example

```python
# Buffer overflow in a low-level context
arr = [None] * 10
for i in range(0, 15):
    arr[i] = i  # Accesses indices 10-14 which don't exist
```

In languages without bounds checking (C, C++), this overwrites adjacent
memory. In Python it raises an `IndexError`, but if the same pattern appears
in a C extension or `ctypes` code, it can corrupt memory and allow arbitrary
code execution.

### Mitigation

- Use Python's built-in data structures (lists, arrays) that enforce bounds
- If using `ctypes` or C extensions, validate all indices and sizes
- Leverage static analysis tools to detect out-of-bounds access

---

## Not Keeping the Libraries Updated

Production applications depend heavily on third-party libraries. Keeping them
outdated saves effort in the short term but leaves known vulnerabilities
unfixed.

### The Risk

Attackers scan applications for **known CVEs** (Common Vulnerabilities and
Exposures) in popular libraries. A single outdated dependency with a public
exploit can compromise the entire application.

### Mitigation

```bash
# Regularly audit dependencies
pip install pip-audit
pip-audit

# Update to latest compatible versions
pip install --upgrade -r requirements.txt

# Use automated scanning
# - Dependabot (GitHub)
# - Snyk
# - pip-audit in CI
```

---

## Giving Full Database Privileges to a Single User

Many applications use a single database user with root-level privileges for
convenience. This opens a massive vulnerability.

### The Problem

```sql
-- Granting full privileges — convenient but dangerous
GRANT ALL PRIVILEGES ON *.* TO 'app_user'@'localhost';
```

If the credentials of this user leak, the attacker has **complete control**
over all databases on the server — not just the application's own database.

### Mitigation

Apply the **principle of least privilege**:

```sql
-- Read-only user for reporting/viewing
CREATE USER 'app_read'@'localhost' IDENTIFIED BY 'strong_password';
GRANT SELECT ON myapp.* TO 'app_read'@'localhost';

-- Write user for normal application operations
CREATE USER 'app_write'@'localhost' IDENTIFIED BY 'strong_password';
GRANT SELECT, INSERT, UPDATE, DELETE ON myapp.* TO 'app_write'@'localhost';

-- Admin user for schema migrations (used only during deployments)
CREATE USER 'app_admin'@'localhost' IDENTIFIED BY 'strong_password';
GRANT ALL PRIVILEGES ON myapp.* TO 'app_admin'@'localhost';
```

Rotate credentials regularly and never embed them in source code — use
environment variables or a secrets manager.

---

## Summary

| Anti-Pattern | Risk | Fix |
|---|---|---|
| **Not filtering user input** | SQL injection, XSS | Parameterize queries; validate & escape input/output |
| **Unencrypted sensitive data** | Credential leak | Hash passwords (bcrypt, argon2); encrypt at rest |
| **Ignoring bounds checks** | Buffer overflow, code execution | Validate indices; use safe data structures |
| **Outdated libraries** | Known CVE exploitation | Regular updates; vulnerability scanning in CI |
| **Full DB privileges** | Complete data exposure | Least privilege; separate users per role |

- Security anti-patterns are common but easy to fix once identified
- The next step is applying **secure development practices** to prevent these
  issues from arising in the first place
