# tg-lookup

What Telegram shows the public about a username, channel or group. **No account, no API keys, no login.**

```
$ tg-lookup durov telegram

@durov
  type        channel  ✓ verified
  name        Pavel Durov
  bio         ...
  members     ...
  · 2024-11-30   3.1M  '...'
  links to    telegram.org ×4, x.com ×1
  mentions    @telegram ×3

@telegram
  ...
```
<sub>example output</sub>

For **channels** it also reads the public web preview (`t.me/s/<name>`) and pulls:

- the latest posts with date, view count and text
- every **outbound link** and the domains a channel links to most
- every **@mention**, ranked, which is how you find related channels, admins and bots

For **users** you get display name, bio and profile photo; for **groups** the member and online counts.

```bash
pip install git+https://github.com/alonized/tg-lookup
tg-lookup @somechannel https://t.me/somegroup someuser
tg-lookup somechannel --json > channel.json
```

Pure Python standard library. Only reads pages anyone can open in a browser.

MIT
