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

Signup requires a display name, valid email address, and a password with at least 12 characters. Signup and signin return `access_token`, `token_type` (`bearer`), `expires_in`, and the user profile. The signed JWT includes the user ID (`sub` and `user_id`), email, display name, token type, issuer, and expiry.

Send the token on each protected request:

```http
Authorization: Bearer <access_token>
```

Protected API routes must depend on `app.api.dependencies.get_current_user`. It validates the signature and expiry, then loads the current user from PostgreSQL so deleted users and stale profile claims are not trusted. The frontend keeps the access token in `sessionStorage` for the current tab and adds the Authorization header automatically. Signout removes it from the browser; because access tokens are stateless, a copied token remains valid until it expires.

Configure `DATABASE_URL` and `CODEMIND_SECRET_KEY` before starting the API. Account endpoints return a clear service-unavailable error if PostgreSQL or the signing key is not configured.

## Planned

Organization, repository, indexing, assistant, analysis, dependency, test-generation, review, and analytics endpoints are not implemented yet. The frontend shows empty states for these views until their API endpoints return real data.
