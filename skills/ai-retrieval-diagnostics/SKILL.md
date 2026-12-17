---
name: ai-retrieval-diagnostics
description: Diagnoses WHY your brand is or isn't cited for an AI-search term, by separating the two distinct games — being in the model's category vocabulary vs winning the citation once retrieved — and routing to the work that actually moves each. Use when someone asks "why aren't we showing up in ChatGPT/Perplexity for X", when planning AEO/GEO work for a term or cluster, when interpreting a share-of-voice number from an AI visibility tracker, or before anyone proposes schema/llms.txt/technical work as an AI-visibility fix. Distilled from Suganthan Mohanadasan's network-traffic teardowns of ChatGPT and Perplexity; every finding is attributed and links back to source. Also indexes his full 46-post catalogue with fetch-on-demand routing, so it can pull his posts on measuring AI traffic in GSC, Common Crawl standing, schema, agent-readiness, or keyword valuation when a question calls for one. Works in Claude Code and Claude Desktop — needs only public HTTPS, no MCP or token.
---

# AEO Retrieval Diagnostics

Most AEO work fails because it treats one problem as two, or two problems as one. This skill makes you diagnose
**which game a term is in** before recommending any work, so we stop spending retrieval budget on vocabulary problems.
The evidence base is Suganthan Mohanadasan's teardowns, where he read the raw network traffic of ChatGPT and
Perplexity rather than inferring mechanics from their outputs.

## Running environment

Needs no MCP, browser tab or token for the source material — just public HTTPS. A missing capability is a note, never
a stop.

