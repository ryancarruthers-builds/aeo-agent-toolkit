#!/usr/bin/env python3
"""
score.py: demand-weighted mention rate per cluster, the headline number of the
AI visibility review.

    python3 score.py N_JSON MENTIONS_JSON [--workspace DIR] [--extra EXTRA_JSON] [--per-prompt]

N_JSON        answers per prompt: {"rows": [{"prompt_id", "n"}]}
MENTIONS_JSON answers naming each brand, per prompt: {"rows": [{"prompt_id", "entity_name", "r"}]}
--workspace   the brand workspace (default: nearest folder at or above the current one with brand.json).
              Reads brand.json, panel.tsv and, if present, baseline.tsv.
--extra       optional {prompt_id: {brand: answers}} for brands your tracker does not track
--per-prompt  also print your rate per prompt next to its baseline

panel.tsv columns: code  prompt_id  cluster  in_goal  keyword  weight  named_tool  prompt_text
baseline.tsv columns: code  our_pct  answers  note   (note "provisional" = under 4 weekly runs)

Method (references/method.md owns the rationale):
- rate(brand, prompt) = answers naming the brand / answers to the prompt
- cluster rate = sum(weight * rate) / sum(weight), over in_goal prompts only
- on "[tool] alternatives" prompts the named tool counts as 0 (its answers stay in the denominator)
- brand names your tracker splits are merged using brand.json "tracker_aliases"
  ({"Canonical Name": ["substring", ...]}); your own brand.json name and aliases merge too
"""

import json
import os
import sys


def find_workspace(start):
    d = os.path.abspath(start)
    while True:
        if os.path.exists(os.path.join(d, "brand.json")):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            sys.exit("No brand.json found. Pass --workspace or run inside the brand workspace.")
        d = parent


def read_tsv(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        header = f.readline().rstrip("\n").split("\t")
        for line in f:
            if line.strip():
                rows.append(dict(zip(header, line.rstrip("\n").split("\t"))))
    return rows


def main(argv):
    def opt(name):
        if name in argv:
            i = argv.index(name); v = argv[i + 1]; del argv[i:i + 2]; return v
    ws = opt("--workspace") or find_workspace(os.getcwd())
    extra_path = opt("--extra")
    per_prompt = "--per-prompt" in argv
    files = [a for a in argv if not a.startswith("--")]
    if len(files) < 2:
        sys.exit(__doc__)

    brand = json.load(open(os.path.join(ws, "brand.json")))
    US = brand["name"]
    aliases = {US: [US.lower()] + [a.lower() for a in brand.get("aliases", [])]}
    for canon, subs in (brand.get("tracker_aliases") or {}).items():
        aliases[canon] = [s.lower() for s in subs]

    def norm(name):
        low = name.lower()
        for canon, subs in aliases.items():
            if any(s == low or (len(s) > 3 and s in low) for s in subs):
                return canon
        return name

    N = {r["prompt_id"]: r["n"] for r in json.load(open(files[0]))["rows"]}
    R = {}
    for r in json.load(open(files[1]))["rows"]:
        d = R.setdefault(r["prompt_id"], {})
        e = norm(r["entity_name"])
        d[e] = max(d.get(e, 0), r["r"])
    if extra_path:
        for p, brands in json.load(open(extra_path)).items():
            for b, v in brands.items():
                R.setdefault(p, {}).setdefault(norm(b), v)

    panel = read_tsv(os.path.join(ws, "panel.tsv"))
    base, provisional = {}, set()
    bpath = os.path.join(ws, "baseline.tsv")
    if os.path.isfile(bpath):
        for b in read_tsv(bpath):
            base[b["code"]] = float(b["our_pct"])
            if b.get("note") == "provisional":
                provisional.add(b["code"])
    else:
        print("NOTE: no baseline.tsv yet. This run can become the baseline: save each prompt's rate there.\n")
    if provisional:
        print(f"NOTE: provisional baselines for {', '.join(sorted(provisional))}. "
              f"Re-baseline them before reading their trend (method.md > Provisional baselines).\n")
    missing = [x["code"] for x in panel if x["in_goal"] == "yes" and not N.get(x["prompt_id"])]
    if missing:
        print(f"WARNING: no answers in the window for prompts {', '.join(missing)}; "
              f"they are left out of their cluster. Check the date range and that they still run.\n")

    clusters = []
    for x in panel:
        if x["cluster"] not in clusters:
            clusters.append(x["cluster"])

    for c in clusters:
        ps = [x for x in panel if x["cluster"] == c and x["in_goal"] == "yes" and N.get(x["prompt_id"])]
        if not ps:
            continue

        def rate(b):
            num = den = 0.0
            for x in ps:
                n = N[x["prompt_id"]]
                m = 0 if norm(x.get("named_tool") or "") == b else R.get(x["prompt_id"], {}).get(b, 0)
                w = int(x["weight"])
                num += w * m / n
                den += w
            return 100 * num / den

        brands = set()
        for x in ps:
            brands |= set(R.get(x["prompt_id"], {}))
        rivals = sorted(brands - {US}, key=lambda b: -rate(b))[:3]
        us = rate(US)
        lead = rivals[0] if rivals else None
        print(f"{c} ({len(ps)} prompts, {sum(N[x['prompt_id']] for x in ps)} answers)")
        if lead:
            print(f"  {US}: {us:.0f}%   leader: {lead} {rate(lead):.0f}%   gap: {us - rate(lead):+.0f} pts")
        else:
            print(f"  {US}: {us:.0f}%   (no other brand named)")
        for b in rivals[1:]:
            print(f"  next: {b} {rate(b):.0f}%")
        if per_prompt:
            for x in ps:
                now = 100 * R.get(x["prompt_id"], {}).get(US, 0) / N[x["prompt_id"]]
                b = base.get(x["code"])
                if b is None:
                    trend = "no baseline"
                elif now - b >= 5:
                    trend = "up"
                elif b - now >= 5:
                    trend = "down"
                else:
                    trend = "flat"
                if x["code"] in provisional:
                    trend += " (provisional baseline)"
                bs = f"{b:.0f}%" if b is not None else "n/a"
                print(f"    #{x['code']} w{x['weight']:>5}  now {now:3.0f}%  baseline {bs:>4}  {trend}   {x['prompt_text'][:60]}")
        print()


if __name__ == "__main__":
    main(sys.argv[1:])
