# TODO Status

## Completed
- [x] GitHub OAuth login flow is wired through Flet's OAuth authorization flow, including GitHub redirect, callback handling, access-token exchange, and GitHub user profile retrieval.
- [x] GitHub OAuth credentials are loaded from environment variables and `.env` files only.
- [x] OAuth logic is separated from UI code via dedicated config, service, and user storage modules.
- [x] GitHub users are created or re-used locally without storing GitHub access tokens.
- [x] Login UX now includes loading, success, and failure feedback.
- [x] Per-user task storage prevents one GitHub account from reading another account's local TODO data in the same browser.

## Remaining limitations
- [ ] Full end-to-end GitHub login still requires a real GitHub OAuth App and a reachable callback URL configured in GitHub.
- [ ] Automated tests cover configuration and local user/session handling; the live GitHub authorization popup still needs manual verification with real credentials.
