# Security Policy

## Supported Versions

| Version | Supported          |
|---------|--------------------|
| 1.0.x   | ✅ Yes             |

## Reporting a Vulnerability

If you discover a security vulnerability, please report it responsibly:

1. **Do NOT** open a public issue
2. Email the maintainer or use GitHub's private vulnerability reporting
3. Include steps to reproduce and potential impact

We will acknowledge your report within 48 hours and work on a fix promptly.

## Security Considerations

- **JWT Decoder**: Only decodes tokens — does NOT verify signatures. Never use for authentication decisions.
- **Hash Generator**: Uses Python's `hashlib` — suitable for checksums, NOT for password hashing (use bcrypt/argon2 instead).
- **Password Generator**: Uses `random.SystemRandom()` (cryptographically secure PRNG).
- **IP Lookup**: Sends IP addresses to third-party API (ip-api.com) for geolocation. Do not use with sensitive IPs.
