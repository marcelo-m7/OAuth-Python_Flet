# Repository instructions

## OAuth configuration
- GitHub OAuth credentials must be provided through environment variables only.
- Required variables: `GITHUB_CLIENT_ID`, `GITHUB_CLIENT_SECRET`, and `GITHUB_REDIRECT_URI`.
- Local development should use a root-level `.env` file based on `.env.example`.
- Never hardcode OAuth credentials or commit secrets into this repository.

## Implementation notes
- Keep OAuth configuration in `src/config.py`.
- Keep GitHub auth/session logic in `src/auth.py` and `src/user_store.py` rather than mixing it into UI components.
- Store only the minimal GitHub profile needed for app login; do not persist OAuth access tokens.
