#!/usr/bin/env python3
"""
analyze.py: the counting half of compare-page-review. Every number in the findings
comes from here, never from an agent's summary.

  python3 analyze.py sources answers.json --page yourbrand.com/compare/<slug> [--out DIR]
      Citation counts per prompt and engine, the most-cited pages, every #:~:text=
      fragment (fragments.json), and reading batches (batches/*.json, one prompt x up
      to 3 engines each).

  python3 analyze.py heat coded_*.jsonl --page yourbrand.com/compare/<slug>
      Heat map counts: answers and lifts per page section from the agents' hints. A fact
      in two sections ("hero card + table") is one row, counted once.

  python3 analyze.py coded coded_vs_*.jsonl coded_alt_*.jsonl [--split-date YYYY-MM-DD]
      The step 5 comparison: "vs" answers that cite our page against those that don't
      (verdict, wrong facts about us and about the competitor, framing, facts we want), and
      the "alternatives" picture. --split-date counts citing answers before and after a
      page change, per wrong-fact theme, from each row's created_at.

Rows in answers.json need: id, base_prompt, model, response, created_at, sources[{url, normalized_url}].
--page must be the full path, domain included (yourbrand.com/compare/<slug>): a bare "compare/<slug>" also
matches other sites' compare pages.
A prompt is "vs" if its base_prompt contains " vs ", otherwise "alternatives".
"""
import argparse, collections, json, os, re, sys, urllib.parse

def kind(base_prompt):
    return "vs" if " vs " in f" {base_prompt.lower()} " else "alt"

def norm(u):
    return (u or "").lower().rstrip("/").replace("https://", "").replace("http://", "").replace("www.", "")

def sources(args):
    rows = json.load(open(args.answers))
    page = norm(args.page)
    if "/" not in page or "." not in page.split("/")[0]:
        sys.exit("--page must include your domain, e.g. yourbrand.com/compare/<slug>")
    own = page.split("/")[0]
    out = args.out or os.path.dirname(os.path.abspath(args.answers))
    os.makedirs(out, exist_ok=True)
    by = collections.defaultdict(lambda: [0, 0])
    top = collections.Counter()
    frags = collections.defaultdict(list)
    for r in rows:
        urls = {norm(s.get("normalized_url") or s.get("url")).split("#")[0] for s in r.get("sources") or []}
        for u in urls:
            top[u] += 1
        key = (r["base_prompt"], r["model"])
        by[key][1] += 1
        if any(u.startswith(page) for u in urls):
            by[key][0] += 1
        for s in r.get("sources") or []:
            url = s.get("url") or ""
            if "#:~:text=" in url:
                f = urllib.parse.unquote(url.split("#:~:text=", 1)[1])
                n = norm(s.get("normalized_url") or url).split("#")[0]
                if f not in frags[n]:
                    frags[n].append(f)
    print(f"{len(rows)} answers\n\nAnswers citing {page}:")
    for bp in sorted({k[0] for k in by}):
        c = sum(v[0] for k, v in by.items() if k[0] == bp); t = sum(v[1] for k, v in by.items() if k[0] == bp)
        print(f"  {bp}: {c}/{t}  " + ", ".join(f"{k[1]} {v[0]}/{v[1]}" for k, v in sorted(by.items()) if k[0] == bp))
    print("\nMost-cited pages:")
    for u, n in top.most_common(15):
        print(f"  {n:4}  {u}{'   <- ours' if u.startswith(page) else ''}")
    ours = {k: v for k, v in frags.items() if k.startswith(page)}
    # A fragment also lifted from another page on our domain is site nav or template copy.
    elsewhere = {f for k, v in frags.items() if k.startswith(own) and not k.startswith(page) for f in v}
    print(f"\nExact-passage fragments on our page: {sum(len(v) for v in ours.values())}")
    for k, v in ours.items():
        for f in v:
            # Menu labels run together ("buildersSandbox environmentsProduct") when a fragment spans nav links.
            navlike = f in elsewhere or len(re.findall(r"[a-z][A-Z]", f)) >= 2
            print(f"  - {f}" + ("   <- looks like site nav/template copy: check, and leave it out of the heat map" if navlike else ""))
    json.dump(frags, open(os.path.join(out, "fragments.json"), "w"), indent=1)
    bdir = os.path.join(out, "batches"); os.makedirs(bdir, exist_ok=True)
    groups = collections.defaultdict(list)
    for r in rows:
        groups[r["base_prompt"]].append(r)
    names = []
    for bp, rs in groups.items():
        models = sorted({r["model"] for r in rs})
        for i in range(0, len(models), 3):
            ms = set(models[i:i + 3])
            name = f"{kind(bp)}_{i // 3 + 1}.json"
            json.dump([r for r in rs if r["model"] in ms], open(os.path.join(bdir, name), "w"))
            names.append(f"{name} ({sum(r['model'] in ms for r in rs)} answers: {', '.join(sorted(ms))})")
    print("\nReading batches in " + bdir + ":\n  " + "\n  ".join(names))

