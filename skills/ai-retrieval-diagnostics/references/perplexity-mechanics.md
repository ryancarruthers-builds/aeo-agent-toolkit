# Perplexity — how it picks sources

From [How Perplexity Actually Picks Sources](https://suganthan.com/blog/how-perplexity-picks-sources/)
(captured Jun 2026 build `7fe6ad4`, re-verified Jul 2026 build `df49f17`). Single Pro account, Dubai geo,
8 captures across 7 query types. Structure firm, counts directional.

Perplexity behaves more like a search engine than ChatGPT does. That is good news: **every query is winnable.**

## It hands you its router

Before searching, Perplexity runs the query through a 16-head classifier and ships the **entire scorecard** to
the browser in `classifier_results.mhe_predictions_full` — not the decision, the working-out. Each head carries
a probability, a fixed threshold, and a boolean. Plus a `domain_subdomain` topic label.

Thresholds did not move a digit across 26 days and two builds — this is the real decision boundary. The 11 rows
below are the widget/intent heads he tabulated, not all 16; the rest ship in the payload without a published
threshold, so a head missing here is not a head missing from the scorecard.

| Head | Threshold |
|---|---|
| image_generation | 0.98 |
| skip_personal_search | 0.95 |
| places_search_intent | 0.85 |
| shopping_intent | 0.80 |
| time_widget | 0.80 |
| finance_agent | 0.70 |
| finance_widget | 0.53 |
| video_preview | 0.50 |
| image_preview | 0.42 |
| weather_widget | 0.40 |
| calculator_widget | 0.30 |

**Why we care:** you can read off which *surface* a term competes on instead of guessing. A how-to pulls a
video tab. A "near me" clears the places threshold and becomes a maps fight, not a blue-links fight.

## It always searches

`skip_search` was false on all 7 queries — including the exact how-to that ChatGPT answered from memory with an
empty network tab. Instead of skipping, it changes mode: the how-to escalated to Study mode (`pplx_study`) and
fired a video tab.

Two clarifications he pins down: answers are **not cached** (same query twice produced rewritten answers of
2,132 and 2,126 chars), and "searches" means it queries a **pre-crawled index** — it does not fetch your page at
query time except in Deep Research. So being in the index is the prerequisite, and index freshness is a
separate problem.

## Retrieval is not deterministic

Promoted from a footnote because it constrains every measurement you take here. Two runs of a head term
returned the same 10 sources **in a different order**. Two runs of a long-tail query returned 30 sources then
15, **with only 14 in common**.

**One run is not a measurement** — the five-run rule from the ChatGPT side applies to Perplexity too, for a
different underlying reason (non-deterministic retrieval rather than a shifting shortlist).

## Shallow fan-out, literal phrasing

6 of 7 queries ran a single `SEARCH_WEB` step with the query near-verbatim. "Ahrefs vs Semrush" went out
untouched. By July the step carried 3 queries instead of 1 — the literal string plus close variants, one
personalised to his city — so it is drifting from "barely rewrites" toward "rewrites conservatively."

**Consequence:** optimise for the exact words buyers type. ChatGPT's aggressive expansion gives a tangential
page a chance to be pulled in; Perplexity does not hand you that.

## Retrieved ≠ cited, and winners flip by intent

- **Commercial ("best X 2026")** → fresh current-year listicles and mid-tier blogs won. `semrush.com` and
  `designrush.com` were retrieved and never cited. **Brand size is not the gate; freshness and listicle
  presence are.**
- **Comparison ("X vs Y")** → the most-cited domain was `ahrefs.com` itself, 18 times. **The named vendor's own
  comparison page wins the comparison query.** Backlinko's well-known post: retrieved, never cited.
- **News ("latest X")** → all 3 citations went to Google's own properties. A 3-day-old Search Engine Land piece
  was retrieved and ignored. **Own your changelog; don't try to out-rank someone's own announcement.**
- **Local** → when the maps index binds, business place-entities take *every* citation and the editorial
  listicles get nothing. When it can't bind (no location shared), the listicles inherit the whole answer.

## YouTube and Reddit swap places

The single most transferable finding. On the earbuds query, YouTube and one niche review page took all
citations; **three Reddit threads were retrieved and cited zero times.** On the flat-tyre how-to, YouTube was
cited 22 times across 3 videos.

Mechanism: Perplexity quotes the video; ChatGPT can't. **The Reddit playbook does not transfer. Video is
first-class GEO real estate here.**

## Scoped first-party trust notes

Sources on current builds can carry a `trust` object — a numeric level, a tier name (`credible`, `trusted`),
and a written scope sentence describing *what the domain can be believed on*. Every entry he captured had a
first-party shape: a domain is trusted about its own products and patch, not in general.

**Consequence:** the question shifts from "how do we look authoritative" to **"what are we the unambiguous
first-party source for?"** Make that legible — our products, our data, our changelog.

Caveats he flags: a missing entry does not keep you out (YouTube had none and took 14 of 40 citations), and the
field went present-but-empty → absent → populated across three builds in two months. Mid-rollout, not a
stable API.

## Deep Research is a different engine

`pplx_alpha`. ~181s, loads a named `research` skill, runs only ~3 reformulations, then calls `GET_URL_CONTENT`
on 2–4 hand-picked URLs and reads the **full page body**. Those pages dominate: one comparison article took 20
of 30 citation markers alone.

**Consequence:** rank for the 2–3 obvious reformulations to make the retrieved set, then be the most
comprehensive, best-structured page on the topic. This is the one mode where the snippet won't save you and
depth wins outright.

## Reproduce it

You cannot replay a finished Perplexity stream — it's SSE and gone once complete, and on current builds the
socket stays open after the answer finishes, so waiting for it to close hangs forever. The hook must go in
**before** you submit. His console script is in the post under "Run it yourself"; it tees the stream into
`window.__cap` and `window.__snap()` parses the richest snapshot. Reads only your own logged-in session.

Also worth a filter in analytics: cited place links carried `?ct-referrer=perplexity`.
