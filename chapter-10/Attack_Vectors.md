# Taking a Look at the Attack Vectors

Every attack that breaches a system's security exploits a vulnerability. These
vulnerabilities differ for every kind of application — native applications have
different attack vectors than web applications. Understanding these vectors is
the first step toward adequate protection.

---

## Security Issues with Native Applications

Native applications are built specifically for the platform they run on,
taking advantage of the platform's libraries and functions. Their security
issues usually stem from the underlying platform or from vulnerabilities left
by application developers.

### Vulnerabilities of the Underlying Platform

When an application runs on a platform, its functionality is governed by what
the platform exposes. If the underlying platform is vulnerable, applications on
top are also vulnerable unless they implement mitigations at the application
level.

- **Hardware issues** — Spectre and Meltdown vulnerabilities affected the x86
  platform, allowing unauthorized data access
- **OS-level flaws** — kernel bugs can expose all applications running on the
  system

### Use of Third-Party Libraries

Third-party libraries, especially those implementing security features, can
introduce vulnerabilities if the developer stops maintaining them or if known
vulnerabilities go unfixed.

**Best practice:** Prefer platform-provided libraries over third-party
alternatives for security-critical functionality. Avoid undocumented platform
APIs, which may have unexplained security implications.

### Unencrypted Storage of Data

Applications that store data in an unencrypted format expose that data to
untrusted sources. Any application that involves storage and retrieval of data
should ensure the data is stored in encrypted form.

### Unencrypted Communication with Third Parties

Many applications depend on third-party services — even inside a corporate
network, an application might call a third-party authentication server. If this
communication is unencrypted, it can lead to man-in-the-middle attacks.

### Avoiding Bound Checks

Native applications implementing their own memory management can become
vulnerable if developers miss bounds checks. This allows attackers to access
data outside the application's boundaries, potentially exposing data from other
applications on the same system.

---

## Security Issues with Web Applications

Web applications have seen ever-growing usage, with organizations shifting
their day-to-day work to the web. The security of web applications is
challenging due to the sheer number of ways an attack can occur.

### SQL Injections

One of the most common attacks against web applications backed by SQL
databases. The attacker crafts a malicious SQL statement that tricks the
application into executing unintended database operations.

**Common cause:** Unsanitized user input from forms or APIs.

**Repercussions:** Access to database records, or wiping the database clean.

### Cross-Site Scripting (XSS)

The attacker tricks a user into opening a web page containing malicious
script. This happens when an attacker inserts malicious content into a dynamic
page through HTTP input. When the target opens the page, the malicious code
executes.

### Cross-Site Request Forgery (CSRF)

The attacker constructs a malicious URL to perform a state-change operation
on a web service the victim is currently authenticated with.

- Target operations: email change, password reset, funds transfer
- **Root cause:** The web application does not require a random token to
  distinguish actual user input from malicious input

### Defacement Attacks (DoS / DDoS)

The web server is bombarded with a huge number of requests in a short time,
overloading it and causing it to stop accepting new requests.

| Attack | Origin | Scale |
|---|---|---|
| **DoS** | Fixed set of machines | Smaller |
| **DDoS** | Large set of geographically distributed machines | Orders of magnitude larger |

### Credential Theft

Many web applications use cookies to authenticate users. A malicious user with
access to the victim's cookies can trick the application into providing access
to secure areas — particularly when the application validates authentication
status solely based on cookies without additional checks.

### Man-in-the-Middle Attacks

An attacker sits between the victim and the party they are communicating with.

- **Passive:** Eavesdropping on the conversation
- **Active:** Modifying the conversation while the victim believes they are
  communicating directly with the third party

**Root cause:** No encryption, or weak encryption, between the victim and the
third party.

---

## Summary

| Attack Vector | Type | Mitigation |
|---|---|---|
| Platform vulnerabilities | Native | Keep OS/hardware patched; application-level mitigations |
| Third-party libraries | Native | Prefer platform-provided libs; keep dependencies updated |
| Unencrypted storage | Native | Encrypt all stored data |
| Unencrypted communication | Both | Always use TLS |
| Missing bounds checks | Native | Validate all memory boundaries |
| SQL Injection | Web | Sanitize and parameterize all user input |
| XSS | Web | Encode output; validate input |
| CSRF | Web | Use anti-CSRF tokens for state-changing requests |
| DoS / DDoS | Web | Rate limiting; CDN; auto-scaling |
| Credential theft | Web | Use secure, HTTP-only cookies; multi-factor auth |
| Man-in-the-middle | Both | Enforce TLS; certificate pinning |

- Most web application security issues can be avoided by validating input and
  performing additional checks
- Understanding attack vectors is essential before moving on to secure
  development practices
