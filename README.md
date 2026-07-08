# news-feed-x

Chelsea FC news feed: polls 9 X accounts every 10 minutes via GitHub Actions
and pushes new tweets to a Discord channel webhook.

Dedicated Chelsea accounts pass through unfiltered; general accounts
(FabrizioRomano, TheAthletic, Matt_Law_DT) are filtered to tweets containing
`#cfc` or "chelsea" (case-insensitive). Retweets are skipped. Nothing older
than 2 hours is ever posted, so the first run can't flood the channel.

## Setup

1. **Burner X account** — create a fresh X account (never your real one; it
   will eventually get flagged, since twikit is an unofficial client and
   against X ToS — the cost is remaking the burner).
2. **Discord webhook** — in your Discord channel: Settings → Integrations →
   Webhooks → New Webhook → Copy URL.
3. **Repo secrets** — in this repo on GitHub: Settings → Secrets and
   variables → Actions, add:
   - `X_USERNAME` — burner's @handle
   - `X_EMAIL` — burner's email
   - `X_PASSWORD` — burner's password
   - `DISCORD_WEBHOOK_URL` — the webhook URL
4. The workflow runs every 10 minutes. Trigger it manually from the Actions
   tab ("news feed" → Run workflow) to test. Until secrets are set, runs
   exit harmlessly with "missing secrets".

## Maintenance you signed up for

- Burner account banned → make a new one, update the secrets.
- twikit stops working after an X change → `pip install -U twikit` locally,
  check its GitHub issues.
- Edit the account lists at the top of [feed.py](feed.py).
