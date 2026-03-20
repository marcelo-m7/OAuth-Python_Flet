# Repo Notes

## GitHub OAuth configuration
- Configure GitHub OAuth only through environment variables or a local `.env` file.
- Required variables:
  - `GITHUB_CLIENT_ID`
  - `GITHUB_CLIENT_SECRET`
  - `GITHUB_REDIRECT_URI`
- Recommended app variables:
  - `APP_BASE_URL`
  - `PORT`
  - `BIND_HOST`

## Security rules
- Never hardcode GitHub OAuth credentials in source files, tests, docs, or screenshots.
- Never log or print the GitHub client secret or OAuth access tokens.
- Keep OAuth logic in the dedicated config/auth service modules instead of duplicating it in UI handlers.
- If you update the login flow, preserve Flet's built-in OAuth state validation and callback handling.
