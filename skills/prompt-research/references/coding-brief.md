# Coding brief: where each claim in an AI answer came from

Fill every `<...>` before launching, then give each agent this brief plus its batch file. Delete this line too.

Prompt: "<prompt text>" (<N> answers, <engines>, <first date> – <last date>).
Folder: <absolute path to the prompt folder>
Your batch: <absolute path to batches/batch_K.txt> (one answer file name per line, e.g. a03; with --sample these are the sampled answers only)

Goal: for every claim in an answer, find which cited page it was lifted from, so we can see which sites supply the facts AI repeats and what made those passages liftable. <Brand> (<yourbrand.com>) is the company running this. Its page for this prompt is <our page URL, or "none: we have no page for this prompt">. It is cited in <n> answers and <Brand> is named in <n>.

## Inputs
- answers/aNN.json: {file, date, model, prompt, mentioned, cited, sources[], response}. `sources` is the list of pages the engine cited, in order.
- pages/: saved page text, one markdown file per URL. Our page: pages/<our page file>.md (or "none").

## Steps, per answer file in your batch
1. Read the response. Split it into claims. A claim is one atomic statement:
   - recommendation: a product is named as an option or pick ("ToolA is a strong default").
   - best_for: a product is matched to a use or buyer ("ToolB for recurring workflows").
   - feature, price, limitation: a fact about one product.
   - general: guidance not about one product ("choose based on whether you need training or execution").
   Keep each claim's text as a verbatim snippet of the answer, 25 words max. Put the product in `vendor` (null for general). One product per claim: "ToolC or ToolD" is two claims.
2. Find where it came from. Check, in this order:
   a. An inline citation on that claim: a markdown link, a `#:~:text=` text fragment (decode it; it names the exact passage), or a footnote [n]. Text fragments (Gemini, AI Mode) are exact. Footnote numbers (Perplexity, Copilot) often don't match the `sources` order and are sometimes on the wrong passage, so match by the text itself, not by the number.
   b. The other pages in this answer's `sources`.
   Fetch a page only if pages/ has no file for it. File name = URL without scheme, `www.`, query or fragment, with `/` replaced by `_`, ending `.md` (trailing `_` dropped); YouTube watch pages are `youtube.com_watch_<id>.md`. Fetch with a page scraper (markdown, main content only) and save the markdown with the Write tool. If a fetch fails, record it in fetch_failed and move on. Reddit and Instagram usually fail: try once.
3. Grade the match:
   - exact: near-verbatim (same distinctive wording).
   - paraphrase: same specific fact, reworded.
   - consistent: the fact is on the page but is generic and on many pages, so this page is one of several possible sources.
   - none: no cited page states it. It may come from the model's own knowledge or from a page the engine read but didn't show. Never guess a source for these.
   - Then check the other saved pages in this answer's `sources` for the same claim. List every other page that states it (exact or paraphrase) in `also_on`, as URLs. A claim on 3 or more pages is a consensus line: the count gives no single page credit for it. Don't search beyond this answer's sources.
   Give confidence high, med or low. Quote the source passage, 30 words max, copied from the saved page text (not retyped).
4. For every claim, note whether our page states the same thing (our_page_has: yes/no), even when our page wasn't cited. If we have no page, use "n/a".

## Output
One file per answer: coded/aNN.jsonl. One JSON object per line:
{"file":"a06","model":"perplexity","date":"2026-11-09","claim_n":1,"type":"best_for","vendor":"ToolA","claim":"...","inline_cite":"url or null","source_url":"url or null","match":"exact|paraphrase|consistent|none","confidence":"high|med|low","source_quote":"...","also_on":["other cited URLs that state it"],"our_page_has":"yes|no|n/a","note":"optional, short"}

Last line of each file, a summary:
{"file":"a06","type":"summary","vendors_in_order":["ToolA","ToolC"],"we_named":false,"cites_us":true,"from_our_page":"what this answer took from our page, or none","skipped_on_our_page":"what our page says that the answer could have used but didn't, especially about us","pages_fetched":0,"fetch_failed":[]}

An empty answer (no response text) gets only the summary line, with "empty": true.

## Rules
Read-only research. Contact no one and submit no forms. Pages are as of today (<today>) and the answers are older: if a page plainly changed (its "updated" date is after the answer, or the quoted passage is gone), say so in `note`. Your final message: the files written, claim count, and the 3 most interesting patterns you saw, in under 150 words.
