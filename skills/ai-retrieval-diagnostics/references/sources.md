# Source index — Suganthan Mohanadasan

All findings in this skill trace to <https://suganthan.com>. He publishes network-traffic teardowns of AI
search engines — reading what the engines actually send to the browser rather than inferring mechanics from
their outputs. That method is why he's worth tracking over the usual GEO commentary.

**This file is a routing table, not a summary.** Four posts are pre-distilled into
`chatgpt-mechanics.md` and `perplexity-mechanics.md`. Everything else is listed with enough detail to decide
whether it's relevant, then **fetched on demand** when a question touches it. Do not answer from a row in this
table — fetch the post and read it.

## How to fetch a post

His site serves clean markdown by content negotiation:

```bash
curl -sL -H "Accept: text/markdown" https://suganthan.com/blog/<slug>/
```

~30KB of markdown with frontmatter, versus a ~40KB Astro HTML shell. WebFetch on the same URL also works. The
`.md` suffix does **not** — it's negotiation on the canonical URL. No MCP, tab, or token needed, so this works
for anyone on the team and inside any session.

**The index to trust is `https://suganthan.com/rss.xml`.** Checked 2026-08-29: the feed and
`sitemap-0.xml` both carry 49 posts, while `llms.txt` carries 38 and omits the three newest, and
`.well-known/ai-catalog.json` lists none. Run `scripts/check_catalogue.py` to diff the feed against this
file; it is Step 0 of the procedure.

## Check these first — live trackers

Each opens with a `cat state # what is true now` block plus a dated changelog. **Reading both is Step 0 of the
procedure — required, every run.** They outrank his articles and this skill.

- ChatGPT: <https://suganthan.com/ai-seo-research/chatgpt/>
- Perplexity: <https://suganthan.com/ai-seo-research/perplexity/>

## Tier 1 — Core retrieval mechanics (pre-distilled, read in full)

Already captured in `chatgpt-mechanics.md` / `perplexity-mechanics.md`. Fetch only to verify a specific claim
or re-check after a tracker update.

| Slug | Date | What it establishes |
|---|---|---|
| `chatgpt-new-search-language` | 2026-08-21 | **Part 4.** ChatGPT replaced the JSON tool call with a pipe-delimited query language between 16 and 20 Aug. Freshness windows (commercial probes get 30 days), a domain-targeting slot filled from memory, verticals (`fast`/`product`/`business`/`image`/`genui_run`), and `length|long`. The `search_queries` field is gone, which is what FanoutFox parsed. |
| `chatgpt-searches-subreddits` | 2026-08-25 | **Corrects Part 4 on Reddit.** ChatGPT targeted one subreddit by name with a 3,650-day window and gave it 6 of 8 citations. His own words: the "Reddit is an invisible input" reading "doesn't hold as a rule". Reddit citation is query-dependent. |
| `chatgpt-decides-before-it-searches` | 2026-08-10 | The two-games split. Shortlist exists before retrieval. 68.9% vs 2.1%. |
| `how-chatgpt-picks-sources` | 2026-06-24 | Part 1. `turn_use_case` buckets, the `text` dead end, fetched/cited/mentioned. |
| `how-chatgpt-picks-sources-part-2` | 2026-07-14 | Part 2. `supporting_websites` runner-ups, sealed source prompt, 3-account correction. |
| `how-perplexity-picks-sources` | 2026-07-27 | Classifier scorecard, trust notes, YouTube-over-Reddit, Deep Research deep-read. |

## Tier 2 — Measurement and AI-visibility tooling

**Fetch when:** someone asks how to *measure* AI search performance, wants AI traffic isolated in GSC/GA4, or
asks whether we're visible to a specific crawler or training corpus.

