"""Poll Chelsea news accounts on X and push new tweets to a Discord webhook."""
import asyncio
import json
import os
import re
from datetime import datetime, timedelta, timezone

import httpx
from twikit import Client

# Everything these accounts post is Chelsea content — no filter.
DEDICATED = ['CFCPys', 'AbsoluteChelsea', 'TheBlueDodger', 'BobbyVincentFL',
             'NizaarKinsella', 'Plettigoal']
# General accounts — only pass tweets mentioning #cfc or Chelsea.
GENERAL = ['FabrizioRomano', 'TheAthletic', 'Matt_Law_DT']

STATE_FILE = 'state.json'
MAX_AGE = timedelta(hours=2)  # never post older than this, whatever state says
ENV = ['X_USERNAME', 'X_EMAIL', 'X_PASSWORD', 'DISCORD_WEBHOOK_URL']


def relevant(screen_name: str, text: str) -> bool:
    if screen_name in DEDICATED:
        return True
    return re.search(r'#cfc|chelsea', text, re.I) is not None


def post_to_discord(webhook: str, name: str, tweet_id: str, text: str) -> None:
    content = f'**{name}**\n{text[:1800]}\nhttps://fixupx.com/{name}/{tweet_id}'
    httpx.post(webhook, json={'content': content}).raise_for_status()


async def main() -> None:
    missing = [k for k in ENV if not os.environ.get(k)]
    if missing:
        print(f'missing secrets {missing}; nothing to do')
        return

    client = Client('en-US')
    await client.login(
        auth_info_1=os.environ['X_USERNAME'],
        auth_info_2=os.environ['X_EMAIL'],
        password=os.environ['X_PASSWORD'],
        cookies_file='cookies.json',
    )

    state = json.load(open(STATE_FILE)) if os.path.exists(STATE_FILE) else {}
    cutoff = datetime.now(timezone.utc) - MAX_AGE
    to_post = []

    for name in DEDICATED + GENERAL:
        user = await client.get_user_by_screen_name(name)
        tweets = await user.get_tweets('Tweets', count=20)
        last_id = int(state.get(name, 0))
        newest = last_id
        for t in tweets:
            tid = int(t.id)
            newest = max(newest, tid)
            if tid <= last_id or t.retweeted_tweet:
                continue
            if t.created_at_datetime < cutoff:
                continue
            text = t.full_text or t.text
            if relevant(name, text):
                to_post.append((t.created_at_datetime, name, t.id, text))
        state[name] = newest
        await asyncio.sleep(2)  # ponytail: fixed pacing keeps the burner low-profile

    for _, name, tid, text in sorted(to_post):
        post_to_discord(os.environ['DISCORD_WEBHOOK_URL'], name, tid, text)
        await asyncio.sleep(1)  # stay under Discord webhook rate limit

    with open(STATE_FILE, 'w') as f:
        json.dump(state, f, indent=1, sort_keys=True)
    print(f'posted {len(to_post)} tweets')


if __name__ == '__main__':
    asyncio.run(main())
