#!/usr/bin/env python3
"""Prompt research helper: prepare answers for coding, then count what the coded answers took from where.

Run with python3 -I. Works on one folder per prompt (or per topic), laid out as:
  answers.json        answers from your AI visibility tracker: {"responses": [...]} or a list, possibly merged from several files.
                      Each answer: id, created_at, model, prompt_id, base_prompt, mentioned (bool: names your brand),
                      sources [urls], and response text (optional for `recurring`)
  answers/aNN.json    one file per answer (written by `prep`)
  pages/<name>.md     saved text of each cited page (name rule: page_name() below)
  coded/aNN.jsonl     one claim per line plus a summary line (written by the coding agents)

Commands
  prep  <folder> [--batches N] [--sample N]
      Splits answers.json into answers/aNN.json (sorted by date, then engine), lists every cited URL with its
      page file name and whether it is saved yet (pages_todo.txt), and writes batches/batch_K.txt with the
      answer files for each coding agent. Re-running overwrites answers/aNN.json with the same content.
      --sample N codes only N answers, spread evenly across engines and dates (default for a deep trace: 12).
      The chosen files go to sample.txt; `count` then counts only those, and pages_todo.txt lists only their
      sources.
  recurring <folder> [--site yourbrand.com] [--top 8]
      Topic sweep, before any deep trace. answers.json here holds answers for many prompts in one topic, pulled
      without answer text (sources and prompt_id are enough, and much smaller).
      Prints, as markdown:
        - named / cited runs per engine, with the sample size (engines differ in what they show; never pool)
        - each prompt's named / cited rate, its group and the likely problem (retrieval, consensus, framing)
        - pages cited across the most prompts: these are what the engines keep choosing however the question is
          asked, so they are the pages to profile. Ranked by prompts, then answers.
        - domains cited across the most prompts
        - our own pages and how many prompts cite them
      Writes recurring.json, and pages_todo.txt (url, file name, role) with three groups to save and profile with
      references/page-features.md: the top N recurring third-party pages, our most-cited page, and up to
      --controls one-off pages (cited for one prompt only, listicle-like where possible). The one-off pages are
      the comparison group (pages in the same answers as a recurring page come first, so they were retrieved
      for the same question but weren't chosen again): a feature only counts as a lesson if the recurring pages have it and these don't.
  check <folder>
      Spot-checks the coding: for every exact-match claim, looks for its source_quote in the saved page text
      (case, spacing, punctuation and markdown ignored; "..." splits a quote into parts that must all appear).
      Prints the share confirmed and lists misses. Expect ~90%; misses are usually elided table cells. Under 80%
      means an agent retyped quotes: re-run its batch.
  count <folder> [--site yourbrand.com] [--split-date YYYY-MM-DD]
      Reads answers/ and coded/ and prints, as markdown:
        - answers that name and cite the site, per engine
        - cited vs used per domain. "Cited" = the domain is in the answer's sources. "Used" = at least one claim
          in that answer matched a page on that domain as exact or paraphrase AND was not a consensus claim.
          A consensus claim is one the coder also found on 2+ other cited pages (also_on): many pages say it, so
          no single page gets credit. "consistent" and "none" do not count as used either.
        - consensus claims, listed, so the line everyone repeats is visible
        - how claims were traced: match grade counts, share with no displayed source, per engine. "No displayed
          source" is not the same as the model's own knowledge: engines also use pages they retrieve but don't
          show (Perplexity hides most of them).
        - vendors named, by number of answers
        - our site: claims taken from it, and the summaries' "skipped" notes
      With --split-date, also prints the site rows before and after that date (to check a page edit).
      Also writes count.json with the same numbers.

Rules the counts follow (so they can be done by hand without code execution):
  - Domain = host without www., last two labels (docs.foo.com -> foo.com). youtu.be counts as youtube.com.
  - Count answers, not claims, for cited/used and vendors. One answer quoting a page five times is one answer.
  - Empty answers (no response text) are left out of every count and reported separately.
  - Answers vary a lot run to run (Ahrefs, Oct 2026: half of citations are gone the next day, most come back).
    Every table shows its n; treat anything under 10 answers as a pattern to check, not a measurement.
"""
import argparse, collections, glob, json, os, re, sys
from urllib.parse import urlparse

