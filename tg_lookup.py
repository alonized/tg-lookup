"""tg-lookup: what Telegram shows the public about a username, channel or group, no account needed.

Reads the public t.me preview pages. For channels it also pulls recent posts
(date, views, text) and every outbound link and @mention in them.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
import urllib.request
from collections import Counter

__version__ = "0.1.0"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"


def _get(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode("utf-8", "replace")


def _text(fragment: str) -> str:
    fragment = re.sub(r"<br\s*/?>", "\n", fragment)
    return html.unescape(re.sub(r"<[^>]+>", "", fragment)).strip()


def _div(page: str, cls: str) -> str | None:
    m = re.search(rf'<div class="{cls}[^"]*"[^>]*>([\s\S]*?)</div>', page)
    return _text(m.group(1)) if m else None


def parse_profile(page: str, name: str) -> dict:
    title = _div(page, "tgme_page_title")
    extra = _div(page, "tgme_page_extra")
    desc = _div(page, "tgme_page_description")
    img = re.search(r'<img class="tgme_page_photo_image[^"]*" src="([^"]+)"', page)
    if not title:
        return {"username": name, "exists": False}
    r: dict = {"username": name, "exists": True, "name": title, "verified": "verified-icon" in page}
    if desc and not re.match(r"(If you have Telegram|You can contact)", desc):
        r["bio"] = desc
    r["photo"] = html.unescape(img.group(1)) if img else None
    kind = "user"
    if extra:
        if "subscriber" in extra:
            kind = "channel"
        elif "member" in extra:
            kind = "group"
        nums = re.findall(r"[\d\s]+(?= (?:subscriber|member|online))", extra)
        counts = [int(n.replace(" ", "")) for n in nums if n.strip()]
        if counts:
            r["members"] = counts[0]
        if len(counts) > 1:
            r["online"] = counts[1]
        if kind == "user" and extra.startswith("@"):
            r["handle"] = extra
    if kind == "user" and "Preview channel" in page:
        kind = "channel"
    r["type"] = kind
    return r


POST = re.compile(r'<div class="tgme_widget_message_wrap[\s\S]*?(?=<div class="tgme_widget_message_wrap|<div class="tgme_widget_message_centered|$)')


def parse_posts(page: str) -> list[dict]:
    posts = []
    for block in POST.findall(page):
        text = re.search(r'<div class="tgme_widget_message_text[^"]*"[^>]*>([\s\S]*?)</div>', block)
        date = re.search(r'<time datetime="([^"]+)"', block)
        views = re.search(r'<span class="tgme_widget_message_views">([^<]+)</span>', block)
        link = re.search(r'data-post="([^"]+)"', block)
        body = text.group(1) if text else ""
        posts.append({
            "post": f"https://t.me/{link.group(1)}" if link else None,
            "date": date.group(1) if date else None,
            "views": views.group(1).strip() if views else None,
            "text": _text(body)[:280],
            "links": sorted({html.unescape(u) for u in re.findall(r'href="(https?://[^"]+)"', body) if "t.me/" not in u}),
            "mentions": sorted({m.lower() for m in re.findall(r"@([A-Za-z][A-Za-z0-9_]{3,31})", _text(body))}),
        })
    return posts


def lookup(name: str, posts: bool = True) -> dict:
    name = name.strip().lstrip("@").replace("https://t.me/", "").strip("/")
    r = parse_profile(_get(f"https://t.me/{name}"), name)
    if r.get("exists") and posts and r.get("type") == "channel":
        try:
            ps = parse_posts(_get(f"https://t.me/s/{name}"))
        except Exception:
            ps = []
        if ps:
            r["recent_posts"] = ps
            r["top_domains"] = Counter(re.sub(r"^https?://(www\.)?([^/]+).*", r"\2", u) for p in ps for u in p["links"]).most_common(8)
            r["top_mentions"] = Counter(m for p in ps for m in p["mentions"]).most_common(8)
    return r


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="tg-lookup", description="public telegram info, no account needed")
    ap.add_argument("names", nargs="+", help="usernames, @handles or t.me links")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--no-posts", action="store_true")
    ap.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    a = ap.parse_args(argv)
    res = [lookup(n, posts=not a.no_posts) for n in a.names]
    if a.json:
        print(json.dumps(res, indent=2, ensure_ascii=False)); return 0
    for r in res:
        print(f"\n@{r['username']}")
        if not r["exists"]:
            print("  not found (or name is free)"); continue
        print(f"  type        {r['type']}{'  ✓ verified' if r['verified'] else ''}")
        print(f"  name        {r['name']}")
        for k in ("bio", "members", "online", "photo"):
            if r.get(k) is not None:
                print(f"  {k:<12}{r[k]}")
        for p in r.get("recent_posts", [])[-5:]:
            print(f"  · {(p['date'] or '')[:10]}  {p['views'] or '':>6}  {p['text'][:70]!r}")
        if r.get("top_domains"):
            print("  links to    " + ", ".join(f"{d} ×{n}" for d, n in r["top_domains"]))
        if r.get("top_mentions"):
            print("  mentions    " + ", ".join(f"@{d} ×{n}" for d, n in r["top_mentions"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
