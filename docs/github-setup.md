# GitHub connection

Each CODEMIND user configures their own GitHub OAuth App in **Settings → GitHub**.
The screen gives the steps, homepage URL, and callback URL, then stores the Client
ID and Client Secret through the authenticated backend. The backend encrypts the
secret before writing it to PostgreSQL. It never sends the saved secret back to
the browser.

## What the user does

1. Sign in to CODEMIND and open **Settings → GitHub**.
2. Select **Open GitHub Developer Settings**.
3. In GitHub, select **OAuth Apps → New OAuth App**.
4. Copy the **Application homepage URL** from CODEMIND Settings into GitHub's
   **Homepage URL** field.
5. Copy the **Authorization callback URL** from CODEMIND Settings into GitHub's
   **Authorization callback URL** field.
6. Create the OAuth App. Copy its **Client ID** and generate a **Client Secret**.
7. Return to CODEMIND Settings, enter both values, and select **Save GitHub App**.
8. Select **Connect GitHub**, review the requested access, and authorize on GitHub.

The user supplies their GitHub OAuth App's application credentials, not their
GitHub password or a personal access token. CODEMIND needs no GitHub client ID or
client secret added to `.env`. The backend's existing `CODEMIND_SECRET_KEY` is
used to derive the at-rest encryption key. Operators may alternatively set the
optional `CODEMIND_GITHUB_TOKEN_ENCRYPTION_KEY` to a stable, separately backed-up
Fernet key.

## Deployment configuration

The CODEMIND operator configures only the application's public URLs on the backend:

- `CODEMIND_FRONTEND_URL` is where users return after OAuth, for example
  `https://codemind.example.com`.
- `CODEMIND_GITHUB_REDIRECT_URI` is the callback registered on each user's GitHub
  OAuth App, for example
  `https://api.codemind.example.com/api/v1/github/callback`.
- `CODEMIND_SECRET_KEY` must be a stable secret of at least 32 characters. Do not
  change it after users have saved credentials unless credentials are migrated;
  changing it prevents decrypting saved OAuth secrets and tokens.

For local development, the defaults are `http://localhost:3000` and
`http://localhost:8000/api/v1/github/callback`. After changing environment values,
restart the backend. Migrations run automatically when starting with `python main.py`.

## Permissions

CODEMIND currently requests `read:user user:email repo`. GitHub's `repo` scope can
grant broad access, including write capabilities to private repositories, even
though CODEMIND currently only lists GitHub-connected repositories. The user
should review the permissions on GitHub before authorizing. Users who do not want
to connect GitHub can import a public repository URL or upload a ZIP instead.
