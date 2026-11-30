# Security Policy & Token Protection

Tiny Brains is engineered with strict zero-cost and privacy-first architectural principles. This document outlines our security policies, token management architecture, and vulnerability reporting procedures.

---

## 1. Token Safety & Secret Protection Architecture

A primary design goal of Tiny Brains is **complete isolation of user credentials, deployment secrets, and API tokens**:

### A. Zero Secrets in the Repository
- No private API keys, Cloudflare account tokens, database passwords, or personal credentials are stored in any source code file, configuration file, or Git commit history.
- The repository enforces strict `.gitignore` rules blocking `.env`, `.env.*`, `.dev.vars`, `*.secret`, `*.token`, `*.pem`, and `*.key`.

### B. What Happens if Someone Clones or Copies the Repository?
- **Your Personal Cloudflare Account / Tokens are Safe**: 
  - The repository's `wrangler.jsonc` file only defines structural bindings (`"ai": { "binding": "AI" }`). It does **not** contain or transmit your Cloudflare account ID or authorization token.
  - Deployment credentials exist only on your local machine under your private `~/.wrangler/config/default.toml` session and are never checked into Git.
  - If a third party clones this repository, they **cannot** charge requests to your account or consume your Cloudflare Workers AI free tier quota. To run their own deployment, they must authenticate with their own separate Cloudflare account.

### C. Client vs. Edge Separation
- The frontend web application (`web/index.html`) runs strictly static HTML, JavaScript, and CSS. It contains no embedded backend tokens, private certificates, or master keys.
- Fallback AI inferences are routed through the serverless edge worker (`worker.js`), ensuring external clients only interact with rate-limited, validated HTTP endpoints.

---

## 2. Input Sanitization & Abuse Prevention

1. **Character Boundaries**: Prompts forwarded to the edge inference handler are strictly capped at 800 characters to prevent buffer exhaustion and resource abuse.
2. **Deterministic Evaluation**: Calculations and unit conversions are executed through a sandboxed AST parser (`safe_math_eval`), blocking arbitrary code execution or `eval()` attacks.
3. **Printable ASCII Strictness**: The entire curated knowledge base and tokenizer enforce printable ASCII boundaries, eliminating invisible Unicode exploits, prompt injections, and homograph obfuscation.

---

## 3. Reporting a Security Vulnerability

If you identify a security defect, misconfiguration, or vulnerability in Tiny Brains:
1. **Do Not Open a Public Issue**: Please refrain from publicly detailing the issue in open GitHub Issues or pull requests.
2. **Private Disclosure**: Report the vulnerability directly to the project author via GitHub Security Advisory or direct repository maintainer contact.
3. **Response Timeline**: Security reports will be reviewed within 48 hours, followed by an immediate patch and deployment to both `main` and `recover` branches.

---

*Last Updated: November 2026*