- **Shell** → `curl` the sources; **absent** → `WebFetch` the same URL, his site negotiates markdown either way.
- **AI visibility tracker / Ahrefs / GSC connectors** → pull the cross-check numbers; **absent** → ask for SOV, citation rate and the
  AI-Mode query sample. No DevTools → ask for a [FanoutFox](https://fanoutfox.com/) capture, but see the 21 Aug
  caveat in `chatgpt-mechanics.md`: the field it parses is gone.

## Using the source material

- **Pre-distilled.** The core retrieval-mechanics posts are boiled down into `references/chatgpt-mechanics.md` and
  `references/perplexity-mechanics.md` — the detail behind this procedure.
- **Fetch on demand.** The rest are catalogued in `references/sources.md` with a "fetch this when the question is…"
  column. When a question touches one — measuring AI traffic, whether schema helps, Common Crawl standing,
  agent-readiness — **fetch the post and read it.** Never answer from the one-line description in the table.

> **Provenance.** One practitioner, mostly one account (ChatGPT Plus, Perplexity Pro, UAE/Dubai geo), which his own
> three-account comparison shows is a *cohort*, not the product. **Structural** findings (a field exists, a threshold
> is 0.85) are firm; every **percentage** is directional. Re-verify anything load-bearing against our own data, and
> never present his percentages as your own measurements.

## The core distinction

ChatGPT writes its own search queries before it fetches anything, and those queries already contain brand names the
user never typed — in **21 of 27 conversations**, reproduced across 11 of 13 unrelated categories. That splits AI
visibility into two games with **completely different remedies**:

| | **Game one — category vocabulary** | **Game two — citation conversion** |
|---|---|---|
| The question | Does the model name us unprompted in its own query? | Once retrieved, do we get cited? |
| What moves it | Being written about, reviewed, compared, listed across the open web. Digital PR, category content, review-site placement, roundups, analyst coverage. | One tight page per intent, answer sentence near the top, real numbers in plain HTML, no self-competing near-duplicates. |
| What does **not** move it | Schema, `llms.txt`, page speed, site structure. Our server is never contacted before the decision is made. | Brand size. More pages. |

Source: [Part 3 — ChatGPT Already Knows Who's In The Running](https://suganthan.com/blog/chatgpt-decides-before-it-searches/)

**And there are three outcomes, not two:** *fetched* (pulled into context, never seen), *cited* (the footnote behind
a sentence), *mentioned* (named without being the source). You win or lose each independently, and a mention needs no
crawl at all — so say which one a request means. Most AEO conversations conflate them and measure the wrong thing.

Being named in the model's own query is worth far more than being retrieved by it, by a margin too large to be an
artifact. **Most of what's sold as GEO works on the losing side of that gap** — figures in
`references/chatgpt-mechanics.md`.

## Procedure

### Step 0 — Start from the live trackers

**Do this first, every run. Not optional.** He keeps two trackers that each open with a `cat state # what is true now`
block plus a dated changelog: [ChatGPT](https://suganthan.com/ai-seo-research/chatgpt/) ·
[Perplexity](https://suganthan.com/ai-seo-research/perplexity/)

They **outrank both his articles and this skill**, and have already invalidated specifics in his own posts — including
a figure that survived only 10 days. Read the state block, note the tracker's `updated` date, and if anything there
contradicts a reference file in this skill, **the tracker wins and you say so in the output.** This is how the skill
stays current without us maintaining a mirror. **If you can't reach them** (no network, fetch denied), don't stop —
proceed on the distilled files and label the verdict `TRACKER STATE: unread`, so nobody mistakes it for current.

**Then check the catalogue**, because `references/sources.md` is static and his posting outruns it. Run
`python3 <skill>/scripts/check_catalogue.py` — it diffs `rss.xml` (not `llms.txt`, which
was 11 posts behind) and lists anything uncatalogued. **Fetch any that bear on the question before answering** and
report the count on the `CATALOGUE` line. In Aug 2026 two posts sat uncatalogued for eight days and one reversed a
claim in Step 5 below.

### Step 1 — Check the query even searches

ChatGPT files each query into a `turn_use_case` bucket, and when it lands in `text` it **does not search at all** — it
answers from training with an empty network tab. No page can get in at any price. Wording decides the bucket, not the
topic, and it catches queries you'd assume are researched — 3 of 10 deliberately current questions got no search.
Examples in `references/chatgpt-mechanics.md`.

If our target query is definitional or how-to shaped, check this first. If it doesn't search, the only route in is
training data: long-run authority and making sure Common Crawl can see us — **not** page work. This is
ChatGPT-specific; Perplexity always searches, so the same query may be winnable there.

### Step 2 — Establish which game the term is in

Run the buyer's actual question **five times**, not once — shortlists move between runs. Five runs on one account is
still a *cohort*, not the product: three accounts saw three different ChatGPTs for the same field. **Vary tier and geo
before declaring a win or a crisis.** This is the caveat that most invalidates confident AEO claims, his included.

Read the queries the model writes itself, either by hand in Chrome DevTools or with
[FanoutFox](https://fanoutfox.com/), his free extension, which also gives a retrieved-vs-cited column per domain.
**Prefer FanoutFox** — the DevTools recipe is degrading; full recipe and caveats in `references/chatgpt-mechanics.md`.

Record, for each of the five runs, which brand names appear. Then:

- **You're named every run** → game two. Proceed to Step 4.
- **Named inconsistently** → contested ground. This is where a push can actually move something. Both apply.
- **Never named in five runs** → game one. **Stop.** No amount of page or technical work will move this term. Say so
  plainly, and route the recommendation to earned coverage.

Can't get five runs, or only one tier/geo is available? Proceed on what there is and label the verdict
**cohort-limited** — a thin read stated as thin beats no read, and beats a confident one.

Cross-check rather than treating this as the only lens — your AI visibility tracker, Ahrefs Brand Radar and GSC, per
`references/applying-it.md`.

### Step 3 — If game one, name the honest remedy

The remedy is slow: being written about, reviewed and compared across the open web until the association exists in
the model's weights. Roundups, review sites, the publications the category reads.

Do not let a technical audit be sold as the fix here. Schema won't move it and `llms.txt` has even less chance,
because our server is never contacted before the naming decision happens. Same for agent-readiness work and putting an
MCP on our site — read his posts on those (Tier 3 in `references/sources.md`) before anyone proposes one, because none
of it touches a category-vocabulary problem.

Note the displacement angle: "alternatives to X" queries pull in new names the model already knows, so when a
competitor's customer goes looking for an exit the model nominates from its existing vocabulary. That can be us, and
**we get no say on the day** — only in advance.

### Step 4 — If game two, fix conversion not retrieval

Only **3.1%** of retrieved pages get cited. What separates cited from ignored: **position in the domain group**
(below the top two is a rounding error), **self-competition** (two matched pages is the sweet spot, past six we
compete with ourselves), and relevance, which qualifies without selecting. Rates in `chatgpt-mechanics.md`.

The work, in order:
1. Find every page of ours answering the same buyer question. Group by **claim/intent, not keyword overlap** — the
   models group by claim, so keyword-based cannibalisation analysis is the wrong unit.
2. Pick the page matching intent most tightly. Make it the answer. Fold or redirect the rest into it.
3. Put the answering sentence near the top, in plain HTML text, numbers included — not an image, not JavaScript.

**The diagnostic that catches the worst case:** track *retrieved vs cited*, never retrieval counts. One brand was
fetched 66 times and cited zero — an engine that kept coming back and kept finding nothing worth quoting.

### Step 4b — Read the runner-up data

Citations carry a `supporting_websites` array — the pages that supported the same claim and lost the visible slot.
Per claim you see who beat us, in what words, and which of our own pages lose to each other. Highest-leverage
instrument in the series, surfaced by no paid product, and the strongest evidence for Step 4's consolidation.
**How to read it: `references/chatgpt-mechanics.md`.**

### Step 4c — Own the facts, outsource the verdict

**We get cited for our own facts and never for the verdict on ourselves.** Vendor pages *do* get cited, for pricing,
specs and docs. The verdict on which product is best goes to a third party. (He phrases this "you can't cite
yourself", which contradicts the sentence after it — state the mechanism.) So earn
third-party coverage for the verdict and keep our facts in plain HTML on pages unmistakably ours. Mechanism in
`references/chatgpt-mechanics.md`; what it means for our pricing page in `references/applying-it.md`.

### Step 5 — Adjust for the engine

A single playbook is wrong. Detail in `references/chatgpt-mechanics.md` and `references/perplexity-mechanics.md`; the
headline splits:

| | ChatGPT | Perplexity |
|---|---|---|
| Fan-out | Rewrites heavily, injects brands it already knows | Leads with the **literal** phrasing, expands conservatively |
| Does it always search? | **No** — how-to/definitional queries can be answered from training with an empty network tab, so no page can get in at any price | **Yes** — `skip_search` was false on every query, so every query is contestable |
| Reddit | **Query-dependent** — see below | Retrieved and ignored |
| YouTube | Rarely cited (gets metadata, not transcript) | **Heavily cited** — it quotes the video |

**The Reddit playbook does not transfer to Perplexity, where video is first-class real estate** — on an instructional
query there, a video may beat any page.

**On ChatGPT the Reddit row is query-dependent**, and it moved twice in Aug 2026: one commercial query gave Reddit
6 of 8 citations, another fetched 84 threads and cited none. The forum wins where the honest best source *is* a forum
and loses in vendor categories with pricing pages and comparison sites. **Ours is the second kind.** Captures and the
author's own withdrawal in `chatgpt-mechanics.md`.

## Output shape

Give a verdict, not a survey:

```
TERM: "<the buyer question, as typed>"
TRACKER STATE: date of each tracker read + anything that contradicts this skill
CATALOGUE: current, or N posts uncatalogued (which ones, and whether you fetched them)
GAME: one | two | contested   (from 5 runs — list which runs named us)
EVIDENCE: the actual query strings the model wrote
CROSS-CHECK: tracker SOV / Brand Radar / GSC where relevant
RECOMMENDATION: the single highest-leverage action
NOT WORTH DOING: what someone will suggest that won't move this term, and why
```

That last line is the point of the skill. Say plainly when proposed work cannot move a term.

## Guardrails

- Never present his percentages as our measurements or in customer-facing material.
- **There is no ranking score to reverse-engineer** in either engine's traffic, so anyone pitching us "ChatGPT
  ranking factors" is guessing. Use this to end that conversation; evidence in `references/chatgpt-mechanics.md`.
- He sells [Keyword Insights](https://keywordinsights.ai/) and builds FanoutFox, disclosing both; the
  intent-clustering advice is useful and also his product.
- If a term is game one, the honest answer is "this will take quarters, not sprints." Give that answer.
