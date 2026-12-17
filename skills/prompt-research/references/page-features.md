# Page features: what the pages AI keeps choosing have in common

Use at step 4, on the pages `research.py recurring` lists in `pages_todo.txt`, each with a role: **recurring** (cited across the most prompts in the topic), **ours** (your most-cited page) and **control** (comparison pages: retrieved beside a recurring page for one prompt, then not chosen again). The idea comes from FeatGEO ("Think Before Writing", Liu and Xu, 2026, arXiv 2604.19113). Pages cited across many phrasings of a topic are the models to learn from, and what matters is **what they contain, not how they are worded**. Never copy their wording into your pages.

What the research found, so the profile is read with the right weights:
- Statistics and named sources mattered most. Taking either away cost the most citations. Headings, lists and length gave small, steady gains.
- Pushing polish (fluency) or keyword focus higher slightly lowered citations.
- Checklist edits bolted onto an already-good page lowered citations. They helped weak pages, by about 1 point on human-written pages. So fix thin pages; don't pile tactics onto pages that are already used.
- In the lab, flowing prose with quotes was cited more than a tidier page full of bullet lists. The pilot found the opposite on real engines: a top-of-page "Best for" bullet list was copied near-verbatim. Record which one the recurring pages in this topic show. Don't assume either.
- The lab tested pages already in front of the model. It says nothing about getting retrieved, FAQs, schema or llms.txt.

## How to profile one page

Read the saved page (`pages/<name>.md`). Count from the text; don't estimate. Write one JSON line per page to `features.jsonl`:

```
{"url":"...","role":"recurring|ours|control","owner":"vendor|third_party|ours","self_ranked_first":true,
 "vendors_named":["ToolA","ToolB","..."],"names_us":false,
 "words":2400,"headings":14,"lists":6,"tables":1,
 "opening_summary":"best_for_list|tldr_paragraph|none","opening_summary_text":"first 40 words of it",
 "statistics":9,"statistics_examples":["..."],
 "named_sources":4,"quotations":2,
 "dated_facts":3,"prices":7,"limits_or_specs":5,
 "unique_info":"facts this page has that the other recurring pages don't, in one line",
 "slot_lines":["ToolA: best for quick capture", "..."],
 "updated_date":"2026-12-01 or null",
 "tone":"assertive|neutral|salesy","readability":"plain|dense",
 "note":"one line: what most likely makes this page reusable across prompts"}
```

Definitions:
- **statistics**: a number with a unit or a percentage about the world or a product (not a list position). "Used by 1,200 teams", "cuts onboarding time 40%".
- **named_sources**: a named study, survey, report, company or person the page attributes a fact to, in the same sentence or the next.
- **dated_facts**: a fact tied to a month or year ("since August 2025").
- **prices / limits_or_specs**: plan prices, seat limits, file limits, integrations, setup time.
- **vendors_named**: every product the page recommends or lists, in page order. **names_us**: whether your brand is among them. Across the recurring third-party pages, these two fields are the consensus check in SKILL.md step 3.
- **slot_lines**: each "Product: best for X" style line, verbatim, 15 words max each.
- **opening_summary**: what sits above the first H2. A "Best for" list counts only if it names several products with a use each.

## Comparing

Build a table: features as rows; recurring pages, comparison pages and your page as columns. Then say:
1. What most recurring pages have that the comparison pages lack. This is the only list of lessons. A feature both groups share explains nothing, however common it is. With 8 recurring and 4 comparison pages, call these leads, not findings.
2. Of those lessons, what your page lacks (the gaps). Weight statistics, named sources, prices and slot lines above structure.
3. Consensus: how many recurring third-party pages name you, against the vendors answers name most. If few do, a rewrite of your page won't change the recommendation (findings guide, "Consensus before copy").
4. What your page has that none of them do (keep it).
5. Whether your page is thin (gaps in the high-weight features) or already strong. A strong page that is cited but not used is a slot or format problem, not a "more facts" problem.
6. Whether the recurring pages are vendor-owned listicles ranking themselves first. If so, your own listicle can compete; if they're third-party, that's outreach.

The output feeds the "facts first" step in the findings: list the facts your page should carry, each specific, sourced in the same sentence and readable on its own (answers lift single sentences), before anyone rewrites copy.
