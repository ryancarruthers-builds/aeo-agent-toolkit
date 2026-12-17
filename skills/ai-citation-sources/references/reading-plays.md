# Reading plays.tsv

One row per checked page. Topics are ordered by total opportunity, pages by score within a topic.

## The 9 plays

From Ahrefs' AEO course: the nine things you can do about a page that AI cites.

| # | Play | What the work is |
|---|---|---|
| 1 | Correct the record | Ask the publisher to fix the wrong facts (the `publisher-outreach` skill). Includes competitors' pages. |
| 2 | Improve how a page describes you | Ask for a better line, position or use case |
| 3 | Ask to be included | Pitch inclusion, only where FACTS.md says you fit |
| 4 | Update your own page | Edit your page: the gap the agent named |
| 5 | Create a page for one prompt | Plan a page for a prompt nothing of yours answers |
| 6 | Build a topic hub | Plan a hub for a whole topic you're thin on |
| 7 | Work with creators and experts | Find people who make content on the topic |
| 8 | Reply in discussions and reviews | Reply in the Reddit, forum or review thread as a named person |
| 9 | Learn from a competitor's page | Note what their page does that yours doesn't |

## The score

`score = citations × prompts in the page's topic that cite it × play weight`

- Play weights live at the top of `scripts/rank_pages.py` (ask to be included weighs most). A cluster can override them with a `weights.json`, e.g. `{"1": 3}` to make correcting wrong facts the top priority in a branded-facts cluster.
- The score ranks effort; it doesn't predict a result. A high-scoring page whose publisher never updates is still a poor bet: say so when you know it.

## Columns worth reading

- `owner`: ours, competitor, neutral-list, review-site, forum, video, other. A competitor's page with wrong facts about you is still play 1.
- `lists_us`, `position`, `list_length`, `recommends`: where you stand on the page and who it puts first.
- `wrong_facts`, `old_framing`: counts. The quotes are in `checks-*.jsonl` for that URL.
- `weeks`: how many of the window's weekly runs cited the page. A page cited every week matters more than a one-off.
- `also_plays`: carries 5, 6 and 7. Decide these per topic, not per page: look for topics where many rows carry them.
- `hold`: the page is on the hold list (for example, part of an outreach test still running). Don't contact it yet.

## Turning rows into work

Group the work by topic, not by page: one activity per topic and play, with the target pages listed. That is the unit a quarterly review can later check.
