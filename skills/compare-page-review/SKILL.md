---
name: compare-page-review
description: Rework one "<brand> vs <competitor>" or "<competitor> alternative" comparison page so AI answers repeat its facts. Pulls five weeks of AI answers for "<brand> vs X" and "X alternatives", reads and codes every answer with parallel agents, works out which sections of the page AI copies into answers (a heat map), uses a ChatGPT query fan-out capture to see what the model searches for, then drafts the copy changes in suggestion mode with one measurable goal at the top. Also re-measures the page five weeks after launch. Use when someone says "run the compare page review on <link>", "which parts of our compare page does AI lift", "heat map of the compare page", "rework the X comparison page for AI search", or "re-measure the X compare page". Not for blog posts, the homepage, or branded grading across prompts (use branded-answer-grading).
---

# Compare page review

Before changing a word on a comparison page, read what AI answers say about you and the competitor, find which sections of your page get copied into those answers, then put the new facts where AI copies from. Shipping the copy is the test; five weeks later, measure it.

Two findings from the first reviews shape the method:
- **The copied sections differ page by page.** On one page the FAQs held most of the lifted passages; on the next, the comparison table and hero card did and the FAQs barely registered. Follow each page's heat map, not the last one.
- **Your own page can be the main source of wrong facts about the competitor.** On one page, answers that cited it repeated a stale competitor fact 79% of the time, against 38% for answers that didn't. The page was copied as faithfully when it was wrong as when it was right. Fix those first.

**Input:** the page URL. The user also supplies a fan-out capture at Step 3.

**Needs:**
- A brand workspace (`docs/brand-workspace.md`) and answer text from an AI visibility tracker (`docs/data-sources.md`).
- The page's source (CMS export or site repo) and its history. Without it, ask for the page text.
- An artifacts or HTML output, for the heat map and the review page.
- Subagents for Step 4. Without them, code the batches one after another.
- Code execution for `scripts/analyze.py`. Without it, count by hand using the rules in its header.

Work in `<workspace>/compare-reviews/<slug>/` and save every output there. Tell the user what each step found in two or three lines before moving on. Make small judgement calls yourself; ask only about things that change the result.

## Step 1: Page, prompts, window

- The window is the last five weeks. From the page's history, save the copy that was live for most of the window (`page-live-window`) and today's (`page-current`). The heat map uses the live-window copy, because that's what the answers saw. Date each version by when it went live, not when it was written. Note any change inside the window: Step 5 splits answers on its date.
- **Re-check the competitor today.** Read its pricing page, changelog and docs, and list what changed since your page was written. Pricing tables often show features as icons (check, dash, "add-on" badge), so read the icons or the HTML, not only the text. Then list every claim your page makes about the competitor and mark each still true, stale or wrong.
- In your tracker, find the two prompts: "<brand> vs <X>" and "<X> alternatives". If one is missing, say so and continue with the other.

## Step 2: Pull the answers

- Pull every answer for both prompts over the window, with full text and sources, into `answers.json` (shape in `docs/data-sources.md`).
- Run `python3 <skill>/scripts/analyze.py sources answers.json --page yourbrand.com/compare/<slug>`. Pass the full domain and path: a bare `compare/<slug>` also matches other sites' pages. It gives citations of your page per prompt and engine, the most-cited pages, the exact-passage fragments on your page (`fragments.json`, with site nav and template copy flagged), and the reading batches (`batches/`).
- Expect the "alternatives" prompt to cite your comparison page rarely. That prompt is won on other pages; keep the copy work on the "vs" answers.

## Step 3: What ChatGPT searches for

Ask the user for a fan-out capture: three runs of the "vs" prompt in logged-out ChatGPT with a query fan-out extension recording, method in `references/chatgpt-query-fanout-workflow.md`.
- Pick out the searches that recur across runs, and the pages they lead to.
- Note any topic you want AI to repeat that no run searched for. It feeds placement rule 5.
- No capture yet: carry on and mark the step pending. Don't block on it.

## Step 4: Read and code every answer

- Fill in `references/coding-brief.md` for each batch: paths, page, positioning lines, correct facts for both brands, and the path to the live-window page. Without the page text, agents only catch lifts they can spot unaided and the heat map comes out thin. Confirm no `<...>` is left before launching.
- One agent per batch, in parallel, each with its own scratch folder, each writing `coded_<batch>.jsonl`.
- Spot-check five coded rows against the answers. Check the verdict tie-break too: `analyze.py coded` prints verdict by batch, and one agent calling everything "split" while another picks winners makes verdicts incomparable.

## Step 5: What AI copies, and the heat map

- Run `python3 <skill>/scripts/analyze.py coded coded_*.jsonl --split-date <change date>` (omit `--split-date` if nothing changed in the window). Take every number from it, not from agent summaries. It compares "vs" answers that cite your page with those that don't: verdict, wrong facts about you, wrong competitor facts, framing, and the target facts.
- Group the wrong facts by theme and trace each to the page it came from.
- List the positioning facts that appear in no answer.
- **Heat map:**
  1. Take every lift that traces to your page: the exact fragments plus the agents' lifted-passage hints. Tag each **Exact** (a fragment) or **Matched** (an agent's match).
  2. Map each lift to a section of the live-window page. Leave out flagged nav and template fragments.
  3. **Count each fact once.** When the same claim sits in two sections, it is one lift shown under both. `python3 <skill>/scripts/analyze.py heat coded_*.jsonl --page <page>` ranks sections by answers, not lifts: one answer quoting a table five times is one answer.
  4. Build a copy of the page with each section shaded by count and the lifted wording under it.
  5. Say how many citing answers had no traceable lift.
- Publish the findings and the heat map. Lead with what to do. Name small samples: these show patterns, not measurements.

## Step 6: Draft the changes and the goal

- Follow `references/page-rules.md`, plus any page-format rules your site has.
- **Start with the wrong competitor facts traced to your page.** Correct each one in every section that says it, before writing new copy.
- Check every price and plan against both pricing pages on the day.
- Use the positioning lines in `brand.json` word for word.
- Publish the review page in the format in `references/page-rules.md`, with the goal at the top. Then stop and hand it to the user.

## Step 7: Ship and re-measure

Only when the user says to: ship the copy through the site's normal review. After it's live, request indexing in Google Search Console and Bing, and leave the page unchanged for five weeks. Record the launch date on the review page.

**Re-measure** ("re-measure the X compare page"): run Steps 2, 4 and 5 for the five weeks after launch on the same prompts. Compare with the baseline and the goal (citations, the target facts' share of citing answers, framing, wrong facts, heat map) and report met or not met, then what to change on the next page.
