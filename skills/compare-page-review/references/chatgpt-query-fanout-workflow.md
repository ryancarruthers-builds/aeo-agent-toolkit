# ChatGPT query fan-out logging workflow

Use this with the [queryfanout Chrome extension](https://queryfanout.com/extension). The extension records the web searches ChatGPT runs behind an answer. On a free, logged-out ChatGPT chat, every search call is hidden: the extension sees that a call happened and which sources were cited, but not the query text. So each prompt also asks ChatGPT to print its searches at the end of the answer, and those printed queries are the log.

## One-time setup

1. Download the extension from https://queryfanout.com/extension and unzip it. Keep the `queryfanout-extension` folder somewhere it won't be deleted, because Chrome loads the extension from that folder.
2. Open `chrome://extensions`, turn on Developer mode, click **Load unpacked**, and pick the `queryfanout-extension` folder.
3. Pin the extension from the puzzle-piece menu.
4. Open https://chatgpt.com/ while logged out. No sign-in is needed. If a sign-in popup appears, dismiss it and stay logged out.
5. Click the extension icon to open its side panel. If it asks about sharing, choose **Keep it local** so captures stay in the browser and aren't added to the public index.

## Run one prompt

1. In the side panel's top right, if the switch says **Paused**, click it so it says **Recording**. Nothing is captured while it says Paused.
2. Refresh https://chatgpt.com/ so the chat is empty. Do this before every run, including the first.
3. Send the prompt with this sentence added at the end, separated by a space:

   ```
   At the end, log all exact search queries you used, verbatim, grouped by search call.
   ```

   For example:

   ```
   yourbrand vs competitor At the end, log all exact search queries you used, verbatim, grouped by search call.
   ```

4. Wait until the answer finishes. Copy the search queries ChatGPT printed at the end, verbatim, keeping them grouped by search call. Also note what the extension's **Latest** tab shows for that run: number of search calls, how many were hidden, and the cited sources.
5. Repeat steps 2 to 4 until the prompt has been run 3 times.
6. If the panel asks **Share anonymously** or **Keep it local**, choose **Keep it local**.

## Record the results

Make a CSV with one row per query:

```
prompt,run,search_call,query
```

- `prompt` is the original prompt, without the added logging sentence.
- `run` is 1, 2, or 3.
- `search_call` is the search call number ChatGPT grouped the query under.
- `query` is the query exactly as ChatGPT printed it.

Don't rely on the extension's History CSV or JSON export for the query text. On logged-out ChatGPT those exports have empty query columns, because the queries are hidden. Use them only for the cited sources and the call counts. The queries themselves come from the list ChatGPT printed at the end of each answer.

## Notes from the first run

A "<brand> vs <competitor>" prompt in a B2B SaaS category, 3 runs, December 2026.

- The extension marked every search call as hidden, so the logged queries all came from the list ChatGPT printed.
- Runs 1 and 3 each made 2 search calls. Run 2 made 1.
- Search call 1 was the same shape every time: one comparison query (features, pricing, and usually analytics, integrations and the current year) plus one official-pricing query for each brand.
- The second call, in runs 1 and 3, searched only the competitor's pricing page (a `site:` query naming its plan tiers and the year). There was no matching follow-up for our pricing.
- Cited sources were mostly the same across runs: our pricing and features pages, the competitor's pricing page and its own "vs" page, and a handful of third-party comparison posts.
