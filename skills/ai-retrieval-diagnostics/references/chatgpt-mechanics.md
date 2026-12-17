# ChatGPT — how it picks sources

Distilled from Suganthan Mohanadasan's three-part network-traffic teardown, all three read in full.
Structural findings are firm; every percentage is directional and cohort-specific (see "Don't extrapolate"
below — this matters more here than anywhere else in the skill).

- [Part 1 — How ChatGPT Actually Picks Sources](https://suganthan.com/blog/how-chatgpt-picks-sources/) (Jun 2026)
- [Part 2 — It Changed While You Were Reading](https://suganthan.com/blog/how-chatgpt-picks-sources-part-2/) (Jul 2026)
- [Part 3 — It Already Knows Who's In The Running](https://suganthan.com/blog/chatgpt-decides-before-it-searches/) (Aug 2026)

## The pipeline

1. **The query gets bucketed** into `turn_use_case` — he saw six: `instant search`, `shopping`, `text`,
   `local`, `thinking`, `image generation` — his tracker now lists the reasoning class as `reasoning`.
   **If it lands in `text`, ChatGPT does not search at all.**
2. **It writes its own search queries**, readable in the JSON your browser downloads under `search_queries`
   (renamed from `search_model_queries`, early Aug 2026).
3. **Those queries already name brands nobody mentioned.** In 21 of 27 conversations the *first* query —
   before any fetch, so nothing could have been learned from results — contained brands the user never typed.
   Reproduced across 11 of 13 unrelated categories.
4. **Then one `site:` probe per shortlisted name**, aimed at that company's own domain. The fan-out isn't a
   search for candidates; it's the model walking a list it already had.
5. **A second filter picks citations.** ~3.1% of retrieved pages get cited.

**Consequence:** a `site:yourbrand.com` probe only runs if we were named in step 3. Miss the shortlist and our
site is never looked at, however well built.

## What being named is worth

Across 57 conversations, brands named in ChatGPT's own query reached the answer **68.9%** of the time; brands
merely fetched managed **2.1%**. A 33× gap.

**Quote the 21-of-27 instead.** He flags that the 68.9/2.1 comparison is computed over whole conversations, so
a brand learned in turn one and queried in turn two counts as pre-known — and says outright that "the clean
number is the 21 of 27." Use the first-query test as the claim and the 68.9/2.1 gap only as direction. The gap
is too large for contamination to explain it away, but it is not the headline.

## The `text` bucket — where no page can win

Some queries never reach the web. "How do I change a flat tyre", "write a Python function...", "translate
this" all returned `text` with an empty network tab.

The alarming one: **"latest treatment guidelines for type 2 diabetes" also came back `text`** — a current,
high-stakes question answered from training. 3 of 10 deliberately current questions got no search at all.

**Wording decides the bucket, not the topic.** "Best coffee near me" flips to local; "best 4K TVs to buy"
turns on shopping; "best 4K TVs with reviews" stayed a normal search. A maths question jumped to a reasoning
model under `thinking`.

**Check the query even searches before spending anything on the page.** For `text`-bucket queries the only
route in is training data — which means long-run authority and making sure crawlers like Common Crawl can see
the site, not page work.

## Fetched ≠ cited ≠ mentioned — three outcomes, not two

The distinction most people muddle, and worth being exact about:

- **Fetched** — the page is pulled into context (`result_source`). The reader never sees it.
- **Cited** — attached as the source behind a specific sentence. The clickable footnote.
- **Mentioned** — the brand name appears in the answer, often as a chip, **but isn't the source of the claim.**

You can win or lose each independently. **"You can be mentioned without being cited, and cited without being
mentioned."** Part 3 adds that 86 brands were recommended with their site never fetched at all — a mention
does not require a crawl.

**The rule that follows: you can't cite yourself.** Vendor pages do get cited, but *for their own facts* —
pricing, specs. The verdict on which product is best gets cited to a third party. So earn third-party
coverage for the verdict and own the facts on your own pages.

Two mechanics underneath: citations bind to a *specific sentence*, so topical relevance isn't enough — you
have to be the best support for a precise claim. And results are **deduped by domain**, so 20 thin pages
collapse into 1.

## The runner-up layer — `supporting_websites`

The most actionable find in the series, and it's a genuinely new instrument. Empty in June, populated by July:
**when ChatGPT cites a source for a claim, that citation carries an array of other pages that supported the
same claim but didn't win the visible slot.**

Per claim, you can see exactly who beat you and who you beat — not "competitor X gets cited more", but *this
sentence, you were runner-up, here's the page that won.*

Two flavours:

- **Self-competition, made observable.** An emirates.com page cited with other emirates.com pages demoted
  beneath it, including a German-locale duplicate of the same page. **The 20-thin-pages problem is no longer a
  theory — you can watch your own pages lose to each other.**
- **Competitive.** On a crawler-verification claim, `ahrefs.com/robot` won with `semrush.com/bot` and
  `mj12bot.com` sitting underneath as support. One claim, three rivals, one visible winner.

Since 21 July the field rides on the citation items rather than the retrieval entries.

**Use it as a per-claim competitive audit:** run our money queries, pull the stored conversation, and study
how the winning page states the claim we lost — in the exact words that won it. No paid tool surfaces this yet.

## Source selection is a policy, not a behaviour

Every conversation carries two hidden system messages, flagged `identity_prompt` and
`sources_and_filters_prompt`. He proved the slot exists — 64 instances across 30 conversations — but the
content ships empty; OpenAI strips it server-side. **The safe is provably there and cannot be opened.**

You can still watch the policy execute. The fan-out appends the *kind of source it wants*: "Emirates
official", "AhrefsBot official", "official crawler IP ranges" — the word "official" appeared 17 times across
his census, bolted onto factual queries.

Three implications:

1. **Source selection lives in an instruction OpenAI can rewrite any day**, without retraining or announcing.
   That's why the plumbing moved within 10 days of part 1.
2. **Nobody can honestly sell "ChatGPT's ranking factors."** The real instructions never leave OpenAI's
   servers. Everyone claiming to know them is guessing.
3. **Read the policy through behaviour.** Facts route to official pages, opinion to reviews and Reddit. When
   the behaviour changes, assume the memo got a new draft.

**So be the official page for our own facts.** Keep pricing, specs and docs in plain HTML on pages that are
unmistakably ours. His pointed example: if you won't publish enterprise prices, at least say "Starts at
$5,000" rather than "Contact sales" — **because a Reddit comment claiming your product costs $20,000 gets
stated as fact when your own page won't say otherwise.**

## Citation mechanics

Of 3,554 retrieved pages across 57 conversations, 110 earned a citation — **3.1%**. That is roughly **62 pages
read per answer and ~2 credited**. (Part 3 states "around 600 pages... credits about 30", which the arithmetic
and his own tracker both contradict; the tracker's per-conversation figures are the ones to use.)

- **Domain-group position** is the strongest signal: 1st 5.2% · 2nd 4.6% · 3rd 2.4% · 4th 1.7% · 5th 0.6% ·
  6th+ 0.3%. Below the top two, citation is a rounding error.
- **Two tightly matched pages** convert best (6.2%); six or more collapses to 1.7%.
- **Relevance qualifies but doesn't select** — cited pages were top-5% claim matches but the single best match
  only 20% of the time.
- **Reddit gets cited, YouTube almost never** (Reddit half now query-dependent, see the 25 Aug correction above) — fetching a YouTube page yields metadata, not the transcript,
  so there's nothing to bind a citation to. Reddit was fetched 278 times and cited 11; YouTube fetched 201 and
  cited 0.

**This one has external corroboration**, which is worth knowing since most of his numbers don't: Ahrefs across
1.4M ChatGPT prompts found Reddit cited at 1.93% vs YouTube 0.51%, and Profound found the same gap. Note this
is the *opposite* of Perplexity — see `perplexity-mechanics.md`.

## The search tool was rebuilt, 16-20 Aug 2026

The JSON tool call became a pipe-delimited query language. One search per line:
`call_type|query|freshness_days|domain`, the block closing with `length|long|medium|short`.

**`search_queries` is gone from the payload.** That is the field the fan-out was read from, and the field
**FanoutFox parses** — assume the extension is broken for this until it ships an update, and say so rather
than recommending it blind.

What the new fields mean for us:

- **Freshness window (third field).** Stock price 2 days, football 7, **commercial product research 30**,
  earnings 90, Reddit lines 365, one subreddit probe 3,650. Every brand probe on his commercial questions
  carried **30 days**. If that reading is right (his assumption, no spec), *a pricing or comparison page
  untouched for a month is competing from outside the default window on exactly the queries where vendors
  get compared.* Cheapest action this file contains: keep the buying-question pages changing monthly, with
  real changes and visible dates.
- **Domain slot (fourth field).** `site:` moved out of the query words into a parameter, filled from the
  model's memory. A stale or wrong domain wastes one of about four searches — he watched Profound probed at
  `profound.ai` when they run `tryprofound.com`. Rebrands, migrations and country domains are the risk.
  Worth confirming the probes aim at your main domain rather than a subdomain.
- **`length|long/medium/short`.** Reads as how much text to pull per result, so most searches take a
  **bounded excerpt rather than the page**. One more reason the answering sentence has to sit where an
  excerpt starts.
- **Verticals.** `fast` is web search; `product` is a catalogue lookup (physical goods only, its own game);
  `business` is a places lookup that runs the shortlist mechanic on venues; `image`; and `genui_run`, which
  returns a widget with **no citation surface at all**. Whole query classes are moving off the citation game.

## Reddit on ChatGPT: query-dependent, corrected 25 Aug 2026

Same account, four days apart, both commercial:

| Query | Fetched | From Reddit | Citations | Won by Reddit |
|---|---|---|---|---|
| whatnot seller tips | 71 | 48 | 8 | **6** |
| best ai live chat support software | 221 | 84 | 11 | **0** |

He published the second first and read it as Reddit becoming an invisible input. The first capture made him
withdraw it: **"It holds for that conversation. It doesn't hold as a rule."** He also caught ChatGPT targeting
a *single subreddit by name* — `site:reddit.com/r/whatnotapp` with a 3,650-day window — chosen before any fetch.

His guess for the split, labelled a guess: the forum wins the citation when the honest best source is a forum,
and loses in vendor categories where pricing pages, docs and comparison sites compete for the same claims.
**Most B2B SaaS categories are the second kind.** Expect fetched-and-ignored on prompts like these; do not generalise it to every query.

Related: Ryan Jones found Bing has stopped returning Reddit for ordinary commercial queries, and Bing sits
behind ChatGPT retrieval. `reddit.com` appeared zero times in the HTML of six commercial SERPs he checked.

## Don't extrapolate from one account

The most important methodological caveat in the series, and it constrains everything above. Three accounts saw
three different ChatGPTs for the same field:

| Account | What `result_source` showed |
|---|---|
| Free tier, Italy | `labrador` on everything, no scraping vendors ever |
| His own, Plus, UAE | `bright` dominant (558 of 595), thin `labrador`, no `bing` |
| Germany | `bing` appearing, reproducible across prompts |

It drifts on a single account too — `oxylabs` was live in June and gone 10 days later, with `serp` back.

He retracted his own part 1 claim on the back of this: he'd described `labrador` as a licensed tier you can't
join without owning a national newspaper. Wrong — on free accounts it appears to be the default pipe for
everyone, tiny sites included. **"The field doesn't grade quality. It names which fetcher OpenAI routed your
page through, for that user, in that cohort, that week."**

**Practical rule: vary tier and geo before declaring a win or a crisis.** Auditing from one account audits a
cohort, not the product. That his own published claim survived only 10 days is the strongest available argument
for re-verifying anything here before it drives spend.

## There is no score to reverse-engineer

Worth stating flatly because it kills a whole category of vendor pitch: **no numeric quality, authority or
trust score for a web source appears anywhere in ChatGPT's traffic or client config.** Perplexity's trust
tiers are the closest either engine comes, and they order nothing inside an answer. Whatever sorts the
retrieved set stays server-side. Anyone selling reverse-engineered "ChatGPT ranking factors" is guessing —
and per the sealed `sources_and_filters_prompt` above, the real instructions are a named object that never
leaves OpenAI's servers.

## Volatility log

Documented format churn, as a calibration on how fast this decays: query key renamed early Aug 2026 and
captured fan-outs dropped from ~12 searches per answer to 4; the scraper-vendor field deleted 21 July 2026;
`supporting_websites` moved from retrieval entries to citation items the same day; a `local_results_limit`
finding from part 1 walked back. Anything here older than a quarter needs re-checking.

## Reproduce it — with a warning

ChatGPT in Chrome → DevTools → Network → ask "best [category] 2026" → filter `conversation` → open the
response → search for `queries`. Read the first query and look for names you never typed.

**This recipe is degrading.** Per his ChatGPT tracker, ordinary search answers now stream over a *persistent
WebSocket opened at page load*, not the request that sent your message — so the payload may not appear against
the request you'd expect, and in his words "the window for reading this in DevTools is narrowing." If the manual
route fails, use [FanoutFox](https://fanoutfox.com/) rather than concluding the mechanism has changed.

**Also gone:** the `result_source` label that tagged each source with its fetching pipeline (`serp`,
`labrador`, `bright`, `oxylabs`, `bing`) has been removed from the stored payload. Retrieval now appears as
domain-grouped results with object references and no pipeline name. The three-account comparison above is
therefore **no longer reproducible** — but it stands as a methodological caveat, which is the part that matters.

**Still current:** each cited source is bound to the exact answer span it supports *by character offset*, with
the runner-up list attached. That's the `supporting_websites` instrument, confirmed live on his tracker.
