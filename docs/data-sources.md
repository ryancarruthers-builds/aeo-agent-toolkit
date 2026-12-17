# Data sources

The skills need AI answers and the pages those answers cite, for a fixed set of prompts, run on a schedule. Any AI visibility tracker that runs your prompts weekly and exports answers with their sources works. The scripts take plain JSON in the shapes below, so the tracker is swappable.

## The three shapes

**Citations** (ai-citation-sources): `cited-raw.json`
```json
{"rows": [{"normalized_url": "example.com/best-tools", "domain": "example.com", "prompt_id": "p1", "cites": 7}]}
```
`cites` = AI answers to that prompt that cited the page in the window. Optional extras: `cited-dates.json` (`normalized_url`, `date`) to count how many weekly runs cited a page, and `cited-mentions.json` (`normalized_url`) for pages whose text names your brand.

**Mentions per prompt** (ai-visibility-review): `n.json` and `mentions.json`
```json
{"rows": [{"prompt_id": "p1", "n": 24}]}
{"rows": [{"prompt_id": "p1", "entity_name": "Acme Docs", "r": 9}]}
```
`n` = answers to the prompt; `r` = answers that name the brand.

**Answers** (prompt-research, branded-answer-grading, compare-page-review): `answers.json`
```json
[{"id": "a1", "prompt_id": "p1", "base_prompt": "acme vs rival", "model": "ChatGPT", "created_at": "2026-12-07",
  "response": "full answer text", "mentioned": true,
  "sources": [{"url": "https://...", "normalized_url": "example.com/page"}]}]
```
`mentioned` = the answer names your brand (prompt-research uses it; most trackers flag it). For a topic sweep, `response` can be left out: sources and `prompt_id` are enough.

`normalized_url` = the URL without scheme, `www.` or a trailing slash.

## Athena (AthenaHQ)

The toolkit was built on Athena's MCP server. The recipes below are the exact pulls; replace `WEBSITE` with your Athena website id (`list_websites`) and `PROMPTS` with your prompt ids (`get_prompts`). Athena runs prompts weekly; use the last four weekly runs as the window. When a result is too large to show, the client saves it to a file that is already `{"rows": [...]}`: use it as is.

Citations per prompt → `cited-raw.json`
```
query_metrics  website_id: WEBSITE  from: sources
  measures: {"cites": {"fn": "count_distinct", "of": "response_id"}}
  by: ["normalized_url", "domain", "prompt_id"]
  where: {"AND": [{"prompt_id": {"in": PROMPTS}}, {"date": {"gte": FROM}}, {"date": {"lte": TO}}]}
  limit: 10000
```
Run dates per page → `cited-dates.json`: same, `by: ["normalized_url", "date"]`.
Pages that mention you → `cited-mentions.json`: same as the first, `by: ["normalized_url", "prompt_id", "date"]`, plus `{"source_mentions_entity": {"hasSome": [WEBSITE]}}` in `where`. Athena's stored page text can be older than the live page; the fact-checker reads the live page and has the final word.

Answers per prompt → `n.json`
```
query_metrics  website_id: WEBSITE  from: responses
  measures: {"n": {"fn": "count_distinct", "of": "response_id"}}  by: ["prompt_id"]  where: as above
```
Answers naming each brand → `mentions.json`
```
query_metrics  website_id: WEBSITE  from: response_mentions
  measures: {"r": {"fn": "count_distinct", "of": "response_id"}}
  by: ["prompt_id", "entity_id"]  alsoSelect: ["entity_name"]  where: as above  limit: 10000
```
Answer text → `query_rows` from `responses` (fields `response_id, date, model_category, content`), or `get_responses` for text plus sources. Answers are long: page through with a small limit.

Competitors → `get_competitors`, saved whole as `competitors.json`.

## Other trackers or none

- **Another tracker** (Ahrefs Brand Radar, Profound, Peec and similar): export answers with cited URLs and reshape them into the JSON above with a few lines of Python. Check the export keeps one row per answer: the method counts answers, not citations.
- **No tracker:** run each prompt by hand in each engine, logged out, three to five times, and save the answers and their sources. Slower, and fine for a first pass on one cluster.

## Measurement rules that apply whatever the source

- Lock the window (four weekly runs) and the prompt set before you compare anything. A change in either looks like a result.
- Count answers, not citations or mentions inside an answer.
- A brand your tracker starts tracking mid-quarter can change who "leads" without any answer changing. Say so when it happens.
