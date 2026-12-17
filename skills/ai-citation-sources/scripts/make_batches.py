"""Pick the most-cited pages from cited-pages.tsv and split them into one batch file per agent worker.

usage (inside a cluster folder):  python3 -I <skill>/scripts/make_batches.py [--top 40] [--workers 4] [--skip-own]
writes batch1.txt .. batchN.txt, one tab-separated line per page: url, owner, topic, prompts
"""
import argparse, csv, glob, os

ap = argparse.ArgumentParser()
ap.add_argument('--top', type=int, default=40)
ap.add_argument('--workers', type=int, default=4)
ap.add_argument('--skip-own', action='store_true', help='leave out your own pages (for facts-only runs)')
a = ap.parse_args()

pages = []
for r in csv.DictReader(open('cited-pages.tsv'), delimiter='\t'):
    if '/' not in r['url'] or r['url'] in ('youtube.com/watch', 'youtube.com/shorts'):
        continue  # bare homepages and video URLs Athena stripped of their id can't be read
    if a.skip_own and r['owner'] == 'ours':
        continue
    pages.append(r)
pages = pages[:a.top]
for f in glob.glob('batch*.txt'):
    os.remove(f)
for i in range(a.workers):
    with open(f'batch{i + 1}.txt', 'w') as f:
        f.write('\n'.join(f"https://{r['url']}\t{r['owner']}\t{r['topic']}\t{r['prompts']}" for r in pages[i::a.workers]) + '\n')
print(f"{len(pages)} pages in {a.workers} batches, {sum(int(r['cites']) for r in pages)} citations")
