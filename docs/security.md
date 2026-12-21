# Security

## Current limitations

This repository is a product prototype, not a production SaaS. Email/password accounts, encrypted GitHub OAuth credentials, and files imported by public URL or ZIP are stored in the configured PostgreSQL database. Rate limiting, audit events, AI calls, static scanning, and test execution are not implemented.

## Account authentication

- Passwords are hashed with Argon2; only the hash is persisted.
- Signup and signin issue signed JWT bearer access tokens containing the user ID and identity claims. Protected endpoints must use the shared `get_current_user` dependency, which validates the token and reloads the account from PostgreSQL.
- The frontend stores the access token in `sessionStorage` for the current tab and sends it with the `Authorization: Bearer` header. JavaScript can access this token, so a production deployment should add a strict Content Security Policy and prevent cross-site scripting.
- Access tokens are stateless and cannot be revoked immediately. Client signout removes the browser's copy; a stolen copy remains valid until its short expiry. Add server-side token revocation or a refresh-token design before relying on immediate logout for sensitive production workflows.
- Configure a unique `CODEMIND_SECRET_KEY` with at least 32 characters. Keep it and `DATABASE_URL` in environment secrets or the ignored local `.env`, never in the repository.
- Signup input is validated and email addresses are normalized before persistence. Duplicate emails return a conflict without exposing password hashes.

## Requirements before connecting private repositories

- The current integration uses a GitHub OAuth App. Its `repo` scope grants broad access to private repositories, including write capabilities; no write operation is currently exposed by CODEMIND. Prefer a GitHub App with narrowly scoped permissions before production use.
- Each user's GitHub OAuth App client secret and OAuth access token are encrypted at rest by the backend. The optional `CODEMIND_GITHUB_TOKEN_ENCRYPTION_KEY` can provide a dedicated encryption key; otherwise, the backend derives one from `CODEMIND_SECRET_KEY`. Never expose either key to the frontend. OAuth state is single-use and bound to the initiating CODEMIND user.
- Repository URL import permits only HTTPS `github.com` repository URLs and downloads archives from GitHub's verified `codeload.github.com` host. ZIP files are never extracted to disk; path traversal and symbolic-link entries are rejected, and upload/archive sizes and file counts are bounded.
- Repository source is untrusted input. Do not execute imported files; apply secret redaction and review controls before sending source to external AI providers.
- Apply organization isolation to every repository operation.
- Treat repository contents as untrusted data and redact secrets before sending any context to external model providers.
- Never execute code while ingesting a repository.
- Require human approval before publishing pull-request comments or applying generated patches.
- Execute generated code only in disposable, non-root, network-restricted containers with strict time, CPU, memory, and disk limits.
- Configure production secrets outside source control and use HTTPS, rate limits, and auditable access controls.

`.env.example` contains placeholders only. Rotate database credentials that have been posted in chat, logs, or source control before deploying.
