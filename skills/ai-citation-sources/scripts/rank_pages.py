"""Join the fact-checker output with citation data and rank pages by opportunity, grouped by topic.

usage (inside a cluster folder):  python3 -I <skill>/scripts/rank_pages.py
reads   cited-pages.tsv, checks-*.jsonl, weights.json (optional, overrides PLAY_WEIGHT for this cluster)
writes  plays.tsv (topics ordered by total opportunity, pages by score), prints the top 15

opportunity = citations x distinct prompts in the page's topic x play weight
"""
import csv, glob, json, os

# Tune here, or per cluster in weights.json, e.g. {"1": 3} for a facts-focused cluster.
PLAY_WEIGHT = {
    3: 3,  # ask to be included
    2: 2,  # improve how a page describes us
    4: 2,  # update our own page
    1: 1,  # correct the record
    8: 1,  # reply in discussions and reviews
    9: 1,  # learn from a competitor's page
    5: 1, 6: 1, 7: 1,  # page-level checks rarely pick these; they show up in also_plays
}
PLAY_NAME = {1: 'Correct the record', 2: 'Improve description', 3: 'Ask to be included', 4: 'Update our page',
             5: 'Page for one prompt', 6: 'Topic hub', 7: 'Creators/experts', 8: 'Reply in thread',
             9: 'Learn from competitor'}
if os.path.exists('weights.json'):
    PLAY_WEIGHT.update({int(k): v for k, v in json.load(open('weights.json')).items()})


def norm(u):
    return u.split('://', 1)[-1].removeprefix('www.').rstrip('/')


cited = {r['url']: r for r in csv.DictReader(open('cited-pages.tsv'), delimiter='\t')}
out, unreachable = [], 0
for f in sorted(glob.glob('checks-*.jsonl')):
    for line in open(f):
        if not line.strip():
            continue
        c = json.loads(line)
        if c.get('status') != 'ok':
            unreachable += 1
            continue
        u = norm(c['url']); m = cited.get(u)
        if not m:
            print('not in cited-pages.tsv:', u); continue
        play = int(c.get('play') or 0)
        score = int(m['cites']) * int(m['topic_prompts']) * PLAY_WEIGHT.get(play, 0)
        out.append({
            'topic': m['topic'], 'url': u, 'owner': m['owner'], 'page_type': c.get('page_type', ''),
            'cites': int(m['cites']), 'topic_prompts': int(m['topic_prompts']), 'weeks': m.get('weeks', ''),
            'play': play, 'play_name': PLAY_NAME.get(play, '?'),
            'also_plays': ','.join(str(p) for p in c.get('also_plays') or []),
            'lists_us': c.get('lists_us'), 'position': c.get('our_position'),
            'list_length': c.get('list_length'), 'recommends': c.get('recommends'),
            'wrong_facts': len(c.get('stale_facts') or []), 'old_framing': len(c.get('old_framing') or []),
            'score': score, 'hold': m.get('hold', ''), 'play_reason': c.get('play_reason', ''),
        })

if not out:
    raise SystemExit('No checked pages found (checks-*.jsonl). Run the fact-checker step first.')
no_play = [r['url'] for r in out if not r['play']]
if no_play:
    raise SystemExit(f"{len(no_play)} of {len(out)} checked pages have no play. The workers ran an old agent "
                     "definition (a session caches agent types at start): rerun them as general-purpose agents told "
                     "to read agents/cited-page-fact-checker.md, or start a new session.")

topic_total = {}
for r in out:
    topic_total[r['topic']] = topic_total.get(r['topic'], 0) + r['score']
out.sort(key=lambda r: (-topic_total[r['topic']], -r['score']))
with open('plays.tsv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0]), delimiter='\t')
    w.writeheader(); w.writerows(out)

print(f"{len(out)} pages ranked, {unreachable} unreachable. Topics: " +
      ', '.join(f"{t} {s}" for t, s in sorted(topic_total.items(), key=lambda x: -x[1])))
for r in sorted(out, key=lambda r: -r['score'])[:15]:
    flag = f"  [hold: {r['hold']}]" if r['hold'] else ''
    print(f"{r['score']:>6}  play {r['play']} {r['play_name']:<22} {r['owner']:<12} {r['url']}{flag}")