def fact_key(x, n=80):
    """A wrong fact is a string or {fact, theme, source}; count by theme when the agent gave one."""
    if isinstance(x, dict):
        x = x.get("theme") or x.get("fact") or x.get("text") or ""
    return str(x).strip().lower()[:n]

def pct(a, b):
    return f"{a}/{b} ({round(100 * a / b) if b else 0}%)"

def coded(args):
    vs, alt = [], []
    for f in args.files:
        for line in open(f):
            if line.strip():
                r = json.loads(line)
                r.setdefault("_batch", os.path.basename(f).replace("coded_", "").replace(".jsonl", ""))
                (vs if "cites_our_compare_page" in r else alt).append(r)
    if vs:
        print(f'"vs" answers: {len(vs)}')
        for label, grp in (("cite our page", [r for r in vs if r["cites_our_compare_page"]]),
                           ("don't cite it", [r for r in vs if not r["cites_our_compare_page"]])):
            if not grp:
                continue
            v = collections.Counter(r.get("verdict") for r in grp)
            wrong = sum(bool(r.get("wrong_or_stale_facts")) for r in grp)
            wrong_c = sum(bool(r.get("wrong_competitor_facts")) for r in grp)
            fr = collections.Counter(x for r in grp for x in r.get("our_framing") or [])
            print(f"\n  Answers that {label}: {len(grp)}")
            print("    verdict: " + ", ".join(f"{k} {n}" for k, n in v.most_common()))
            print(f"    any wrong fact about us: {pct(wrong, len(grp))}")
            print(f"    any wrong competitor fact: {pct(wrong_c, len(grp))}")
            print(f"    state at least one target fact: {pct(sum(bool(r.get('target_facts_stated')) for r in grp), len(grp))}")
            tf = collections.Counter(x for r in grp for x in r.get("target_facts_stated") or [])
            if tf:
                print("    target facts: " + ", ".join(f"{k} {n}" for k, n in tf.most_common(8)))
            print("    our framing: " + ", ".join(f"{k} {n}" for k, n in fr.most_common(8)))
        comp = collections.Counter(x for r in vs for k in r if k.endswith("_framing") and k != "our_framing" for x in r[k] or [])
        print("\n  Competitor framing: " + ", ".join(f"{k} {n}" for k, n in comp.most_common(8)))
        w = collections.Counter(fact_key(x) for r in vs for x in r.get("wrong_or_stale_facts") or [])
        print("  Wrong facts: " + "; ".join(f"{k} ({n})" for k, n in w.most_common(12)))
        wc = collections.Counter(fact_key(x) for r in vs if r["cites_our_compare_page"] for x in r.get("wrong_competitor_facts") or [])
        print("  Wrong competitor facts in citing answers: " + "; ".join(f"{k} ({n})" for k, n in wc.most_common(12)))
        cite = [r for r in vs if r["cites_our_compare_page"]]
        vb = collections.Counter((r.get("_batch"), r.get("verdict")) for r in cite)
        print("  Verdict by batch (check the agents agree on the tie-break): " + ", ".join(f"{b} {v} {n}" for (b, v), n in sorted(vb.items(), key=str)))
        if args.split_date:
            for label, grp in (("before", [r for r in cite if (r.get("created_at") or "") < args.split_date]),
                               ("on/after", [r for r in cite if (r.get("created_at") or "") >= args.split_date])):
                t = collections.Counter(fact_key(x, 60) for r in grp for x in r.get("wrong_competitor_facts") or [])
                print(f"  Citing answers {label} {args.split_date}: {len(grp)}; wrong competitor fact {pct(sum(bool(r.get('wrong_competitor_facts')) for r in grp), len(grp))}; " + "; ".join(f"{k} ({n})" for k, n in t.most_common(6)))
            if not any(r.get("created_at") for r in cite):
                print("  (no created_at in the coded rows: add it to the brief, or the split is meaningless)")
    if alt:
        print(f'\n"alternatives" answers: {len(alt)}')
        named = [r for r in alt if r.get("we_are_named")]
        print(f"  We are named: {pct(len(named), len(alt))}")
        print("  Our rank: " + ", ".join(f"#{k} {n}" for k, n in sorted(collections.Counter(r.get('our_rank') for r in named).items(), key=lambda x: (x[0] is None, x[0] or 0))))
        print("  Top pick: " + ", ".join(f"{k} {n}" for k, n in collections.Counter(r.get("top_pick") for r in alt).most_common(6)))
        print("  Our label: " + "; ".join(f"{k} ({n})" for k, n in collections.Counter(r.get("our_label") for r in named if r.get("our_label")).most_common(6)))
        print("  Our pages cited: " + ", ".join(f"{k} {n}" for k, n in collections.Counter(norm(u) for r in alt for u in r.get("our_sources_cited") or []).most_common(8)))
        w = collections.Counter(fact_key(x) for r in alt for x in r.get("wrong_or_stale_facts") or [])
        print("  Wrong facts: " + "; ".join(f"{k} ({n})" for k, n in w.most_common(8)))

