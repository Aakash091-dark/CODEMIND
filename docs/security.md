# Security

## Current limitations

This repository is a product prototype, not a production SaaS. Authentication, repository authorization, OAuth credential storage, data persistence, rate limiting, audit events, AI calls, source ingestion, static scanning, and test execution are not implemented. Demo screens use synthetic sample data.

## Requirements before connecting private repositories

- Use a GitHub App with least-privilege permissions and validate installation/repository access server-side.
- Encrypt integration credentials at rest and avoid exposing them to the browser or logs.
- Apply organization isolation to every repository operation.
- Treat repository contents as untrusted data and redact secrets before sending any context to external model providers.
- Never execute code while ingesting a repository.
- Require human approval before publishing pull-request comments or applying generated patches.
- Execute generated code only in disposable, non-root, network-restricted containers with strict time, CPU, memory, and disk limits.
- Configure production secrets outside source control and use HTTPS, rate limits, and auditable access controls.

The default credentials in `.env.example` are for a local development environment only and must not be used in a deployed environment.
