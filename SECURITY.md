# Security Policy & Governance Model
**Ancestral Land Discovery & Mapping — Karnataka**

---

## Reporting Vulnerabilities

If you discover a security vulnerability or potential SSRF flaw, please report it responsibly by contacting the maintainers directly. Do **NOT** disclose vulnerabilities publicly in GitHub Issues.

---

## Core Security Architecture

1. **SSRF Protection:** External HTTP requests originating from backend services are strictly validated against a whitelist of official Karnataka government domains (`karnataka.gov.in`, `landrecords.karnataka.gov.in`, `kaveri.karnataka.gov.in`, `nadakacheri.karnataka.gov.in`, `ajsk.karnataka.gov.in`). Requests to internal private IP ranges (`127.0.0.1`, `localhost`, `192.168.x.x`, `10.x.x.x`) are blocked by `SSRFProtector`.
2. **PII Log Redaction Filter:** Mobile numbers, Aadhaar numbers, and PAN cards are automatically masked in system logs via `PIIRedactingFilter`.
3. **File Upload Security:** Uploaded document files are validated by extension (`.html`, `.htm`, `.json`, `.pdf`, `.txt`), restricted by MIME type, and capped at 10MB via `FileUploadValidator`.
4. **Database Protection:** Parameterized SQLAlchemy 2.0 ORM queries mitigate SQL injection risks.
