#!/usr/bin/env python3
"""Report posts on suganthan.com that references/sources.md does not list.

Reads rss.xml, not llms.txt: llms.txt was 11 posts behind when this was written
(38 entries against 49 in the feed), and it silently omits the newest work.
"""
import re, subprocess, sys, urllib.error, urllib.request, pathlib, datetime

FEED = "https://suganthan.com/rss.xml"
HERE = pathlib.Path(__file__).resolve().parent.parent
SOURCES = HERE / "references" / "sources.md"


def fetch(url: str) -> str:
    """The site 403s a bare Python user-agent, so send one; fall back to curl."""
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; aeo-agent-toolkit)"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.read().decode("utf-8", "replace")
    except (urllib.error.URLError, urllib.error.HTTPError):
        return subprocess.run(["curl", "-sL", "--max-time", "30", url],
                              capture_output=True, text=True, check=True).stdout


def feed_posts():
    """slug -> pubDate (YYYY-MM-DD or '') for every /blog/ item in the feed."""
    xml = fetch(FEED)
    out = {}
    for item in re.findall(r"<item>(.*?)</item>", xml, re.S):
        m = re.search(r"suganthan\.com/blog/([a-z0-9-]+)", item)
        if not m:
            continue
        d = re.search(r"<pubDate>(.*?)</pubDate>", item)
        date = ""
        if d:
            try:
                date = datetime.datetime.strptime(
                    d.group(1).strip()[:16], "%a, %d %b %Y"
                ).strftime("%Y-%m-%d")
            except ValueError:
                pass
        out[m.group(1)] = date
    return out


def catalogued():
    text = SOURCES.read_text()
    # slugs sit in the first column of the tier tables, backticked or bare
    return {s for s in re.findall(r"^\|\s*`?([a-z0-9][a-z0-9-]{5,})`?\s*\|", text, re.M)}


def main() -> int:
    posts, known = feed_posts(), catalogued()
    missing = sorted(((d, s) for s, d in posts.items() if s not in known), reverse=True)
    print(f"feed: {len(posts)} posts | catalogue: {len(known)} entries")
    if not missing:
        print("catalogue is current.")
        return 0
    print(f"\nUNCATALOGUED ({len(missing)}), newest first:")
    for date, slug in missing:
        print(f"  {date or '(no date)'}  {slug}")
    print(
        "\nFetch any that bear on the question before answering:\n"
        '  curl -sL -H "Accept: text/markdown" https://suganthan.com/blog/<slug>/\n'
        "Then add a row to references/sources.md under the right tier."
    )
    return 1


if __name__ == "__main__":
    sys.exit(main())