def heat(args):
    """Heat map counts from the agents' lifted_passage_hints: answers and lifts per section.
    A section label joined with " + " (the same fact in two sections) stays one row, so it
    is counted once."""
    page = norm(args.page)
    answers = collections.defaultdict(set); lifts = collections.Counter(); unassigned = []
    citing = set(); traced = set()
    for f in args.files:
        for line in open(f):
            if not line.strip():
                continue
            r = json.loads(line)
            if r.get("cites_our_compare_page"):
                citing.add(r["id"])
            for h in r.get("lifted_passage_hints") or []:
                if not isinstance(h, dict) or not norm(h.get("source")).split("#")[0].startswith(page):
                    continue
                sec = " + ".join(sorted({x.strip().lower() for x in str(h.get("section") or "").split("+") if x.strip()}))
                if not sec:
                    unassigned.append(h.get("text") or h.get("passage") or ""); continue
                answers[sec].add(r["id"]); lifts[sec] += 1; traced.add(r["id"])
    print(f"Sections by answers that copy from them (lifts in brackets):")
    for sec, ids in sorted(answers.items(), key=lambda x: (-len(x[1]), x[0])):
        print(f"  {len(ids):4} answers ({lifts[sec]} lifts)  {sec}")
    print(f"\nCiting answers with a traceable lift: {len(citing & traced)}/{len(citing)}")
    if unassigned:
        print(f"Hints on our page with no section ({len(unassigned)}), map these by hand:")
        for t in unassigned[:20]:
            print(f"  - {t[:120]}")

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("sources"); s.add_argument("answers"); s.add_argument("--page", required=True); s.add_argument("--out")
    c = sp.add_parser("coded"); c.add_argument("files", nargs="+"); c.add_argument("--split-date")
    h = sp.add_parser("heat"); h.add_argument("files", nargs="+"); h.add_argument("--page", required=True)
    a = ap.parse_args()
    {"sources": sources, "coded": coded, "heat": heat}[a.cmd](a)

if __name__ == "__main__":
    main()