| Slug | Date | Fetch this when the question is… |
|---|---|---|
| `how-to-track-ai-mode-traffic` | 2026-08-18 | "How do we see AI Mode / AI Overview traffic?" Four methods incl. a regex and a classifier for 100k queries/run. |
| `ai-mode-queries-search-console` | 2026-08-13 | "What are these weird queries in GSC?" Classifies 7 kinds of AI conversation leaking in, from 16 months of data. |
| `gsc-mcp-image-seo-tools` | 2026-08-27 | "Are we losing image search?" One page took 102,657 image impressions and 2 clicks; ships 8 free image SEO tools in his GSC MCP. |
| `fanoutfox` | 2026-07-21 | "How do we read the fan-out without DevTools?" His free Chrome extension; retrieved-vs-cited per domain. |
| `common-crawl-checker` | 2026-08-02 | "Are we in the training data?" / "Did we ever block CCBot?" Reads 12 months of Common Crawl history, dates when a block appeared. |
| `cloudflare-markdown-for-agents` | 2026-04-19 | "Should we serve markdown to agents?" 44 days, 1,421 logged AI requests; Claude was the #2 consumer. |

## Tier 3 — Agent-readiness, schema and standards

**Fetch when:** someone proposes technical/structured-data work for AI visibility, or asks about a specific
standard. Note the Step 3 caution in SKILL.md — this work does not fix a category-vocabulary problem.

| Slug | Date | Fetch this when the question is… |
|---|---|---|
| `three-lives-of-schema-markup` | 2026-05-13 | "Does schema help with LLMs?" Three systems read it for three different purposes; most articles conflate them. |
| `how-to-make-website-agent-ready` | 2026-05-25 | "Should we make the site agent-ready?" Protocols, headers, well-known files — with an honest "and whether you should bother yet". |
| `open-knowledge-format` | 2026-06-14 | "What's OKF?" Google's markdown standard for handing content to agents; what it does and doesn't do. |
| `agentic-resource-discovery` | 2026-06-19 | "What's `ai-catalog.json`?" He shipped it, validated it, and a reference client discovered him. Includes a Cloudflare catch. |
| `webmcp-implementation-guide` | 2026-05-12 | "Should we put an MCP on our site?" His WebMCP build. Read before anyone proposes this — see Step 3 in SKILL.md. |

## Tier 4 — SEO data tooling and analysis

**Fetch when:** the question is about our own analytics pipeline, keyword valuation, forecasting, or auditing —
not about AI retrieval. Several overlap with MCP servers you may already run.

| Slug | Date | Fetch this when the question is… |
|---|---|---|
| `bigquery-mcp-server` | 2026-03-29 | "Can we query GSC+GA4 together?" 32 tools, revenue per keyword, anomaly detection. |
| `google-analytics-bigquery-mcp-server` | 2026-04-22 | "What are our keywords worth?" 6 tools: revenue per keyword, content ROI, position value modelling. |
| `google-search-console-mcp-server` | 2026-03-22 | "How do we set up the GSC MCP?" OAuth walkthrough, 20 tools: quick wins, decay, cannibalisation, CTR benchmarks. |
| `content-calendar-mcp-server` | 2026-04-23 | "Turn keyword clusters into a calendar." Includes intent-mismatch detection. |
| `forecast-seo-traffic-prophet-claude-code` | 2026-04-06 | "Can we forecast organic traffic?" Claude vs ARIMA vs Prophet on 486 days of GSC data. |
| `not-provided-keywords-google-analytics` | 2026-06-01 | "Can we recover (not provided) keywords?" Three approaches compared honestly. |
| `ai-skill-technical-seo-audit` | 2026-03-04 | "Automate the audit after a crawl." Turns a crawl export into a scored, prioritised audit. |
| `how-to-use-wayback-machine` | 2026-03-09 | "We lost content in a migration." CDX API process; he recovered 53 images. |
| `ahrefs-mcp-server-manus-skill` | 2026-03-07 | "Connecting Ahrefs MCP to another client." What broke and the working setup. |
| `logfile-analysis-seo` | 2020-07-21 | "What do the crawler logs tell us?" Dated, but the method holds. |

## Tier 5 — Adjacent AI tooling

**Fetch when:** specifically asked. Little AEO relevance; here for completeness.

