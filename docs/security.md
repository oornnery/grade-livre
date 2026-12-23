# Security

English · [Português](pt-BR/security.md)

What is implemented today.

- **No secrets in the repository.** The only key is the YouTube Data API key, used only by the scripts, read from
  `YOUTUBE_API_KEY`. It never goes to the site, the catalog, the image or the browser. `.env` is in `.gitignore` and in
  `.dockerignore`, and a test fails if something that looks like a key shows up in the catalog.
- **AI provider key.** `OPENROUTER_API_KEY` stays on the server; the browser calls only `/api/ask` on the site
  (`connect-src 'self'`). The server resolves resource, lesson and trail ids itself, caps the question, the notes and
  the history, reads at most 64 KB of body, turns away requests another site's page makes (`Sec-Fetch-Site`), and
  limits each address to 8 questions a minute and 60 a day (`AI_PER_MINUTE`, `AI_PER_DAY`; IPv6 per /64) and everyone
  together to 3,000 a day (`AI_DAILY_CAP`). Signed in, the day allows 150 (`AI_PER_DAY_USER`), counted on the
  account and on the address at once, so a second account on the same connection does not double it. The address comes from the connection, or from the header the proxy
  writes (`CLIENT_IP_HEADER=cf-connecting-ip` behind Cloudflare: there the start of `X-Forwarded-For` is whatever the
  visitor sent). Without a key the endpoint answers 503. Set a monthly spending limit on the OpenRouter key.
- **Accounts.** Sign-in with Google or GitHub, by OAuth with PKCE. The `state` and the PKCE verifier live only in a
  10-minute cookie of the browser that started the sign-in (no login CSRF, and no table anyone can fill with bogus
  starts). Only a verified e-mail signs in. A new sign-in joins an existing account with the same e-mail only through
  a Gmail address at Google, which Google never hands to another person; any other match is refused, and the owner
  links the second provider from "Conta" while signed in. A verified e-mail on GitHub (or a Workspace address) may be
  old or recycled, so it never opens someone else's account. The session is a random token in an `HttpOnly`,
  `Secure`, `SameSite=Lax` cookie, valid 30 days from the last use (each visit sends the cookie again with the new
  end); the database keeps only its SHA-256. Saving, signing out and deleting refuse requests from another site's page (`Sec-Fetch-Site`);
  the saved state is capped at 2 MB. Deleting the account removes it, its sign-ins, sessions and state at once.
- **Strict CSP.** No inline script or style in the served HTML: the build splits the blocks into files, and the
  static pages of `web/` have no script and link their CSS (`tests/test_web.py` checks). Scripts only from the site
  itself and three exact external sources: d3 7.8.5 on cdnjs, YouTube's IFrame API (`/iframe_api`) and the widget
  script it loads (`/s/player/`); frames only from `www.youtube-nocookie.com`; styles and fonts from Google Fonts.
  `frame-ancestors 'none'`, `object-src 'none'`, `base-uri 'none'`.
- **Headers:** `nosniff`, `Referrer-Policy`, `Permissions-Policy`, `Cross-Origin-Opener-Policy`; HSTS unless
  `ENVIRONMENT=development`, which only `task dev` and `docker/compose.dev.yml` set. No `server` header.
- **Container:** non-root user (10001), read-only file system, no capabilities, `no-new-privileges`, port only on
  `127.0.0.1`.
- **Dependencies:** `pip-audit`, `bandit` and `npm audit` (web/) in CI; Dependabot for pip, npm (web/), Actions and
  Docker.
- **Third-party content:** catalog names, notes and links are escaped before they become HTML; external links only
  `http(s)`, with `rel="noopener noreferrer"`.
- **Nothing downloaded:** the project only indexes. Videos play in the official player; books and courses open at
  the source.

## Rules

The project rules (secrets, keys, Actions, community content, login, AI assistant) are in
[SECURITY.md](../SECURITY.md). This document says what is already done; what is missing is in [TODO.md](../TODO.md).