USED = ("exact", "paraphrase")
LISTY = re.compile(r"best|top|alternative|-vs-|compar|review|tools|software", re.I)


def consensus(c):
    return len(c.get("also_on") or []) >= 2


def used(c):
    return c.get("match") in USED and not consensus(c)


def domain(u):
    if not u:
        return None
    h = urlparse(u if "://" in u else "https://" + u).netloc.lower().split(":")[0]
    if h.startswith("www."):
        h = h[4:]
    if h == "youtu.be":
        return "youtube.com"
    p = h.split(".")
    if len(p) >= 3 and p[-2] in ("co", "com", "org", "net", "ac", "gov") and len(p[-1]) == 2:
        return ".".join(p[-3:])
    return ".".join(p[-2:]) if len(p) >= 2 else h


def page_name(u):
    """URL -> pages/ file name: drop scheme, www., query and fragment; / becomes _; .md on the end.
    YouTube watch pages keep the video id: youtube.com_watch_<id>.md"""
    pu = urlparse(u if "://" in u else "https://" + u)
    host = pu.netloc.lower()
    if host.startswith("www."):
        host = host[4:]
    if host in ("youtube.com", "m.youtube.com") and pu.path == "/watch":
        m = re.search(r"(?:^|&)v=([^&]+)", pu.query)
        if m:
            return f"youtube.com_watch_{m.group(1)}.md"
    if host == "youtu.be":
        return f"youtube.com_watch_{pu.path.strip('/')}.md"
    name = (host + pu.path).rstrip("/").replace("/", "_")
    return name + ".md"


def load_raw(folder):
    d = json.load(open(os.path.join(folder, "answers.json")))
    rows = d["responses"] if isinstance(d, dict) else d
    seen, out = set(), []
    for r in rows:
        if r["id"] in seen:
            continue
        seen.add(r["id"])
        out.append(r)
    return sorted(out, key=lambda r: (r["created_at"], r["model"]))


