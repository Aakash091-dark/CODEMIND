# API

The API is versioned under `/api/v1`. FastAPI provides an interactive development schema at `/docs`.

## Implemented

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/api/v1/health` | Verify that the configured database is reachable |
| POST | `/api/v1/auth/signup` | Create a PostgreSQL-backed account and return a bearer token |
| POST | `/api/v1/auth/signin` | Verify credentials and return a bearer token |
| GET | `/api/v1/auth/me` | Read the user associated with the bearer token |
| POST | `/api/v1/auth/signout` | Validate the token and return client signout guidance |
| POST | `/api/v1/github/connect` | Start the authenticated user's GitHub OAuth connection |
| GET | `/api/v1/github/configuration` | Read whether this user has configured a GitHub OAuth App and return setup URLs |
| POST | `/api/v1/github/configuration` | Save this user's GitHub OAuth App client ID and secret encrypted at rest |
| GET | `/api/v1/github/callback` | Complete the GitHub OAuth callback |
| GET | `/api/v1/github/repositories` | List repositories authorized for the connected GitHub account |
| GET | `/api/v1/repositories` | List repositories imported by the authenticated user |
| POST | `/api/v1/repositories/import-url` | Import a public GitHub repository by URL |
| POST | `/api/v1/repositories/upload` | Import a private or local repository from a ZIP archive |

Signup requires a display name, valid email address, and a password with at least 12 characters. Signup and signin return `access_token`, `token_type` (`bearer`), `expires_in`, and the user profile. The signed JWT includes the user ID (`sub` and `user_id`), email, display name, token type, issuer, and expiry.

Send the token on each protected request:

```http
Authorization: Bearer <access_token>
```

Protected API routes must depend on `app.api.dependencies.get_current_user`. It validates the signature and expiry, then loads the current user from PostgreSQL so deleted users and stale profile claims are not trusted. The frontend keeps the access token in `sessionStorage` for the current tab and adds the Authorization header automatically. Signout removes it from the browser; because access tokens are stateless, a copied token remains valid until it expires.

Configure `DATABASE_URL` and `CODEMIND_SECRET_KEY` before starting the API. Account endpoints return a clear service-unavailable error if PostgreSQL or the signing key is not configured.

Each user can configure their own GitHub OAuth App in Settings. The client secret and GitHub access token are encrypted by the backend using `CODEMIND_GITHUB_TOKEN_ENCRYPTION_KEY` when set, or a key derived from the server's `CODEMIND_SECRET_KEY`. The secret and access token are never returned to the frontend. Configure `CODEMIND_GITHUB_REDIRECT_URI` and `CODEMIND_FRONTEND_URL` for the deployment; the app displays their exact values for the user to enter in GitHub Developer Settings. The callback validates and consumes a one-time state value associated with the user. Repository listing requires the user's bearer token and reads the current GitHub repository list; it does not persist or index repository contents.

Repository import endpoints require a bearer token. URL import accepts only the main HTTPS URL of a public `github.com` repository. ZIP import accepts up to 25 MB, with up to 5,000 archive entries and 50 MB of uncompressed contents. UTF-8 text files up to 1 MB each are stored; binary, invalid UTF-8, and oversized files are skipped and counted in the response. File paths are validated and archives are read without extracting them to disk. Imported repository metadata and source files are owned by the account and stored in PostgreSQL.

## Planned

Analysis and indexing of GitHub-connected repositories, assistant, dependency, test-generation, review, and analytics endpoints are not implemented yet. ZIP/public URL imports persist text files, but do not yet trigger analysis or code indexing.
