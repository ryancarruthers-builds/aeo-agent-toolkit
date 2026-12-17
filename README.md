# AEO Agent Toolkit

Claude Code skills and agents for **answer engine optimization (AEO)**: getting a brand cited, named and described correctly in ChatGPT, Perplexity, Google AI Overviews and AI Mode.

I built these to run AI-search work at a B2B SaaS company in 2026, then rewrote them so they work for any brand. Each one turns a manual, judgement-heavy job into a repeatable workflow. Scripts do the counting, parallel agents do the reading, and a person makes every decision that leaves the building.

## The workflow

```
                     prompt-research
      "why doesn't AI name us for this topic?"
        sweep 10–20 prompts, find the pages AI keeps choosing
                            │
      ┌─────────────────────┼──────────────────────┐
      ▼                     ▼                      ▼
  retrieval             consensus               framing
  engines don't         they find us, but       we're named, in the
  find our pages        third parties don't     wrong slot or with
      │                 recommend us            wrong facts
      ▼                     │                      │
  ai-retrieval-             ▼                      ▼
  diagnostics          ai-citation-sources    compare-page-review
                            │
                            ▼
                     publisher-outreach

  then, on a schedule:
  branded-answer-grading (monthly)  ─►  ai-visibility-review (quarterly)
  is AI right about us?                 did the work move the numbers?
```

## The skills

| Skill | What it does | What it replaces |
|---|---|---|
| [prompt-research](skills/prompt-research) | The starting point. Sweeps a topic's prompts, finds the pages engines cite across the most prompts, and sorts each prompt into retrieval, consensus or framing, since each needs a different kind of work. Profiles the pages AI keeps choosing against pages it retrieved once and dropped. An optional deep trace proves which passage an answer lifted. | Rewriting your own page when the real problem is that no third party recommends you |
| [ai-citation-sources](skills/ai-citation-sources) | Pulls every page AI cites for a topic, tags who owns it, sends parallel agents to read the top 40, and ranks each page with one of Ahrefs' 9 AEO plays. | Reading dozens of cited pages by hand and guessing which ones matter |
| [cited-page-fact-checker](agents/cited-page-fact-checker.md) (agent) | Reads one batch of cited pages, quotes what each says about the brand, flags wrong facts against the fact sheet and picks the play. Runs four at a time. | An analyst afternoon per batch |
| [publisher-outreach](skills/publisher-outreach) | Drafts one email per page with the exact edits inline (`[-old-]` → `[+new+]`), only to fields the page already has. A linter blocks unshipped claims, stale prices and links. Never sends. | Generic "please add us" pitches that get ignored |
| [compare-page-review](skills/compare-page-review) | Codes every AI answer for "<brand> vs X", builds a heat map of which page sections AI copies, and drafts copy changes with one measurable goal. Re-measures after five weeks. | Rewriting comparison pages on instinct |
| [branded-answer-grading](skills/branded-answer-grading) | Monthly: parallel agents grade every branded answer Correct/Wrong/Outdated and every "vs" answer Win/Loss/Tie, and trace repeated wrong claims to the page that carries them. | Spot-checking a few answers and hoping |
| [ai-visibility-review](skills/ai-visibility-review) | Quarterly: demand-weighted mention rate per cluster against a locked baseline and the leading competitor, plus a check of whether each shipped page got cited. | Share-of-voice charts nobody can act on |
| [ai-retrieval-diagnostics](skills/ai-retrieval-diagnostics) | For retrieval problems: decides whether a term is a vocabulary problem (no page work will help) or a citation problem (fixable in weeks) before anyone spends money. Built on Suganthan Mohanadasan's network-traffic research. | Schema and llms.txt projects sold as AI-visibility fixes |

## What I learned building them

- **Exact edits get answered.** Emails that showed the publisher the precise before-and-after text, limited to fields their page already had, got 5 of 12 pages updated within four days. Pitch-style emails had been ignored.
- **Your own page can spread wrong facts about a competitor.** On one comparison page, answers citing it repeated a stale competitor fact 79% of the time, against 38% for answers that didn't. AI copies a page as faithfully when it's wrong as when it's right.
- **Where AI copies from changes page by page.** One page's lifts came mostly from its FAQs; the next one's came from the comparison table and hero card. You have to measure each page rather than reuse the last page's answer.
- **Measurement drifts unless the method is locked.** A tracker adding 37 brands mid-quarter changed who "led" two clusters without one answer changing. The review skill pins the window, the prompt set, the weights and the edge cases (a named tool on its own "alternatives" prompt counts as zero), and says out loud when tracking changes.
- **Cited is not used, and used is not named.** In one pilot, a brand's own listicle was cited in 8 answers and supplied text to 2, and both times the answer took its lines about competitors. A page rewrite can't make an engine recommend a brand nobody else recommends, so prompt-research checks consensus before anyone touches copy.
- **Mention and accuracy are different problems.** Being named often while AI quotes a price retired two years ago is its own failure. The grading skill measures that directly.

## How it's built

- **One brand workspace drives everything.** `brand.json` holds the name, domains, locked positioning lines and the claims never to make; `FACTS.md` is the only source of truth about the product. Every agent, script and linter reads the same files, so a price can't be right in one place and stale in another. See [docs/brand-workspace.md](docs/brand-workspace.md).
- **Scripts count, agents read.** Every number in a report comes from a script, never from an agent's summary. Agents do the reading and judgement, in parallel, each writing structured JSON lines.
- **Swappable data source.** Built on AthenaHQ's MCP server; the scripts take plain JSON, so any tracker or a manual export works. See [docs/data-sources.md](docs/data-sources.md).
- **Read-only by default.** Nothing contacts anyone. Outreach lands as drafts for a person to send; money, link swaps and affiliate offers are always the person's call.
- **Works without the extras.** Each skill says what to do without subagents, code execution or a given connector, so it degrades to a slower run instead of failing.

## Try it

Install as a Claude Code plugin:

```
/plugin marketplace add ryancarruthers-builds/aeo-agent-toolkit
/plugin install aeo-agent-toolkit@aeo-agent-toolkit
```

Or copy a skill folder into `~/.claude/skills/`.

The [example workspace](examples/acme-workspace) is a fictional brand with sample data, so you can run each script without a tracker:

```bash
cd examples/acme-workspace/clusters/onboarding
python3 -I ../../../../skills/ai-citation-sources/scripts/tag_owners.py
python3 -I ../../../../skills/ai-citation-sources/scripts/rank_pages.py
cd ../..
python3 ../../skills/ai-visibility-review/scripts/score.py sample-n.json sample-mentions.json --per-prompt
python3 ../../skills/branded-answer-grading/scripts/score_grades.py sample-grades.jsonl
```

## Credits

- The nine AEO plays come from [Ahrefs' AEO course](https://ahrefs.com/academy) (Sam Oh, 2026).
- `ai-retrieval-diagnostics` distils [Suganthan Mohanadasan's](https://suganthan.com) teardowns of ChatGPT and Perplexity network traffic; every finding links to his posts.
- The ChatGPT fan-out method uses the [Query Fanout extension](https://queryfanout.com/extension).
- prompt-research's page profile follows FeatGEO ("Think Before Writing", Liu and Xu, 2026, arXiv 2604.19113), and its traps draw on Ahrefs' AI citation studies and iPullRank's AI Search Manual.

## About

Built by Ryan Carruthers, growth and AEO. [LinkedIn](https://www.linkedin.com/in/ryancarruthers7/)
