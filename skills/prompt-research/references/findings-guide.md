# Findings guide: what the evidence means, and where each fix goes

Read this before writing the findings (step 6). It covers:
- the questions to answer;
- the traps that make the numbers mislead;
- the pilot's patterns to check;
- where each kind of work goes.

The pilot covered one prompt, so treat its patterns as guesses that each topic either confirms or breaks. Say which.

## Questions to answer

1. **Which problem does this topic have?** Retrieval, consensus or framing (SKILL.md step 3). Give the one piece of evidence that settles it. If the prompts split across problems, say how many fall under each.
2. **Are you named, cited, used?** These are three different numbers. Give them per engine, with n.
3. **Which pages do the engines keep choosing, and do they name you?** List the recurring pages, who owns each (vendor or third party), and which vendors each one names. This is the consensus check: if most recurring third-party pages name the same 3–4 vendors and not you, answers will too.
4. **What are the job slots?** Answers sort vendors into jobs. In the pilot these were capture, training, execution and library. Name the slots in the answers' own words and who holds each. If no slot fits your brand, that is the finding, and positioning has to settle it before any content work.
5. **What separates the recurring pages from the comparison pages?** Use the features table. Only a difference between those two groups is a lesson. Features both groups share explain nothing.
6. **Only if step 5 ran: which passages get lifted?** For the top 3 used domains, open the quoted passages and describe their shape and where they sit on the page. Leave the consensus lines out of this.

## Traps: how the numbers mislead

| Trap | Why | What to do |
|---|---|---|
| Small samples | Half or more of citations are gone the next day, and about 75% of those come back within 20 days (Ahrefs, *How Stable Are AI Citations?*, Oct 2026). Six answers per engine can swing on one run. | Show n beside every number. Under 10 answers, call it a pattern to check, not a measurement. Prefer the topic sweep over one prompt. |
| Pooling engines | Engines differ in which sources they show: Perplexity left 76% of the pages it read uncited (Ahrefs self-promotion experiment, Jul 2026). Their top sources barely overlap (Ahrefs, 86% not shared). | Report each engine separately. |
| Crediting one page with what many say | Engines favour passages that other retrieved pages back up (iPullRank manual, Ch. 08 › selection). A line on many pages gets used *because* many pages say it. | Lines on 3+ cited pages count as consensus and credit no single page (`also_on`). |
| Reading "no source" as the model's own knowledge | Engines also use pages they read but don't show. | Call it "no displayed source". |
| Judging pages only by the typed prompt | The typed query is a seed; engines run several searches behind it (iPullRank, Ch. 08 and 14). ChatGPT repeated the same searches day to day only 26% of the time, and only 12% of cited URLs rank in Google's top 10 for the original prompt (Ahrefs). | For retrieval problems, check the searches behind the prompt, not just the prompt. |
| Learning from winners only | The pages that recur and the pages that were retrieved once may share the same features. | Compare against the comparison pages. |
| Treating a tracker as a real user | Trackers run single fresh prompts, with no memory or earlier turns (iPullRank, Ch. 20). | Fine for comparing over time and against competitors. Say the absolute rates aren't what buyers see. |

## Patterns from the pilot (check each one)

| Pattern | What it looked like | Check |
|---|---|---|
| Top-of-page "Best for" list | A competitor's "Too long? Read this first" box: one line per tool, "Name: Best for X, with [features]. [price]". Copilot copied it almost word for word as its ranking. | Do the recurring pages open with one, and do the comparison pages lack it? |
| Self-ranking isn't filtered | Two vendors ranked themselves #1 on their own lists, and answers repeated that as a neutral verdict. | Are vendor-owned lists among the recurring pages? |
| Your list helps rivals | The brand's page was used twice, both times for its lines about competitors. Its FAQ recommended the four slot holders. | Does your page give the slots away? |
| Dated, specific facts | Billing changes with a month, acquisitions, funding rounds. | Do recurring pages carry more dated facts and prices than the comparison pages? |
| Video as a source | YouTube was used in 8 of 35 answers; sponsored videos supplied whole sections. | Is youtube.com among the recurring domains? |
| Small publishers | One AEO agency's Medium post was used in all 5 answers that cited it. | Small third-party pages that recur are cheap placement targets. |

## Before proposing copy changes

- **Retrieval first.** If no answer in the topic cites a page of yours, rewriting copy won't help. The page has to be found first.
- **Consensus before copy.** If the recurring third-party pages don't name you, your page will mostly be read and then passed over. Copy helps only when three conditions from Ahrefs' self-promotion experiment hold: some third parties back the claim, the page fits the query, and buyers don't already know you for it.
- **Facts first, then writing.** List the facts the page should carry before anyone touches copy. Each fact should be specific (a number, price, limit or date), name its source in the same sentence, and make sense on its own, because answers lift single sentences.
- **Fix thin pages; leave strong ones alone.** Statistics and named sources help pages that lack them. Bolting checklist edits onto a page that is already used can lower citations (FeatGEO, 2026, lab study).
- **No generic checklists.** Only recommend what separated the recurring pages from the comparison pages in this topic.

## Where each finding goes

| Finding | Kind of work | Notes |
|---|---|---|
| Retrieval: no page of yours is cited, or none ranks for the searches behind the prompt | New page or retargeted section; indexing | ai-retrieval-diagnostics explains the two games. Check rankings in GSC or Ahrefs. |
| Consensus: recurring third-party pages don't name you | Placements on those pages, ranked by how many prompts they recur in | publisher-outreach, with ai-citation-sources to pick the plays. |
| Consensus: you're behind on Reddit or web mentions | Community and PR work over months | Slow. Report the gap in Brand Radar numbers. |
| YouTube recurs | A roundup or comparison video for the topic | Comparison and roundup videos fit buying-intent prompts best. |
| Framing: wrong slot or wrong facts | Page rewrite, facts first, with your slot line near the top | For comparison pages, use compare-page-review. |
| No slot fits your brand | Positioning decision before any content | Then use the line in brand.json, word for word. |

## Findings page shape

1. **Lead with two sentences:** the problem this topic has, and the evidence. For example: "named in 4 of 60 runs across 15 prompts; 9 of the 11 recurring third-party pages name the market leader, 1 names us".
2. **Per-engine table:** runs that name and cite you, with n.
3. **Recurring pages:** owner, number of prompts, and which vendors each names. Then the features table comparing them with the comparison pages and yours.
4. **Job slots,** in the answers' own words.
5. **Step 5 results, if it ran:** cited vs used, consensus lines, and what was lifted from your page.
6. **What your page can't fix:** consensus, answers with no displayed source, sponsored content.
7. **Actions,** each tagged with its kind of work from the table above. Activity level only; scope the specifics when the work starts.
8. **Method notes:** dates, prompts, sample sizes, what failed to fetch, page changes inside the window, and the caveat that the tracker runs single fresh prompts.
