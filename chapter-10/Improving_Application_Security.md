# Improving Your Application's Security

Keeping your application secure is achievable by following basic rules of
software security and implementing them tightly in the application's
development and production cycles.

---

## Never Trust User Input

Everything that comes from the user side should be filtered appropriately
before it is processed by the application for storage or any other operation
that may cause the provided input to be executed.

```python
from flask import request
import re

def sanitize_username(username: str) -> str:
    """Allow only alphanumeric characters and underscores."""
    return re.sub(r'[^\w]', '', username)

username = sanitize_username(request.form.get('username', ''))
```

---

## Encrypt Sensitive Data

Any kind of sensitive data should have strong encryption supporting its
storage and retrieval. Adding randomness (salting) to the encrypted version
makes it significantly harder for attackers to extract useful information even
if they gain access to the data.

```python
import bcrypt

def encrypt_password(password: str) -> bytes:
    """Hash password with a random salt (bcrypt embeds salt in the hash)."""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode('utf-8'), salt)
```

---

## Properly Secure the Infrastructure

The infrastructure running the application should be secured with firewalls
configured to restrict any kind of unauthorized access to internal networks
and nodes.

- Use **network segmentation** to isolate application tiers (web, app, DB)
- Apply **firewall rules** that allow only necessary ports and protocols
- Enable **intrusion detection/prevention systems** (IDS/IPS)
- Regularly **audit access logs** for suspicious activity

---

## Implement End-to-End Encryption

Any communication between two services should be end-to-end encrypted to
prevent man-in-the-middle attacks or sniffing of information.

```python
import requests

# Always use HTTPS, never HTTP
response = requests.get(
    "https://api.internal.example.com/users",
    verify=True,                     # Validate TLS certificate
    headers={"Authorization": "Bearer <token>"}
)
```

---

## Carefully Implement Bounds Checks

If your application uses custom data structures, ensure proper bounds checking
is in place to avoid buffer overflow vulnerabilities.

```python
class SafeArray:
    """A bounds-checked array wrapper."""
    def __init__(self, size: int):
        self._data = [None] * size
        self._size = size

    def __setitem__(self, index: int, value):
        if index < 0 or index >= self._size:
            raise IndexError(f"Index {index} out of bounds for size {self._size}")
        self._data[index] = value

    def __getitem__(self, index: int):
        if index < 0 or index >= self._size:
            raise IndexError(f"Index {index} out of bounds for size {self._size}")
        return self._data[index]
```

---

## Restrict User Permissions

No application should have a single user with all permissions. User
permissions should be restricted to define clear boundaries for operations.
This limits the damage a breach can cause if credentials for a less-privileged
user are compromised.

```python
# Define role-based access levels
class Role:
    READ = "read"
    WRITE = "write"
    ADMIN = "admin"

# Permission mapping
PERMISSIONS = {
    Role.READ:   {"view_users", "view_reports"},
    Role.WRITE:  {"view_users", "view_reports", "create_users", "update_users"},
    Role.ADMIN:  {"view_users", "view_reports", "create_users", "update_users",
                  "delete_users", "manage_roles"},
}

def has_permission(user_role: str, action: str) -> bool:
    """Check if a user role is allowed to perform an action."""
    return action in PERMISSIONS.get(user_role, set())
```

### Database-Level Permissions

```sql
-- Apply least privilege at the database level
CREATE USER 'app_read'@'localhost' IDENTIFIED BY 'strong_password';
GRANT SELECT ON myapp.* TO 'app_read'@'localhost';

CREATE USER 'app_write'@'localhost' IDENTIFIED BY 'strong_password';
GRANT SELECT, INSERT, UPDATE, DELETE ON myapp.* TO 'app_write'@'localhost';

CREATE USER 'app_admin'@'localhost' IDENTIFIED BY 'strong_password';
GRANT ALL PRIVILEGES ON myapp.* TO 'app_admin'@'localhost';
```

---

## Keep the Dependencies Updated

Dependencies should be kept updated to ensure they are free of any known
security vulnerability.

```bash
# Audit current dependencies for known vulnerabilities
pip install pip-audit
pip-audit

# Regular update workflow
pip install --upgrade -r requirements.txt

# Integrate into CI pipeline
# .github/workflows/security.yml
# - name: Audit dependencies
#   run: pip-audit
```

---

## Summary

| Guideline | Why It Matters |
|---|---|
| **Never trust user input** | Prevents SQL injection and XSS |
| **Encrypt sensitive data** | Renders breached data useless without the key |
| **Secure infrastructure** | Restricts unauthorized network access |
| **End-to-end encryption** | Prevents MITM and eavesdropping |
| **Bounds checks** | Prevents buffer overflow code execution |
| **Restrict permissions** | Limits blast radius of credential leaks |
| **Update dependencies** | Ensures no known CVEs remain exploitable |

Applying these guidelines helps keep the application and its data safe,
maintaining both user trust and data security.