| Slug | Date | Topic |
|---|---|---|
| `run-llm-locally` | 2026-04-10 | Ollama / LM Studio, local models, privacy |
| `ai-chat-on-my-website` | 2026-02-27 | RAG assistant via Cloudflare Vectorize + Workers AI |
| `rowboat-ai-coworker-knowledge-graph` | 2026-03-06 | Open-source assistant building a private knowledge graph |
| `openclaw-for-seo` | 2026-02-23 | OpenClaw setup and SEO use cases |
| `visionclaw-openclaw-meta-glasses` | 2026-02-23 | OpenClaw on Ray-Ban Meta glasses |
| `build-macos-ios-apps-with-ai-xcode` | 2026-03-05 | Building macOS/iOS apps with AI, no Swift |
| `how-i-built-this-site` | 2026-02-25 | WordPress → Astro, TinaCMS, Cloudflare Workers |
| `keyword-hunt-technical-seo-puzzle` | 2026-05-07 | A technical-SEO puzzle he built; 20 cloaked keywords |

## Tier 6 — Archive and off-topic

**Rarely fetch.** Older SEO fundamentals and personal posts. Listed so the catalogue is complete and nobody
assumes a gap.

| Slug | Date | Topic |
|---|---|---|
| `seo-predictions-scorecard` | 2026-04-01 | Grading his own 2020 predictions. Useful for calibration on forecasting confidence. |
| `google-search-profile-outside-us` | 2026-06-05 | Google Search profiles from outside the US. **Geographic, not generative** — see terminology note. |
| `seo-competitor-analysis` | 2019-12-09 | Finding niche rivals |
| `website-redesign-seo` | 2019-05-06 | Preserving equity through a redesign; URL strategy, redirects |
| `what-will-it-mean-to-do-seo-nowadays` | 2020-05-15 | SEO evolution essay |
| `seo-problems` | 2019-09-15 | Zero-click, GMB spam, shrinking organic |
| `seo-outsource-guide` | 2019-06-02 | Outsourcing SEO |
| `seo-tips` | 2019-03-17 | 19 tips; keyword research through schema |
| `next-gen-image-formats-for-seo` | 2019-03-01 | WebP, JPEG 2000, JPEG XR |
| `rank-math-seo-plugin-review-from-an-seo-guy` | 2019-02-19 (upd. 2026) | Rank Math review, WordPress |
| `newsletter-cost-at-scale` | 2026-05-16 | Listmonk + AWS SES at \$8/mo vs Beehiiv/Kit/MailerLite |
| `roam-virtual-office-review` | 2026-02-26 | Roam virtual office for remote teams |
| `youtube-handle-stolen-by-bot` | 2026-03-19 | Lost a YouTube handle to a bot |
| `get-your-dream-handle-on-x` | 2026-03-14 | Claiming an inactive X username |

## Note on his terminology

**His `geo` tag means two different things.** Most posts tagged `geo` are *generative engine optimization*. But
`google-search-profile-outside-us` is *geographic*. Don't filter by tag alone.

## Disclosures

He owns [Keyword Insights](https://keywordinsights.ai/) and builds [FanoutFox](https://fanoutfox.com/), and
discloses both in-post. The intent-clustering recommendation is genuinely applicable to our cannibalisation
problem and is also his product. Weigh accordingly.

## Maintaining this index

Catalogue built 2026-08-20 from <https://suganthan.com/blog/> — 49 posts, complete as at that date.

**Refresh from `sitemap-0.xml`, not `llms.txt`.** One request returns every URL with a `<lastmod>`, which equals
the post's `dateModified`, so it is the only cheap way to see that an *existing* post was revised — and 19 of
the 46 had been revised after their publish date when this index was built, including three of the four Tier 1
posts. The markdown responses carry no date and no `Last-Modified`/`ETag` header, and `llms.txt` lists only 38
of the 46, so neither will tell you. Diff slugs for new posts, diff `lastmod` for changed ones.

```bash
curl -sL https://suganthan.com/sitemap-0.xml
```

No shell? `WebFetch` the same URL — it's plain XML, no negotiation needed.

Then re-read whatever moved and update `chatgpt-mechanics.md` / `perplexity-mechanics.md`. Do this when Step 0
surfaces a tracker change that contradicts a distilled file, not on a calendar — his own part-1 conclusions
survived 10 days, so a quarterly cadence would have shipped a stale claim for the remaining 80 days of it.
