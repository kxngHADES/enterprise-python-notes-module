# Securing Your Application

## [Enterprise application security](Enterprise_Application_Security.md)

### [The importance of enterprise security](Enterprise_Application_Security.md#the-importance-of-enterprise-security)

- Enterprise security protects **confidential data** (PII, financial records) from unauthorized access
- **User trust** is critical — a breach erodes confidence and can drive users away
- Connected **IoT devices** increase the attack surface and risk of surveillance
- **Legal compliance** (GDPR, CCPA, etc.) imposes heavy fines for security failures

### [Challenges in system security](Enterprise_Application_Security.md#challenges-in-system-security)

- **Growing data volumes** make protection harder and systems more attractive targets
- **Third-party cloud providers** introduce shared-responsibility security gaps
- **More internet-connected devices** widen the attack surface
- **Sophisticated attacks** (zero-day, undisclosed vulnerabilities) outpace defenses
- **State-sponsored attacks** bring advanced resources and persistent threats


## [Taking a look at the attack vectors](Attack_Vectors.md)

### [Security issues with native applications](Attack_Vectors.md#security-issues-with-native-applications)

- **Underlying platform vulnerabilities** — flaws in the OS/hardware (Spectre, Meltdown) affect all apps running on top
- **Third-party libraries** — unmaintained or vulnerable libraries introduce security holes; prefer platform-provided libraries for security
- **Unencrypted data storage** — data stored in plaintext can be accessed by untrusted sources
- **Unencrypted communication** — missing TLS enables man-in-the-middle attacks even inside corporate networks
- **Missing bounds checks** — custom memory management without bounds validation can leak data across applications

### [Security issues with web applications](Attack_Vectors.md#security-issues-with-web-applications)

- **SQL Injection** — malicious SQL crafted from unsanitized user input; can read or wipe the database
- **Cross-Site Scripting (XSS)** — injecting malicious scripts into dynamic pages via HTTP input
- **Cross-Site Request Forgery (CSRF)** — tricking authenticated users into executing state-change operations (password reset, funds transfer)
- **Denial of Service (DoS/DDoS)** — overwhelming the server with requests; DDoS uses distributed machines for larger scale
- **Credential theft** — stealing cookies to impersonate authenticated users
- **Man-in-the-middle attacks** — eavesdropping or modifying communication between victim and third party

## [Security anti-patterns](Security_Anti-Patterns.md)

### [Not filtering user input](Security_Anti-Patterns.md#not-filtering-user-input)

- Unsanitized input enables **SQL injection** — e.g., `(select password from mysql.user where user='root')` as a field value can expose database credentials
- Unsanitized input enables **XSS** — e.g., `<script>alert('XSS attack');</script>` stored in the DB and rendered by the browser executes malicious code
- Always validate, sanitize, and parameterize user input

### [Storing sensitive data unencrypted](Security_Anti-Patterns.md#storing-sensitive-data-unencrypted)

- Passwords in **plaintext** mean a single DB breach exposes every user's credentials
- Password reuse across services amplifies the damage beyond your application
- Always hash passwords with a strong algorithm (bcrypt, argon2)

### [Ignoring bound-checking](Security_Anti-Patterns.md#ignoring-bound-checking)

- Accessing memory outside allocated bounds causes **buffer overflows**
- Can allow an attacker to overwrite adjacent memory and execute malicious code
- Python's dynamic typing reduces risk, but native extensions and ctypes are still vulnerable

### [Not keeping the libraries updated](Security_Anti-Patterns.md#not-keeping-the-libraries-updated)

- Outdated dependencies carry **unfixed security vulnerabilities**
- Attackers scan for known CVEs in popular libraries
- Regularly update dependencies and use automated vulnerability scanning (e.g., `pip-audit`, Dependabot)

### [Giving full database privileges to a single user](Security_Anti-Patterns.md#giving-full-database-privileges-to-a-single-user)

- Root-level DB access for the application means a credential leak exposes **all databases**, not just the application's
- Separate users with **least privilege**: read-only, write, admin roles
- Compartmentalize access to limit blast radius

## [Improving your application's security](Improving_Application_Security.md)

- **Never trust user input** — filter and validate everything from the user side before processing or storage
- **Encrypt sensitive data** — use strong encryption with randomness to make breached data useless to attackers
- **Properly secure infrastructure** — firewalls restricting unauthorized access to internal networks and nodes
- **Implement end-to-end encryption** — all inter-service communication should be encrypted to prevent MITM attacks
- **Carefully implement bounds checks** — avoid buffer overflow vulnerabilities in custom data structures
- **Restrict user permissions** — follow least-privilege; compartmentalize roles to limit blast radius of a credential leak
- **Keep dependencies updated** — regular updates and vulnerability scanning ensure no known CVEs remain unpatched