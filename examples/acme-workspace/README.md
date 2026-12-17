# Example workspace: Acme Docs

A fictional brand ("Acme Docs") and made-up data, laid out the way the skills expect. Nothing here is real: the brands, domains, prompts and numbers are invented so the scripts can be run without an AI visibility tracker.

- `brand.json`, `FACTS.md`, `competitors.txt`: the brand workspace (see `docs/brand-workspace.md`).
- `panel.tsv`, `sample-n.json`, `sample-mentions.json`: inputs for `ai-visibility-review/scripts/score.py`.
- `branded-prompts.tsv`, `sample-grades.jsonl`: inputs for `branded-answer-grading/scripts/score_grades.py`.
- `clusters/onboarding/`: one cluster for `ai-citation-sources`, with a citations pull and one batch of fact-checker output (`checks-1.jsonl`) already filled in.

Commands are in the main README under "Try it".
