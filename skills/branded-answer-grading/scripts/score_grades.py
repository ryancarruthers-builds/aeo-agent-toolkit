#!/usr/bin/env python3
"""
score_grades.py: turn one month's graded answers into the two branded numbers.

    python3 score_grades.py grades.jsonl [more.jsonl ...] [--workspace DIR]

Reads <workspace>/branded-prompts.tsv (code, set, prompt_id, text, baseline, graded_n) and,
if present, the goals in brand.json: {"grading_goals": {"facts": 0.80, "vs": 0.50}}.
Input: JSON lines as in references/rubric.md (code, grade, response_id, ...).

Rules:
  - Branded facts accuracy = Correct / (Correct + Wrong + Outdated), pooled over every
    answer to the facts prompts. Not covered answers are left out of both sides.
  - Branded vs win rate = Win / (Win + Loss + Tie), pooled over the vs prompts. Ties count.
  - Pooled baseline = the graded_n-weighted mean of the prompts' baselines.
  - Per prompt, the same ratio against that prompt's baseline, direction only
    (moves under 5 points are flat; with under 30 answers, under 10 points).
  - Duplicate response_ids are counted once (last line wins).
"""
import collections
import csv
import json
import os
import sys

OK = {"facts": {"Correct"}, "vs": {"Win"}}
COUNTED = {"facts": {"Correct", "Wrong", "Outdated"}, "vs": {"Win", "Loss", "Tie"}}


def find_workspace(start):
    d = os.path.abspath(start)
    while True:
        if os.path.exists(os.path.join(d, "brand.json")):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            sys.exit("No brand.json found. Pass --workspace or run inside the brand workspace.")
        d = parent


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def main(argv):
    ws = None
    if "--workspace" in argv:
        i = argv.index("--workspace"); ws = argv[i + 1]; del argv[i:i + 2]
    ws = ws or find_workspace(os.getcwd())
    brand = json.load(open(os.path.join(ws, "brand.json")))
    goals = brand.get("grading_goals") or {}
    prompts = {r["code"]: r for r in csv.DictReader(open(os.path.join(ws, "branded-prompts.tsv")), delimiter="\t")}

    rows = {}
    for p in argv:
        for line in open(p, encoding="utf-8"):
            if line.strip():
                r = json.loads(line)
                rows[r.get("response_id") or f"{p}:{len(rows)}"] = r
    by = collections.defaultdict(collections.Counter)
    claims = collections.Counter()
    unknown = set()
    for r in rows.values():
        if r["code"] not in prompts:
            unknown.add(r["code"]); continue
        s = prompts[r["code"]]["set"]
        if r["grade"] not in COUNTED[s] | {"Not covered"}:
            sys.exit(f"{r['code']}: grade '{r['grade']}' isn't valid for a {s} prompt")
        by[r["code"]][r["grade"]] += 1
        if r["grade"] in ("Wrong", "Outdated") and r.get("wrong_claim"):
            src = r.get("cited_source", "")
            site = src.split("/")[2] if "://" in src else "no citation"
            claims[(r["wrong_claim"].strip().lower(), site)] += 1
    if unknown:
        print(f"ignored codes not in branded-prompts.tsv: {sorted(unknown)}")

    for s, label in (("facts", "Branded facts accuracy"), ("vs", "Branded vs win rate")):
        codes = [c for c, p in prompts.items() if p["set"] == s]
        ok = sum(by[c][g] for c in codes for g in OK[s])
        n = sum(by[c][g] for c in codes for g in COUNTED[s])
        rate = ok / n if n else 0
        w = [(num(prompts[c]["baseline"]), num(prompts[c].get("graded_n")) or 1) for c in codes if num(prompts[c]["baseline"]) is not None]
        base = sum(b * k for b, k in w) / sum(k for _, k in w) if w else None
        extra = (f"  baseline {base * 100:.0f}%" if base is not None else "  no baseline yet") + \
                (f"  goal {goals[s] * 100:.0f}%" if s in goals else "")
        print(f"{label}: {rate * 100:.0f}% ({ok}/{n}){extra}")
        for c in codes:
            p = prompts[c]
            k = sum(by[c][g] for g in COUNTED[s])
            if not k:
                print(f"  {c}: no graded answers"); continue
            r = sum(by[c][g] for g in OK[s]) / k
            b = num(p["baseline"])
            if b is None:
                print(f"  {c}: {r * 100:.0f}% ({k} graded)  no baseline  {p['text']}"); continue
            d = (r - b) * 100
            word = "flat" if abs(d) < (10 if k < 30 else 5) else ("up" if d > 0 else "down")
            print(f"  {c}: {r * 100:.0f}% ({k} graded) vs {b * 100:.0f}%  {word}  {p['text']}")
    if claims:
        print("Most repeated wrong claims (answers | claim | cited site):")
        for (c, site), k in claims.most_common(10):
            print(f"  {k:>3}  {c} | {site}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
