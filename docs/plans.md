# Plans and limits

English · [Português](pt-BR/plans.md)

A draft for after the launch, not built yet. The launch has accounts and donations only. Prices and amounts below
are starting points to revisit with real usage data.

## Rules that do not change

- The catalog, the trails, the lessons and the cards stay free, with or without an account. Paying never unlocks a
  video or a lesson list: the YouTube API terms do not let a site charge for access to YouTube content, and it would
  go against the project.
- What a plan sells is the AI (more use, a choice of model) and a site without ads.
- Every AI call goes through our server. No provider key ever reaches the browser.

## Tiers (draft)

| Tier | Price | Ads | AI budget a month | Models |
| --- | --- | --- | --- | --- |
| No account | free | yes | per address limit (`AI_PER_DAY`) | DeepSeek only |
| Account | free | yes | US$ 0.25–0.50 | DeepSeek only |
| Supporter | R$ 5 | no | US$ 0.50 | DeepSeek only |
| Plus | R$ 15–20 | no | US$ 3–5 | a closed list, chosen by the person |

Notes on the numbers:

- R$ 5 is about US$ 0.90 at R$ 5.50 to the dollar. Payment fees (card a few percent, Pix less), the fee OpenRouter
  charges on credit purchases and IOF on an international card all come out of that. A US$ 1 budget on the R$ 5 tier
  loses money whenever someone uses all of it, so it starts at US$ 0.50, or the price goes to R$ 7–10.
- A budget in dollars follows the cost of each model; a count of questions would not. The page shows it as a share
  ("você usou 40% da IA deste mês"), not in dollars.
- The Plus model list is closed and has a price ceiling per model, so one question can't spend the month.
- Monthly budgets reset on the 1st (UTC), like the rest of the counters.

## How to meter (suggestion)

Two ways to cap each person's spending:

1. **Metering on our server (recommended).** One OpenRouter key, with a monthly limit set at OpenRouter as the hard
   stop. Each answer comes with its cost (`usage` in the response); the server adds it to the person's month in SQLite
   and refuses new calls when the budget runs out. One key to protect, the budget works for any model, and the site
   can show how much is left.
2. **One OpenRouter key per account.** OpenRouter creates keys through its management API, each with a dollar `limit`
   and a `limit_reset` (daily, weekly, monthly). It enforces the cap even if our code has a bug, but it means thousands of
   keys to create, store encrypted, rotate and delete with the account. Worth it only if each person ever calls the
   provider with their own key, which this project does not plan.

Start with 1. Keep the global daily cap (`AI_DAILY_CAP`) and the OpenRouter monthly limit as the last guards.

## Many accounts to get more free AI

A free budget invites people to open several accounts. In order, from least to most invasive:

- Already in place: only verified e-mails sign in, one account per e-mail, a global daily cap, and free AI counted
  per account and per address together, so a second account on the same connection shares the address limit.
- Keep the free budget small enough that farming accounts isn't worth the trouble; the paid tiers are where the real
  budget is.
- New accounts get the free budget after a few days, or after some study activity (lessons watched, notes).
- GitHub returns the account's creation date: a GitHub account created minutes ago can wait for the budget.
- Cloudflare Turnstile on sign-in, if bots show up. It needs a CSP change for its script and frame.
- Avoid device fingerprinting ("assinatura de rastreio"): under the LGPD it is personal data, it needs a legal basis
  and a line in the privacy policy, and it gets in the way of people who share a computer (schools, libraries).
  Paid tiers don't need any of this: payment already ties the account to a person.

## What goes in git and what stays in the environment

The code is open, so the rules are public: how sign-ins link, how limits count. Security doesn't rest on hiding a
rule. What never goes to git: keys and OAuth secrets, the numbers that tune abuse limits (`AI_*`, already read from
the environment) and the list of admins. All of these live in `.env` on the server.

## Admin panel (idea)

- **Who.** E-mails in `ADMIN_EMAILS` (environment, not git), and optionally a Google Workspace domain in
  `ADMIN_GOOGLE_DOMAIN`. They count only when the sign-in proves the address now: Google, for a Gmail address or
  through the domain's `hd` claim. A verified e-mail on GitHub can be old or recycled. Checking membership of a
  GitHub organization would make everyone grant `read:org` at sign-in. The check runs on every request, so removing
  an e-mail and restarting ends that person's access.
- **What it shows.** Totals only: accounts, sign-ins per day, active sessions, AI questions today against the
  limits, the AI spending of the month. It never shows anyone's notes, progress or cards. The LGPD asks for the
  minimum, and running the site doesn't need them.
- **What it manages.** End someone's sessions, delete an account on request, block an account from the AI, turn the
  AI on or off, change limits.
- **Settings vs `.env`.** Limits and switches that should change without a deploy go in a `settings` table, editable
  by an admin, with the environment values as defaults. Keys, secrets and `PUBLIC_URL` stay only in `.env`, never
  shown or edited on the web: otherwise a stolen admin session would hand over the keys. Every admin change goes to
  a log (who, when, before and after).
- **Protection.** Admin routes refuse requests from other sites, ask for a sign-in from the last 12 hours, and answer
  404 to anyone else.

## Ads

- Only after there is search traffic, with a cookie banner before the ad script (LGPD) and the CSP opened only for
  the ad domain.
- Never inside or over the player, and never in a way that hides YouTube's own ads. The safest start is ads only on
  pages without a player (catalog lists, trail and subject pages), and to check the YouTube Developer Policies on ads
  next to YouTube content before putting any on a lesson page.

## Payments

Mercado Pago or Stripe, with Pix. Card data stays with the provider. Before charging: CNPJ, invoices, the Consumer
Protection Code (7-day withdrawal, cancellation as easy as signing up) and the e-commerce decree (name, CNPJ and
contact on the site). The full list is in [TODO.md](../TODO.md).

## To confirm before charging

- The current text of the YouTube API Services Developer Policies on monetization: ads on pages with YouTube content,
  the "independent value" of the site, and subscriptions. The YouTube API's audit form asks whether the app charges
  users and whether ads are sold next to the player, so a paid plan may trigger a compliance review.
- OpenRouter: the credit purchase fee, the monthly limit on the main key, and how cost comes back in each response.
