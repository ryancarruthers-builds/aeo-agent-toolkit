---
name: prompt-research
description: Work out why AI answers do or don't name your brand for a topic, and what kind of work would change it. Sweeps 10–20 prompts in a topic (sources only, cheap), finds the pages the engines cite across the most prompts, and sorts each prompt into one of three problems, retrieval (engines don't find your pages), consensus (they find you but third parties don't recommend you) or framing (you're named, but in the wrong slot or with wrong facts). Then checks the diagnosis, reads a handful of answers, and profiles the pages AI keeps choosing against pages it retrieved once and dropped. An optional deep trace codes a sample of answers claim by claim to prove which passage gets lifted before a big page rewrite. Ends with a findings page whose actions go to page rewrites, outreach, video or positioning. Use when someone says "do prompt research on <topic>", "why doesn't AI mention us for X", "where is AI getting its answer for X", "which pages does AI keep citing for <topic>", "we're cited but not mentioned for X", "reverse engineer the answer to X", or "re-measure <topic>". Not for comparison pages (use compare-page-review) or checking what cited pages say about you (use ai-citation-sources).
---

# Prompt research

Find out, for one topic, why answers do or don't name you, and send the fix to the right kind of work. Most topics are done after step 4, in about an hour, with no coding agents.

Three things this method is built around:
- **Cited is not used, and used is not named.** In the pilot (a "best SOP software" prompt, December 2026), the brand's own listicle was cited in 8 answers and supplied text to 2, and both of those took its lines about *competitors*. In Ahrefs' self-promotion experiment, 43% of answers that cited a brand's own list recommended someone else from it.
- **Answers are noisy.** Ahrefs (Oct 2026): half or more of citations are gone the next day, and about 75% of those come back within 20 days. So work at topic level, show every sample size, and report each engine separately.
- **Much of the lever is off the page.** Ahrefs (Nov 2026, 260M prompts): Reddit and web mentions track AI mentions closely (correlations of about 0.75 and 0.70). A page rewrite can't make an engine recommend a brand nobody else recommends.

**Input:** a topic, or one prompt. For a single prompt, still sweep 10 or more prompts around it.

**Needs:** a brand workspace (`docs/brand-workspace.md`); answers with sources from an AI visibility tracker (`docs/data-sources.md`); a page scraper; Ahrefs (Brand Radar, rankings) or Search Console; code execution for `scripts/research.py` (without it, follow the counting rules in its header by hand); an artifacts tool or HTML for the findings page. Subagents only for the optional step 5.

Work in `<workspace>/prompt-research/<topic-slug>/`. Tell the user what each step found in two or three lines before moving on. Make small judgement calls yourself; ask only about things that change the result.

## Step 1: Pick the topic (5 min)

Take the topic the user named. Otherwise take the weakest cluster on the latest `ai-visibility-review`, or the one closest to buying intent.

## Step 2: Sweep the topic (15 min, no agents)

1. Take 10–20 non-branded prompts in the topic and pull every answer from the last five weeks, **sources only, no answer text**. That is about a tenth of the size and enough for this step. Save them merged as `answers.json`.
2. Run `python3 -I <skill>/scripts/research.py recurring <folder>`. It prints:
   - runs that name and cite you, per engine;
   - each prompt's group, with a *likely problem* label;
   - the pages cited across the most prompts, and your own pages;
   - comparison pages: pages retrieved beside a recurring page for one prompt but not chosen again.

   It writes them to `pages_todo.txt` with their role.

Tell the user how many prompts fall under each likely problem and which pages recur.

## Step 3: Diagnose (15–30 min)

The label from step 2 is a guess from two numbers. Check it before naming any work. Each problem has a different fix, and only one of them is copy.

