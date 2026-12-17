# Applying this to your brand

How to run the diagnostic against your own data, and the traps that come up in practice.

## Cross-check the game-one / game-two call

Reading the fan-out queries tells you whether a model names you. Don't stop there:

| Source | What it answers |
|---|---|
| **AI visibility tracker** (Athena, Profound, Peec, Ahrefs Brand Radar...) | Share of voice, mention rate, citation rate, position, per-prompt answers, cited pages |
| **Google Search Console** | AI Mode and AI Overview queries leaking into your own search data (see his AI Mode tracking post for the regex approach) |

**If a tool isn't connected,** don't block: name the number you need and ask for it (share of voice, citation rate, which competitors the answer named). The diagnosis needs the values, not the tool.

**Three filters do most of the work, if your tracker has them:**
- **By engine.** Run every cross-check per engine. ChatGPT and Perplexity behave differently, so an all-engine average hides exactly what you're diagnosing.
- **Branded vs non-branded prompts.** The closest instrumented proxy for the two games: non-branded prompts ask whether the model names you unprompted. A weak non-branded mention rate with healthy branded numbers is a vocabulary problem, and no page work will move it.
- **By location.** The geo half of "vary tier and geo". It doesn't vary account tier, so the cohort caveat still applies.

**Mention rate and citation rate are different on purpose.** Mention is "did the answer name us"; citation is "were we the source behind a claim". High mention with low citation is the third-party-verdict pattern (Step 4c), not a retrieval problem. Pull both before calling it either.

**The mapping that matters:** the tracker tells you *whether* you're cited; the fan-out read tells you *why*. Low share of voice with your name absent from the model's own query is a game-one problem that no page work fixes. Low share of voice with your name present is a game-two problem, and that one moves in weeks.

## Traps

- **Don't read a category number as a term number.** Standing varies a lot by term. Pull the live figure per prompt before concluding anything.
- **Your competitive set is whoever the model names.** Run the five-run test and record which competitors appear unprompted. Names in every run are the real competitive set; names that come and go mark contested ground, the highest-value target.
- **The displacement query is the best shot.** "Alternatives to <competitor>" pulls in names the model already knows. On Perplexity, the named vendor's own comparison page is what gets cited, which argues for honest comparison pages of your own (see `compare-page-review`).
- **Video matters on Perplexity.** YouTube is cited heavily there while Reddit is ignored, the inverse of ChatGPT.
- **Watch for fetched-never-cited.** A brand fetched 66 times and cited zero is a page problem, not an awareness problem, and the cheapest thing here to fix.
- **Check what your pricing page leaves unstated.** Facts route to official pages, but only if you've published the fact. Where your page says "Contact sales", a third-party guess becomes the cited fact. "Starts at $X" beats silence for AI visibility.
- **Use the runner-up layer for competitor work.** `supporting_websites` shows, per claim, who beat you and in what words. It also exposes your own pages losing to each other.

## Sanity checks worth running once

- **Common Crawl:** run his checker on your domain to confirm no CDN or firewall rule ever blocked CCBot.
- **AI Mode queries in GSC:** apply his regex or classifier to your Search Console data.

## Where the work goes next

This skill diagnoses one term in depth; `prompt-research` sorts a whole topic first. Others execute.
- Game one (vocabulary): earned coverage. `ai-citation-sources` finds the lists and comparisons to get on; `publisher-outreach` drafts the asks.
- Game two (conversion): one tight page per intent. Consolidate pages that answer the same claim, and for comparison pages use `compare-page-review`.
