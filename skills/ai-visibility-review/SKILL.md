---
name: ai-visibility-review
description: Run a quarterly AI search (AEO) review for your brand, measured identically every quarter. Scores demand-weighted mention rate per topic cluster against your baseline and the leading competitor, checks whether each page or third-party correction you shipped is now cited and names you, reruns the source picture, reviews the prompt set, and writes a decision-first report. Use when someone says "run the AEO quarterly review", "how did our AI search work do this quarter", "did the pages we shipped get cited", "check our AI visibility against the baseline", or "what's our gap to <competitor> now". Also sets the first baseline. Not for one-off strategy questions or for picking plays for a cluster (use ai-citation-sources).
---

# AI visibility review

Once a quarter, check everything shipped for AI search, see what AI now cites and says, and pick next quarter's work.

The one thing that must not drift is the measurement. Use `references/method.md` and `scripts/score.py` as they are. A different formula, window or prompt set makes every change look real. If you think the method is wrong, say so in the report and measure both ways for one quarter.

Needs: a brand workspace with `panel.tsv` (`docs/brand-workspace.md`), mention data from an AI visibility tracker (`docs/data-sources.md`), and wherever the team tracks shipped work. Search Console helps (crawl dates). A missing tool is a note in the report, not a stop.

## First run: set the baseline

1. Build `panel.tsv` (method.md › The panel): 40–60 prompts in four or five clusters, each weighted by the search demand behind it.
2. Pull and score as in Step 2. Save each prompt's rate and answer count to `baseline.tsv`; mark prompts with fewer than four weekly runs `provisional`.
3. Write the baseline report: per cluster, your rate, the leader and the gap. Set one goal per cluster with the owner (method.md › Setting goals).

## Step 1: Set the window and the list

- Window: the four most recent weekly runs before today.
- List everything shipped this quarter: pages created or refreshed, third-party corrections and listings, videos. For each: what it was, the cluster and topic, the play, the date it went live, the target page and the prompts it was meant to move.
- Items without a ship date or a target page go under "Couldn't check".
- If `score.py` reports provisional baselines, re-baseline those prompts first.

## Step 2: Score the clusters

- Pull `n.json` and `mentions.json` for the panel's prompts over the window, then run `python3 <skill>/scripts/score.py n.json mentions.json --per-prompt`. Without code execution, compute by hand as method.md describes.
- Report your rate against your baseline first (measured identically), then the gap to the leader. Per prompt, direction only.
- Name any leader change that comes from your tracker adding brands rather than from answers changing.

## Step 3: Check each shipped item

Run the page check in method.md for the four weeks before the ship date and the latest four weeks, then apply the decision rules.
- Your pages: cited on their prompts? Named when cited? Zero citations: check the crawl date in Search Console before judging.
- Third-party changes: is the change live (fetch the page)? Do answers citing it now use the corrected facts or your "Best for" line?
- Videos: cited in Google AI Overviews and AI Mode? ChatGPT rarely cites video.

With subagents, check clusters in parallel.

## Step 4: Rerun the source picture

For each cluster, see which pages AI cites now: new citing domains, competitor pages that gained, wrong facts still repeated. Use the `ai-citation-sources` skill, or compare the top 20 cited pages with last quarter's.

## Step 5: Review the prompt set

- Pause prompts that never produce a usable answer. Reword prompts where another brand's name collides with a competitor's.
- Any change goes into `panel.tsv`, with the reason in the report. New prompts have no baseline: say so, don't backfill one.

## Step 6: Write it up

Use `references/report-template.md`. Lead with the answer. Readers are leadership and plan owners: few percentages, each tied to a decision. Ask before changing goals or anyone's plan.