| Likely problem | What the sweep shows | Check | If confirmed, the work is |
|---|---|---|---|
| **Retrieval** | Your pages almost never cited | Which searches the engine runs behind the prompt (a ChatGPT fan-out capture, see `compare-page-review`; else the prompt's head terms). Does a page of yours exist and rank for them (Search Console or Ahrefs)? | A new or retargeted page; indexing. See `ai-retrieval-diagnostics`. |
| **Consensus** | You're cited but rarely named | How many recurring third-party pages name you, against the vendors answers do name (the profile in step 4). Your Reddit and web mentions against theirs in Ahrefs Brand Radar. | Placements on the recurring pages, outreach, video roundups. See `publisher-outreach`. |
| **Framing** | You're named | Which slot answers put you in, and which facts they repeat (step 4). Are any wrong? | A page rewrite, facts first. For comparison pages use `compare-page-review`. |

- **Rule out the "cheapest fix" on your own page.** When you're cited but not named, a rewrite of your page helps only when all three of Ahrefs' conditions hold: there's an awareness gap, the page fits the query, and third parties already back the claim. Otherwise the page just repeats the consensus.
- If several problems show up, the first in the order retrieval → consensus → framing blocks the others.

## Step 4: Read, don't code (20–40 min)

- **Answers:** pull the full text of about 10 answers across engines and weeks for the 2–3 prompts that matter most. Write down the job slots in the answers' own words ("best for quick capture"), who holds each, and whether any slot fits you as you describe yourself today.
- **Pages:** save every page in `pages_todo.txt` as markdown (main content only) under its listed name in `pages/`. Profile each into `features.jsonl` with `references/page-features.md`; one agent can do 10–12 pages.
  - Compare the recurring pages with the comparison pages. Only a feature the recurring pages have *and* the comparison pages lack counts as a lesson.
  - Then compare the recurring pages with yours.
  - The profile also records which vendors each page names. That count is the consensus check in step 3.

Then read `references/findings-guide.md` and write the findings (step 6). Skip step 5 unless its trigger applies.

## Step 5: Deep trace (optional)

Run it only when a page rewrite is about to be scoped for a page that matters, and you need proof of which passage answers lift and whether that passage is yours. It costs about 4 agents, roughly 350k tokens and 5 minutes for 12 answers, against about 1.1M tokens for 36. Say so before starting.

1. Pull the answers for the one prompt, with text and sources, into a prompt subfolder's `answers.json`. Run `python3 -I <skill>/scripts/research.py prep <folder> --sample 12`. It picks 12 answers spread across engines and dates and lists only their cited pages.
2. Save those pages now, before coding: pages change under the answers. Note the last change date of your page; an edit inside the window becomes `--split-date`.
3. Fill in `references/coding-brief.md` and launch one agent per batch, in parallel. Each claim records its source page, a match grade, a copied quote, and `also_on`: the other cited pages that state the same thing.
4. Run `python3 -I <skill>/scripts/research.py check <folder>`. It looks for every exact quote in the saved page text; expect about 90%, and re-run a batch under 80%. Read five coded rows yourself.
5. Run `python3 -I <skill>/scripts/research.py count <folder> [--split-date <date>]` and take every number from it.
   - A claim on 3 or more pages counts as consensus and credits no one.
   - "No displayed source" isn't proof the model knew it already: engines also use pages they read but don't show.

## Step 6: Findings and handoff

- Write `findings.md` in the shape the findings guide gives, and publish it. Lead with two sentences: the problem this topic has, and the one piece of evidence that shows it. Put each number next to its sample size.
- Tag each action with its kind of work (page rewrite, outreach, video, positioning), at activity level only.
- Stop and hand the findings over. Don't edit pages or contact publishers from this skill.

## Re-measure

When asked to "re-measure <topic>" after a fix ships, wait at least four weekly runs, then repeat step 2 for the weeks since the change.
- Compare runs that name you, per engine, on the prompts the fix targeted against prompts in the same topic it didn't touch. If both moved the same way, the change didn't cause it.
- At these sample sizes only a large change will show. Say so up front rather than reporting a 2-point move.

## Worked example

"What's the best SOP software?", December 2026, a full trace of 36 answers before the sweep existed:
- The brand was named in 1 of 35 answers. Its own "best SOP software" listicle was cited in 8 and used in 2, and both of those took its lines about competitors.
- Read with this method, that is **consensus**: four competitors held the capture, execution, training and library slots in 30+ answers, and the brand's own FAQ recommended the same four.
- One page lesson held: a competitor's top-of-page "Best for" list was copied almost word for word. But the first move was getting third-party pages and videos to name the brand for one slot.