def spread(files, models, n):
    """Pick n answer files spread evenly across engines, and across dates within each engine."""
    by = collections.OrderedDict()
    for f, m in zip(files, models):
        by.setdefault(m, []).append(f)
    quota, left = {}, n
    engines = sorted(by, key=lambda m: len(by[m]))
    for i, m in enumerate(engines):
        quota[m] = min(len(by[m]), left // (len(engines) - i))
        left -= quota[m]
    pick = []
    for m in by:
        fs, q = by[m], quota[m]
        if q:
            pick += [fs[round(j * (len(fs) - 1) / max(1, q - 1))] for j in range(q)] if q > 1 else [fs[len(fs) // 2]]
    return sorted(set(pick))


def prep(folder, nbatches, sample=None):
    rows = load_raw(folder)
    os.makedirs(os.path.join(folder, "answers"), exist_ok=True)
    urls = collections.OrderedDict()
    files = []
    for i, r in enumerate(rows, 1):
        srcs = [s["url"] if isinstance(s, dict) else s for s in r.get("sources") or []]
        o = {
            "file": f"a{i:02d}", "id": r["id"], "date": r["created_at"][:10], "model": r["model"],
            "prompt": r.get("prompt") or r.get("base_prompt"),
            "mentioned": r.get("mentioned"), "cited": r.get("cited"), "sources": srcs,
            "response": r.get("response") or "",
        }
        json.dump(o, open(os.path.join(folder, "answers", o["file"] + ".json"), "w"), indent=1)
        files.append((o["file"], bool(o["response"].strip()), o["model"], srcs))
    live = [f for f, ok, _, _ in files if ok]
    sp = os.path.join(folder, "sample.txt")
    if sample and sample < len(live):
        models = {f: m for f, _, m, _ in files}
        live = spread(live, [models[f] for f in live], sample)
        open(sp, "w").write("\n".join(live) + "\n")
    elif os.path.exists(sp):
        os.remove(sp)
    for f, _, _, srcs in files:
        if f in live:
            for u in srcs:
                urls.setdefault(u, page_name(u))
    pages = os.path.join(folder, "pages")
    os.makedirs(pages, exist_ok=True)
    todo = [(u, n) for u, n in urls.items() if not os.path.exists(os.path.join(pages, n))]
    with open(os.path.join(folder, "pages_todo.txt"), "w") as f:
        for u, n in todo:
            f.write(f"{u}\t{n}\n")
    bdir = os.path.join(folder, "batches")
    os.makedirs(bdir, exist_ok=True)
    for old in glob.glob(os.path.join(bdir, "batch_*.txt")):
        os.remove(old)
    n = max(1, min(nbatches, len(live)))
    for k in range(n):
        part = live[k::n]
        open(os.path.join(bdir, f"batch_{k+1}.txt"), "w").write("\n".join(part) + "\n")
    empty = [f for f, ok, _, _ in files if not ok]
    by_model = collections.Counter(r["model"] for r in rows)
    print(f"{len(rows)} answers ({len(empty)} empty: {', '.join(empty) or 'none'}), engines: {dict(by_model)}")
    if os.path.exists(sp):
        print(f"Sample: {len(live)} answers spread across engines and dates -> sample.txt: {', '.join(live)}")
    print(f"{len(urls)} cited URLs, {len(urls)-len(todo)} already saved, {len(todo)} to fetch -> pages_todo.txt")
    print(f"{n} batches -> batches/ (answers dealt round-robin so each batch mixes engines and dates)")


def pct(a, b):
    return f"{round(100*a/b)}%" if b else "-"


def count(folder, site, split_date):
    answers = {}
    for f in sorted(glob.glob(os.path.join(folder, "answers", "a*.json"))):
        a = json.load(open(f))
        answers[a["file"]] = a
    claims, summaries = [], {}
    for f in sorted(glob.glob(os.path.join(folder, "coded", "*.jsonl"))):
        for line in open(f):
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            if r.get("type") == "summary":
                summaries[r["file"]] = r
            else:
                claims.append(r)
    live = {k: a for k, a in answers.items() if a["response"].strip()}
    sp = os.path.join(folder, "sample.txt")
    sampled = os.path.exists(sp)
    if sampled:
        keep = set(open(sp).read().split())
        live = {k: a for k, a in live.items() if k in keep}
        claims = [c for c in claims if c["file"] in keep]
        summaries = {k: v for k, v in summaries.items() if k in keep}
    empty = sorted(k for k, a in answers.items() if not a["response"].strip())
    missing = sorted(set(live) - set(summaries) - {c["file"] for c in claims})
    out = []
    P = out.append
    P(f"# Counts: {len(live)} answers with text ({len(empty)} empty: {', '.join(empty) or 'none'}), {len(claims)} claims")
    if sampled:
        P(f"Sample of {len(live)} answers (sample.txt), spread across engines and dates.")
    if len(live) < 10:
        P("Small sample: read these numbers as patterns to check, not measurements.")
    if missing:
        P(f"\n**Not coded yet:** {', '.join(missing)}")

    # named / cited per engine
    sd = domain(site)
    P(f"\n## {site}: named and cited, per engine")
    P("| Engine | Answers | Names us | Cites us | Uses our page |")
    P("|---|---|---|---|---|")
    used_by = collections.defaultdict(set)
    for c in claims:
        if used(c) and c.get("source_url"):
            used_by[domain(c["source_url"])].add(c["file"])
    eng = collections.defaultdict(list)
    for k, a in live.items():
        eng[a["model"]].append(k)
    tot = [0, 0, 0, 0]
    for m in sorted(eng):
        ks = eng[m]
        named = sum(1 for k in ks if live[k].get("mentioned") or summaries.get(k, {}).get("we_named"))
        cites = sum(1 for k in ks if any(domain(u) == sd for u in live[k]["sources"]))
        uses = sum(1 for k in ks if k in used_by[sd])
        P(f"| {m} | {len(ks)} | {named} | {cites} | {uses} |")
        for i, v in enumerate((len(ks), named, cites, uses)):
            tot[i] += v
    P(f"| **All** | {tot[0]} | {tot[1]} | {tot[2]} | {tot[3]} |")

    # cited vs used
    cited_by = collections.defaultdict(set)
    for k, a in live.items():
        for u in a["sources"]:
            cited_by[domain(u)].add(k)
    doms = set(cited_by) | set(used_by)
    rows = sorted(doms, key=lambda d: (-len(used_by[d]), -len(cited_by[d]), d))
    P("\n## Cited vs used, per domain (answers)")
    P("Used = an exact or paraphrase claim traced to that domain and not also on 2+ other cited pages (consensus). A domain can be used without being in the source list (rare; usually a footnote mismatch).")
    P("| Domain | Cited in | Used in | Used when cited |")
    P("|---|---|---|---|")
    shown = 0
    for d in rows:
        if d == sd or (shown < 20 and (len(used_by[d]) >= 2 or len(cited_by[d]) >= 4)):
            both = len(used_by[d] & cited_by[d])
            mark = "**" if d == sd else ""
            P(f"| {mark}{d}{mark} | {len(cited_by[d])} | {len(used_by[d])} | {pct(both, len(cited_by[d]))} |")
            shown += d != sd

    # consensus
    cons = [c for c in claims if consensus(c)]
    P(f"\n## Consensus claims: {len(cons)} of {len(claims)} ({pct(len(cons), len(claims))})")
    P("Lines the coders found on 3+ cited pages. No one page gets credit; changing them takes many pages, not ours.")
    for c in cons[:10]:
        P(f"- [{c.get('vendor')}] \"{c['claim'][:110]}\" ({1 + len(c['also_on'])} pages)")

    # tracing quality
    P("\n## How claims were traced")
    mc = collections.Counter(c.get("match") for c in claims)
    P("Match grades: " + ", ".join(f"{k} {v} ({pct(v, len(claims))})" for k, v in mc.most_common()))
    P("| Engine | Claims | No displayed source |")
    P("|---|---|---|")
    for m in sorted(eng):
        cs = [c for c in claims if c["file"] in eng[m]]
        nn = sum(1 for c in cs if c.get("match") == "none")
        P(f"| {m} | {len(cs)} | {nn} ({pct(nn, len(cs))}) |")
    tc = collections.Counter(c.get("type") for c in claims)
    P("Claim types: " + ", ".join(f"{k} {v}" for k, v in tc.most_common()))

    # vendors
    vend = collections.defaultdict(set)
    for k, s in summaries.items():
        for v in s.get("vendors_in_order") or []:
            vend[v.strip()].add(k)
    for c in claims:
        if c.get("vendor") and c.get("type") in ("recommendation", "best_for"):
            vend[c["vendor"].strip()].add(c["file"])
    P(f"\n## Vendors named (answers, of {len(live)})")
    P(", ".join(f"{v} {len(ks)}" for v, ks in sorted(vend.items(), key=lambda x: -len(x[1]))[:25]))
    bf = collections.defaultdict(list)
    for c in claims:
        if c.get("type") == "best_for" and c.get("vendor"):
            bf[c["vendor"].strip()].append(c["claim"])
    P("\n## Best-for lines per vendor (top 8 vendors; read these to name the job slots)")
    for v, ks in sorted(vend.items(), key=lambda x: -len(x[1]))[:8]:
        lines = bf.get(v, [])
        P(f"- **{v}** ({len(lines)} lines): " + " | ".join(l[:90] for l in lines[:4]))

    # our site
    ours = [c for c in claims if domain(c.get("source_url")) == sd and used(c)]
    P(f"\n## What answers took from {site} ({len(ours)} claims)")
    for c in ours:
        P(f"- {c['file']} {c.get('model')} {c.get('date')}: [{c.get('vendor')}] \"{c['claim'][:120]}\" ({c['match']})")
    on_page = sum(1 for c in claims if c.get("our_page_has") == "yes")
    P(f"\nClaims our page also states: {on_page} of {len(claims)} ({pct(on_page, len(claims))}). High = we say what answers say but aren't the page they take it from.")
    P("\n## Skipped on our page (agent notes, citing answers only)")
    for k, s in sorted(summaries.items()):
        if s.get("cites_us") and s.get("skipped_on_our_page"):
            P(f"- {k}: {s['skipped_on_our_page'][:220]}")

    if split_date:
        P(f"\n## Before / after {split_date}")
        for label, ks in (("before", [k for k in live if live[k]["date"] < split_date]),
                          ("on/after", [k for k in live if live[k]["date"] >= split_date])):
            named = sum(1 for k in ks if live[k].get("mentioned") or summaries.get(k, {}).get("we_named"))
            cites = sum(1 for k in ks if k in cited_by[sd])
            uses = sum(1 for k in ks if k in used_by[sd])
            P(f"- {label}: {len(ks)} answers, names us {named}, cites {cites}, uses {uses}")

    text = "\n".join(out)
    print(text)
    json.dump({
        "answers": len(live), "empty": empty, "claims": len(claims),
        "cited": {d: sorted(v) for d, v in cited_by.items()},
        "used": {d: sorted(v) for d, v in used_by.items()},
        "vendors": {v: sorted(k) for v, k in vend.items()},
        "match": dict(mc), "consensus": len(cons), "sampled": sampled,
    }, open(os.path.join(folder, "count.json"), "w"), indent=1)


def recurring(folder, site, top, controls=4):
    rows = load_raw(folder)
    sd = domain(site)
    prompts = collections.OrderedDict()
    page_p, page_a, page_e = (collections.defaultdict(set) for _ in range(3))
    dom_p, dom_a = collections.defaultdict(set), collections.defaultdict(set)
    for r in rows:
        pid = r.get("prompt_id") or r.get("base_prompt") or r.get("prompt")
        st = prompts.setdefault(pid, {"text": r.get("base_prompt") or r.get("prompt"), "n": 0, "named": 0, "cited": 0})
        st["n"] += 1
        st["named"] += bool(r.get("mentioned"))
        srcs = [s["url"] if isinstance(s, dict) else s for s in r.get("sources") or []]
        st["cited"] += any(domain(u) == sd for u in srcs) or bool(r.get("cited"))
        seen = set()
        for u in srcs:
            k = page_name(u)[:-3]
            if k in seen:
                continue
            seen.add(k)
            page_p[k].add(pid); page_a[k].add(r["id"]); page_e[k].add(r["model"])
            page_e[k + "#url"] = page_e.get(k + "#url") or {u}
            dom_p[domain(u)].add(pid); dom_a[domain(u)].add(r["id"])
    N = len(prompts)
    out = []
    P = out.append
    P(f"# Topic sweep: {N} prompts, {len(rows)} answers")
    P("\n## Per engine (runs that name / cite us)")
    P("Engines differ in what they show and when they search; don't pool them. Small n = check, not measure.")
    P("| Engine | Runs | Names us | Cites us |")
    P("|---|---|---|---|")
    eng = collections.defaultdict(lambda: [0, 0, 0])
    for r in rows:
        e = eng[r["model"]]
        e[0] += 1
        e[1] += bool(r.get("mentioned"))
        e[2] += any(domain(s["url"] if isinstance(s, dict) else s) == sd for s in r.get("sources") or []) or bool(r.get("cited"))
    for m in sorted(eng):
        n_, a_, b_ = eng[m]
        P(f"| {m}{' (small)' if n_ < 10 else ''} | {n_} | {a_} ({pct(a_, n_)}) | {b_} ({pct(b_, n_)}) |")
    P("\n## Prompts: named and cited")
    P("| Prompt | Answers | Names us | Cites us | Group | Likely problem |")
    P("|---|---|---|---|---|---|")
    PROBLEM = {"neither": "retrieval", "cited, not named": "consensus", "named, not cited": "framing",
               "named + cited": "framing"}
    def grp(st):
        nm, ct = st["named"] / st["n"] >= 0.2, st["cited"] / st["n"] >= 0.2
        return {(1, 1): "named + cited", (1, 0): "named, not cited", (0, 1): "cited, not named", (0, 0): "neither"}[(nm, ct)]
    for pid, st in sorted(prompts.items(), key=lambda x: (grp(x[1]), -x[1]["cited"])):
        P(f"| {(st['text'] or '')[:70]} | {st['n']}{'*' if st['n'] < 10 else ''} | {pct(st['named'], st['n'])} | {pct(st['cited'], st['n'])} | {grp(st)} | {PROBLEM[grp(st)]} |")
    P("Group cut-off: 20% of a prompt's answers. * = under 10 answers. Likely problem is a starting guess for step 3:")
    P("retrieval = engines don't find our pages; consensus = they find us but third parties don't recommend us;")
    P("framing = we're named, so check the slot and facts answers give us.")
    gc = collections.Counter(PROBLEM[grp(st)] for st in prompts.values())
    P("Prompts by likely problem: " + ", ".join(f"{k} {v}" for k, v in gc.most_common()))
    keys = [k for k in page_p if not k.endswith("#url")]
    ranked = sorted(keys, key=lambda k: (-len(page_p[k]), -len(page_a[k]), k))
    P(f"\n## Pages cited across the most prompts (of {N})")
    P("| Page | Prompts | Answers | Engines |")
    P("|---|---|---|---|")
    for k in ranked[:25]:
        mark = "**" if domain(next(iter(page_e[k + '#url']))) == sd else ""
        P(f"| {mark}{next(iter(page_e[k + '#url']))}{mark} | {len(page_p[k])} | {len(page_a[k])} | {len(page_e[k])} |")
    P(f"\n## Domains cited across the most prompts (of {N})")
    P(", ".join(f"{d} {len(v)}" for d, v in sorted(dom_p.items(), key=lambda x: (-len(x[1]), -len(dom_a[x[0]])))[:20]))
    ours = [k for k in ranked if domain(next(iter(page_e[k + '#url']))) == sd]
    P(f"\n## Our pages ({len(ours)})")
    for k in ours[:15]:
        P(f"- {next(iter(page_e[k + '#url']))}: {len(page_p[k])} prompts, {len(page_a[k])} answers")
    if not ours:
        P("- none cited: this topic is a retrieval problem before it is a copy problem")
    url = lambda k: next(iter(page_e[k + "#url"]))
    rec = [k for k in ranked if domain(url(k)) != sd and len(page_p[k]) >= 2][:top]
    rec_dom = {domain(url(k)) for k in rec}
    oneoff = [k for k in reversed(ranked) if len(page_p[k]) == 1 and domain(url(k)) not in rec_dom | {sd}]
    beside = set().union(*(page_a[k] for k in rec)) if rec else set()
    oneoff.sort(key=lambda k: (not (page_a[k] & beside), not LISTY.search(url(k)), -len(page_a[k])))
    ctrl, cdom = [], set()
    for k in oneoff:
        if len(ctrl) < controls and domain(url(k)) not in cdom:
            ctrl.append(k); cdom.add(domain(url(k)))
    P(f"\n## Comparison pages ({len(ctrl)}): cited for one prompt only, beside a recurring page where possible")
    for k in ctrl:
        P(f"- {url(k)}: 1 prompt, {len(page_a[k])} answers")
    picks = [(k, "recurring") for k in rec] + [(k, "ours") for k in ours[:1]] + [(k, "control") for k in ctrl]
    os.makedirs(os.path.join(folder, "pages"), exist_ok=True)
    with open(os.path.join(folder, "pages_todo.txt"), "w") as f:
        for k, role in picks:
            u = url(k)
            if not os.path.exists(os.path.join(folder, "pages", page_name(u))):
                f.write(f"{u}\t{page_name(u)}\t{role}\n")
    print("\n".join(out))
    print(f"\n{len(picks)} pages to profile -> pages_todo.txt ({len(rec)} recurring, {min(1, len(ours))} ours, {len(ctrl)} comparison)")
    json.dump({
        "prompts": {str(k): v for k, v in prompts.items()},
        "pages": [{"url": next(iter(page_e[k + "#url"])), "prompts": len(page_p[k]), "answers": len(page_a[k]),
                   "engines": sorted(page_e[k])} for k in ranked[:100]],
        "profile": [{"url": url(k), "role": role} for k, role in picks],
    }, open(os.path.join(folder, "recurring.json"), "w"), indent=1)


def norm(t):
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t or "")
    return re.sub(r"[^a-z0-9]+", " ", t.lower()).strip()


def check(folder):
    pages = {}
    ok, miss, nopage = 0, [], 0
    for f in sorted(glob.glob(os.path.join(folder, "coded", "*.jsonl"))):
        for line in open(f):
            if not line.strip():
                continue
            c = json.loads(line)
            if c.get("type") == "summary" or c.get("match") != "exact" or not c.get("source_url"):
                continue
            n = page_name(c["source_url"])
            if n not in pages:
                fp = os.path.join(folder, "pages", n)
                pages[n] = norm(open(fp, errors="ignore").read()) if os.path.exists(fp) else None
            if pages[n] is None:
                nopage += 1
                continue
            parts = [norm(x) for x in re.split(r"\.\.\.|…", c.get("source_quote") or "") if norm(x)]
            if parts and all(p in pages[n] for p in parts):
                ok += 1
            else:
                miss.append(f"{c['file']} #{c.get('claim_n')} {n}: {(c.get('source_quote') or '')[:100]}")
    tot = ok + len(miss)
    print(f"Exact quotes confirmed in saved page text: {ok} of {tot} ({pct(ok, tot)}); {nopage} with no saved page")
    for m in miss:
        print("  miss:", m)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p1 = sub.add_parser("prep")
    p1.add_argument("folder")
    p1.add_argument("--batches", type=int, default=4)
    p1.add_argument("--sample", type=int)
    p4 = sub.add_parser("recurring")
    p4.add_argument("folder")
    p4.add_argument("--site", help="your domain; default: first domain in brand.json")
    p4.add_argument("--top", type=int, default=8)
    p4.add_argument("--controls", type=int, default=4)
    p3 = sub.add_parser("check")
    p3.add_argument("folder")
    p2 = sub.add_parser("count")
    p2.add_argument("folder")
    p2.add_argument("--site", help="your domain; default: first domain in brand.json")
    p2.add_argument("--split-date")
    a = ap.parse_args()
    if getattr(a, "site", "x") is None:
        d = os.path.abspath(a.folder)
        while not os.path.exists(os.path.join(d, "brand.json")) and os.path.dirname(d) != d:
            d = os.path.dirname(d)
        bj = os.path.join(d, "brand.json")
        if not os.path.exists(bj):
            sys.exit("Pass --site yourbrand.com, or run inside a brand workspace with brand.json.")
        a.site = json.load(open(bj))["domains"][0]
    if a.cmd == "prep":
        prep(a.folder, a.batches, a.sample)
    elif a.cmd == "recurring":
        recurring(a.folder, a.site, a.top, a.controls)
    elif a.cmd == "check":
        check(a.folder)
    else:
        count(a.folder, a.site, a.split_date)
