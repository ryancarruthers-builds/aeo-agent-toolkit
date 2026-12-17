#!/usr/bin/env python3
"""
check_draft.py: lint one publisher-outreach email before it becomes a draft.

    python3 check_draft.py draft.txt [--workspace DIR] [--followup]

The draft file is plain text: a first line "Subject: ...", a blank line, then the body,
with edits marked [-old text-] and [+new text+]. --followup skips the edits check.
--workspace is the brand workspace (default: the nearest folder at or above the draft
that holds brand.json). Exit 0 if no FAIL (WARNs are for the writer to judge), 1 otherwise.

Rules (the spec when you can't run this):
  FAIL  subject is not brand.json outreach.subject (or "Re: " + it)
  FAIL  a link or URL in the body (add links in the mail client)
  FAIL  unbalanced [- -] / [+ +] markers
  FAIL  no [+...+] edit (except --followup)
  FAIL  a claim from brand.json never_claim, or a superlative, outside the [-removed-] text
  FAIL  no "Thanks," sign-off
  WARN  a new "Best for" line that isn't one of brand.json's best_for lines
  WARN  more than 150 words of prose outside the edits
"""
import json
import os
import re
import sys

DEFAULT_SUBJECT = "Hey I'm hoping you can clarify this"
ALWAYS_NEVER = [
    {"pattern": r"#1\b|number one|best-in-class|industry-leading", "why": "superlative claim"},
    {"pattern": r"cheaper alternative", "why": "budget framing"},
]
URL = re.compile(r"https?://|www\.|\b[a-z0-9-]+\.(com|io|ai|co|net|org|app|so)/\S*", re.I)


def find_workspace(start):
    d = os.path.abspath(start)
    while True:
        if os.path.exists(os.path.join(d, "brand.json")):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            return None
        d = parent


def check(text, brand, followup=False):
    fails, warns = [], []
    subject = (brand.get("outreach") or {}).get("subject") or DEFAULT_SUBJECT
    subjects = {subject, "Re: " + subject}
    best_for = [v for v in (brand.get("best_for") or {}).values() if v]
    never = ALWAYS_NEVER + list(brand.get("never_claim") or [])

    lines = text.split("\n")
    m = re.match(r"Subject:\s*(.*)", lines[0].strip()) if lines else None
    if not m or m.group(1).strip() not in subjects:
        fails.append(f"subject must be one of {sorted(subjects)}; got '{lines[0].strip() if lines else ''}'")
    body = "\n".join(lines[1:])
    if URL.search(body):
        fails.append(f"link in body: '{URL.search(body).group(0)}' (name the words to link instead)")
    for o, c in (("[-", "-]"), ("[+", "+]")):
        if body.count(o) != body.count(c):
            fails.append(f"unbalanced {o} {c} markers")
    added = re.findall(r"\[\+(.*?)\+\]", body, re.S)
    if not added and not followup:
        fails.append("no [+...+] edit: every email shows the exact change (use --followup for follow-ups)")
    kept = re.sub(r"\[-.*?-\]", "", body, flags=re.S)
    for rule in never:
        hit = re.search(rule["pattern"], kept, re.I)
        if hit:
            fails.append(f"'{hit.group(0)}': {rule.get('why', 'never claim this')}")
    if not re.search(r"^\s*>?\s*Thanks,\s*$", body, re.M):
        fails.append("no 'Thanks,' sign-off")
    for a in added:
        for bf in re.findall(r"Best for:?\s*(.+)", a):
            bf = bf.strip().strip("*").strip()
            if bf and best_for and not any(bf.rstrip(".").lower() == l.rstrip(".").lower() for l in best_for):
                warns.append(f"Best for line '{bf}' isn't one of brand.json's best_for lines")
    prose = re.sub(r"\[[-+].*?[-+]\]", "", body, flags=re.S)
    prose = "\n".join(l for l in prose.split("\n") if not l.strip().startswith(("**", "> **")))
    n = len(re.findall(r"\b\w[\w'’-]*\b", prose))
    if n > 150:
        warns.append(f"{n} words of prose outside the edits (aim for under 150)")
    return fails, warns


def main():
    argv = sys.argv[1:]
    ws = None
    if "--workspace" in argv:
        i = argv.index("--workspace"); ws = argv[i + 1]; del argv[i:i + 2]
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 1:
        sys.exit(__doc__)
    ws = ws or find_workspace(os.path.dirname(os.path.abspath(args[0])))
    brand = json.load(open(os.path.join(ws, "brand.json"))) if ws else {}
    if not ws:
        print("  WARN  no brand.json found: checking the generic rules only")
    fails, warns = check(open(args[0], encoding="utf-8").read(), brand, "--followup" in argv)
    for w in warns:
        print(f"  WARN  {w}")
    for f in fails:
        print(f"  FAIL  {f}")
    print(f"{len(fails)} FAIL, {len(warns)} WARN")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
