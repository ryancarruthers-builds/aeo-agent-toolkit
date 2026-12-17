# Method: how the review measures

Every review must measure the way the baseline did, or each change it reports is partly a change in method. `scripts/score.py` is the method; this file is the reasoning.

## The window

Rolling four weeks: the four most recent weekly runs before the review. Most trackers run a prompt set once a week. Example: with Monday runs, a review on 24 March uses the runs of 2, 9, 16 and 23 March.

## The panel

`panel.tsv` is the locked prompt set: about 40–60 prompts in four or five clusters (topics you compete on: "training videos", "enterprise", "integrations"...). Each row has the tracker's `prompt_id`, the main keyword, a demand weight and, on "[tool] alternatives" prompts, the named tool. `in_goal = no` marks prompts you track but have decided not to compete on.

- **Weight** = monthly search volume of the prompt's main keyword (Ahrefs or similar, worldwide). Use a floor (20) when there is no clean keyword or it is navigational. This stops a low-demand prompt with a big swing from moving a cluster.
- Change the panel only at the review, never mid-quarter. A new prompt gets no `baseline.tsv` row, so it reports "no baseline" instead of an invented trend.

## The rules

- rate(brand, prompt) = answers that name the brand ÷ answers to the prompt.
- cluster rate = Σ(weight × rate) ÷ Σ(weight), over `in_goal = yes` prompts.
- On "[tool] alternatives" prompts the named tool counts as 0, but its answers stay in the denominator. Dropping them instead makes the named tool lead its own alternatives cluster.
- Trackers sometimes split one brand under two names (a product name and its domain). Merge them with `tracker_aliases` in `brand.json`.
- A prompt with no answers in the window is left out and flagged. Check it still runs before trusting its cluster.

## Reading the result

- **Headline:** your demand-weighted mention rate per cluster, and the gap to the leading competitor. Compare your own rate with the baseline first: it is measured identically.
- **Per prompt: direction only.** Up or down means a move of 5 points or more. One word of wording can swing a single prompt 25–50 points, so never judge a cluster from one prompt.
- **Leaders can change because tracking changed.** If your tracker starts tracking new brands mid-quarter, a "new leader" may only be newly counted. Say so.

## Provisional baselines

A prompt with fewer than four weekly runs in the baseline window is `provisional`. At the first review, re-pull its first four weekly runs, replace its baseline row, rescore its cluster's baseline and say in the report if the cluster figure moved.

## Setting goals

Measure the gap to the leader on demand-weighted rate, then set a goal that closes part of it in a set time, cluster by cluster. Where you already lead, the goal is to hold the lead. A goal for a cluster you have decided not to compete in is a contradiction: mark those prompts `in_goal = no` instead.

## Checking one shipped page

Find how your tracker stores the URL (usually without scheme or `www`), then count, for the page and its prompts: answers citing it, and of those, answers naming you. Run it for the four weeks before the ship date and the latest four weeks. For a third-party page you got changed, "named when cited" and how the answers describe you matter more than citations.

A page with zero citations may not have been re-crawled yet. Check in Search Console that Google crawled it after the ship date before calling it a failure.

## Decision rules

| Shipped item | Signal | Rule |
|---|---|---|
| New or refreshed page of yours | Citations on its prompts; named when cited | No citations 90 days after indexing was requested → rework it or merge it into a stronger page |
| Third-party correction or listing | Page live with your line; answers citing it use the new facts | Still wrong → one follow-up, then drop |
| Video | Cited in AI Overviews and AI Mode on its prompts | Not cited after a quarter → no follow-up video on that topic |
| Fact fix on your own site | Branded facts accuracy (branded-answer-grading) | Wrong fact persists → find which cited page still carries it |
