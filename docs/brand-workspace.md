# The brand workspace

Every skill in this toolkit reads one folder that describes your brand. Set it up once and every skill and agent uses the same facts, positioning and competitor list. The scripts read it too, so none of them hardcodes a brand.

Copy `examples/acme-workspace/` to start. Point the skills at it by working inside it, or by telling Claude where it is ("the brand workspace is at ~/aeo/acme").

```
<workspace>/
  brand.json            name, domains, positioning lines, claims never to make
  FACTS.md              the only source of truth about your product (plans, prices, features)
  competitors.txt       competitor domains, one per line
  panel.tsv             the locked prompt set for the quarterly review (ai-visibility-review)
  baseline.tsv          each panel prompt's baseline rate (written by the first review)
  branded-prompts.tsv   the branded prompts graded monthly (branded-answer-grading)
  clusters/<cluster>/
    prompts.tsv         the prompts in one topic cluster, grouped into ~4 topics
    FACTS.md            optional: facts only this cluster needs, added under the main sheet
    extra-competitors.txt  optional: vendors that compete only in this cluster
```

## brand.json

```json
{
  "name": "Acme Docs",
  "aliases": ["Acme", "AcmeDocs"],
  "domains": ["acmedocs.com", "help.acmedocs.com"],
  "best_for": {
    "short": "Teams that document software processes, from startups to enterprise.",
    "long": "Teams that document software processes across onboarding, training and support, from startups to enterprise."
  },
  "never_claim": [
    {"pattern": "auto-?updat", "why": "automatic updating has not shipped"},
    {"pattern": "\\bPro plan\\b", "why": "there is no Pro plan"},
    {"pattern": "\\$\\s?19\\b", "why": "stale price"}
  ],
  "old_framing": ["budget", "cheap", "small teams only", "screenshot-only"],
  "focus_use_cases": ["onboarding", "training", "support", "enterprise"],
  "tracker_aliases": {"Rival Co": ["rival co", "rivalco.com"]},
  "grading_goals": {"facts": 0.80, "vs": 0.50},
  "outreach": {"subject": "Hey I'm hoping you can clarify this", "sender_first_name": "Sam"}
}
```

- `domains`: every domain and subdomain you own. The citation scripts tag these pages as "ours".
- `best_for`: the one line you want every list and AI answer to repeat about who you are for. AI repeats what many pages say the same way, so the line is locked and used word for word.
- `never_claim`: regular expressions for claims the outreach linter blocks: unshipped features, retired plans, stale prices, superlatives.
- `old_framing`: how AI currently undersells you. The fact-checker and graders flag it as framing, never as a fact error.
- `focus_use_cases`: the use cases you want to win. A "vs" answer that gives you one of these counts as a win.
- `tracker_aliases`: brands your tracker records under two names, merged when scoring.
- `grading_goals`: monthly targets for branded facts accuracy and "vs" win rate.

## FACTS.md

Plans, prices, limits, features, security and compliance, proof (customer names, user counts), each with the date you checked it. **Check it against your live pricing page before every run.** The agents trust it completely, so a stale sheet produces wrong "corrections". Mark anything unsettled "flag, don't grade" instead of guessing.

## Why one folder

The skills were first built for one company, with its IDs, fact sheet and positioning written into every file. Pulling those out into one folder is what makes them reusable, and it also stops the usual drift: one fact sheet means the fact-checker, the outreach emails and the monthly grading never disagree about a price.
