"""Turn the citation pull into one row per cited page, tagged by owner and topic.

usage (run inside a cluster folder of the brand workspace):  python3 -I <skill>/scripts/tag_owners.py
reads   cited-raw.json, prompts.tsv                                  (required)
        cited-dates.json, cited-mentions.json, competitors.json,
        extra-competitors.txt, hold-list.tsv                         (optional, cluster folder)
        brand.json, competitors.txt, hold-list.tsv                   (brand workspace, found by walking up)
writes  cited-pages.tsv, sorted by citations, and prints citation share by owner

Owner rules, in order: ours (brand.json domains) > video > forum > review site > competitor > neutral list
(the path looks like a list or comparison) > other.
"""
import collections, csv, datetime, json, os, re

REVIEW = {'g2.com', 'capterra.com', 'gartner.com', 'trustradius.com', 'getapp.com', 'softwareadvice.com',
          'producthunt.com', 'alternativeto.net', 'sourceforge.net', 'trustpilot.com', 'saasworthy.com',
          'softwaresuggest.com', 'crozdesk.com', 'peerspot.com'}
FORUM = {'reddit.com', 'quora.com', 'stackexchange.com', 'stackoverflow.com', 'news.ycombinator.com',
         'indiehackers.com'}
VIDEO = {'youtube.com', 'youtu.be', 'vimeo.com'}
LISTY = re.compile(r'best|top-?\d|alternative|-vs-|/vs/|compare|comparison|review|tools|software|platforms', re.I)


def find_workspace():
    d = os.getcwd()
    while True:
        if os.path.exists(os.path.join(d, 'brand.json')):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            raise SystemExit('No brand.json found in this folder or above. See docs/brand-workspace.md.')
        d = parent


def rows(path):
    return json.load(open(path))['rows'] if os.path.exists(path) else []


def lines(path):
    if not os.path.exists(path):
        return []
    return [l.strip().lower() for l in open(path) if l.strip() and not l.startswith('#')]


def bare(x):
    return x.lower().removeprefix('https://').removeprefix('http://').removeprefix('www.').strip('/')


def matches(domain, domains):
    d = bare(domain)
    return any(d == x or d.endswith('.' + x) for x in domains)


WS = find_workspace()
brand = json.load(open(os.path.join(WS, 'brand.json')))
OURS = {bare(d) for d in brand['domains']}

comp = set(lines(os.path.join(WS, 'competitors.txt'))) | set(lines('extra-competitors.txt'))
if os.path.exists('competitors.json'):  # a tracker's competitor export, e.g. Athena get_competitors
    for c in json.load(open('competitors.json')).get('competitors', []):
        for x in [c.get('normalized_url', '')] + c.get('identifiers', []):
            x = bare(x)
            if '.' in x and ' ' not in x and '@' not in x and '/' not in x:
                comp.add(x)
comp = {bare(c) for c in comp}


def owner(domain, url):
    if matches(domain, OURS): return 'ours'
    if matches(domain, VIDEO): return 'video'
    if matches(domain, FORUM): return 'forum'
    if matches(domain, REVIEW): return 'review-site'
    if matches(domain, comp): return 'competitor'
    return 'neutral-list' if LISTY.search(url.split('/', 1)[-1] if '/' in url else '') else 'other'


prompts = {r['prompt_id']: r for r in csv.DictReader(open('prompts.tsv'), delimiter='\t')}
hold = {}  # pages not to contact yet, e.g. an outreach test still running: url <tab> reason
for p in (os.path.join(WS, 'hold-list.tsv'), 'hold-list.tsv'):
    if os.path.exists(p):
        hold.update({bare(r['url']): r.get('reason', 'hold') for r in csv.DictReader(open(p), delimiter='\t')})

pages = collections.defaultdict(lambda: {'cites': 0, 'by_prompt': collections.Counter(), 'weeks': set()})
for r in rows('cited-raw.json'):
    if r['prompt_id'] not in prompts:
        continue
    p = pages[r['normalized_url']]
    p['domain'] = r['domain']; p['cites'] += r['cites']; p['by_prompt'][r['prompt_id']] += r['cites']
if not pages:
    raise SystemExit('No rows in cited-raw.json match a prompt_id in prompts.tsv.')
have_dates = os.path.exists('cited-dates.json')
for r in rows('cited-dates.json'):
    if r['normalized_url'] in pages:  # count ISO weeks, so an extra mid-week run isn't an extra week
        y, w, _ = datetime.date.fromisoformat(r['date'][:10]).isocalendar()
        pages[r['normalized_url']]['weeks'].add((y, w))
have_mentions = os.path.exists('cited-mentions.json')
mentions = {r['normalized_url'] for r in rows('cited-mentions.json')}

out = []
for url, p in pages.items():
    by_topic = collections.Counter()
    for pid, n in p['by_prompt'].items():
        by_topic[prompts[pid]['topic']] += n
    topic = by_topic.most_common(1)[0][0]
    out.append({
        'url': url, 'domain': p['domain'], 'owner': owner(p['domain'], url), 'cites': p['cites'],
        'n_prompts': len(p['by_prompt']),
        'prompts': ','.join(sorted(prompts[pid].get('code') or pid[:8] for pid in p['by_prompt'])),
        'topic': topic,
        'topic_prompts': sum(1 for pid in p['by_prompt'] if prompts[pid]['topic'] == topic),
        'topics': ','.join(t for t, _ in by_topic.most_common()),
        'weeks': len(p['weeks']) if have_dates else '',
        'mentions_us': ('yes' if url in mentions else 'no') if have_mentions else '',
        'hold': hold.get(bare(url), ''),
    })
out.sort(key=lambda r: -r['cites'])
with open('cited-pages.tsv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0]), delimiter='\t')
    w.writeheader(); w.writerows(out)

tot = sum(r['cites'] for r in out)
share = collections.Counter()
for r in out:
    share[r['owner']] += r['cites']
print(f"{len(out)} pages, {tot} citations")
for k, v in share.most_common():
    print(f"  {k:13} {v / tot * 100:4.0f}%")
