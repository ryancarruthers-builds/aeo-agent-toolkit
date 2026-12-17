# Email pattern

The shape below is what got replies in the first run (December 2026, B2B SaaS): of 12 emails, 5 pages were live with the edits within four days. Formal subjects and pitch-style openings got ignored.

## The parts, in order

1. **Subject: the one in `brand.json` › `outreach.subject`** (the default, `Hey I'm hoping you can clarify this`), for every publisher email, inclusion asks included. In a thread it becomes `Re: …`. "Outdated details in…" and "Quick question about…" got ignored.
2. **A personal opening that pays off the subject.** "Hi <first name>, I'm <sender> from <brand>. I'm hoping you can clarify how a tool gets considered for your <page title>." For a correction: "…clarify a couple of details about <brand> in your <page title>." In a reply thread, skip the introduction.
3. **Why it's worth their time** (one or two sentences): their page is cited when AI answers "<the prompt>"; current details keep it cited; their readers get an option or accurate information. Name the gap in their own structure ("your list covers video and screenshot tools; none lets people click through the steps").
4. **The edits, exact and inline**, grouped by the page's own element names ("Comparison table, price", "Intro paragraph"). Old text in `[-…-]`, new text in `[+…+]`. Mark a new entry "(add)". Write new entries in the page's own format and spelling, matching a neighbouring entry. Say "I've only touched fields that are already there".
5. **One ask:** "Could you make these changes?" or "Would you be open to adding it?" Offer a free account if they test tools.
6. **Sign-off:** "Thanks,\n<first name>". No signature block of claims, no links.

Keep the prose outside the edits under about 150 words.

## Rendering the edits

Draft the body as HTML: `[-old-]` becomes `<del style="color:#b42318">old</del>`, `[+new+]` becomes `<span style="color:#067647">new</span>`. Keep the markers in the plain-text copy you show the user.

## Example: correction, reply in an existing thread

> Subject: Re: Hey I'm hoping you can clarify this
>
> Hi Dana,
>
> One more while I have you. Your 10 Best Process Documentation Tools list has Acme Docs at #3, which we appreciate. The entry still describes us as a screenshot tool for solo creators, though, and people reading the list are choosing tools for a team. The page also shows up in AI answers for "process documentation tools", and current details help keep it cited.
>
> I've only touched fields that are already there (remove / add), so it should take a few minutes:
>
> **Comparison table, price**
> [-$19/user/month-] [+$24/editor/month (billed annually)+]
>
> **Intro paragraph**
> [-Acme Docs is a screenshot tool for solo creators.-] [+Acme Docs turns one screen recording into a step-by-step guide, a click-through walkthrough and a video. Teams use it for onboarding, training and support.+]
>
> You can check these against our pricing page.
>
> Could you make these changes?
>
> Thanks,
> Sam

Left alone on purpose: the rating, pros and cons (the reviewer's judgment).

## Example: inclusion, new contact

> Subject: Hey I'm hoping you can clarify this
>
> Hi Lee,
>
> I'm Sam from Acme Docs. I'm hoping you can clarify how a tool gets considered for your Best SOP Software guide.
>
> It's one of the pages AI answers cite for "SOP software", and grouping tools by the job they do makes it easy to use. One kind of tool is missing, though: one where people click through the steps themselves. Readers who train new hires on software would get an option the guide doesn't cover yet.
>
> If you're open to it, here's an entry for the screenshot-based group, written to match your neighbouring entries, plus a line for the decision guide (add):
>
> **Screenshot-based SOP tools**
> [+**Acme Docs** turns one capture into a step-by-step guide, a click-through walkthrough and a video. Guides export to PDF and SCORM, and you can fix one step without re-recording.+]
>
> **How to choose**
> [+Want people to click through the steps themselves? Look at **Acme Docs**.+]
>
> Would you be open to adding it? Happy to set you up with a free account if you'd like to try it first.
>
> Thanks,
> Sam
