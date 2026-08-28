# Slide Writing

Read this before writing any slide text, and again before delivering.

The deck this skill was built from needed many rounds of user revision to reach final quality. The causes were counted. In descending order of how often each triggered a rewrite:

1. Conclusions kept but premises dropped — sentences that were correct and unfollowable
2. Line breaks in the wrong place — missing in wide blocks, forced into narrow cards
3. Titles: split by a period, drifting in ending form, or translated out of English
4. Inconsistency between sibling slides
5. Invented terminology
6. Source document left out of sync
7. Editing when only a proposal was asked for

**The first outweighs the rest combined.** Layout and color were a small minority. The problem was never correctness — it was whether a reader could take the sentence in on one pass.

The rules below are the patterns behind those counts. Each is a failure that actually recurred, not a style preference.

For anything specific to the language you are writing in — how it breaks lines, which constructions it makes too easy, what font stack it needs — read `language-notes.md` after this file.

## Contents

- [The gate](#the-gate) — run this on every sentence before moving on
- [Keep the premises](#keep-the-premises) — the most common way a first draft goes wrong
- [Nine patterns](#nine-patterns)
- [Titles](#titles) — the single most-rewritten line on any slide
- [Line breaks](#line-breaks)
- [Emphasis](#emphasis)
- [Terminology](#terminology)
- [Parallel consistency](#parallel-consistency)
- [When the user dictates wording](#when-the-user-dictates-wording)

---

## The gate

After writing each sentence, ask four questions. This costs seconds and prevents the single largest category of rework.

1. **Does someone seeing this for the first time understand it on one read?** Not "is it correct" — correct and unreadable is the exact failure mode. If you have to re-read your own sentence to parse it, it fails.
2. **Do the subject and the verb sit close together?** Slide text tends to pile qualification in front of the thing being qualified. A sentence whose verb arrives after thirty syllables of setup reads as a list of fragments.
3. **Is every word here also in the source document?** Vocabulary you coined while summarizing is a recurring rework category and the hardest to notice. See [Terminology](#terminology).
4. **Does the emphasis land at the end?** The reader's eye stops on the last strong phrase. Emphasis in the middle means the sentence ends on something you did not want remembered.

A sentence that fails any of these gets rewritten before you write the next one. Batching the fixes does not work — by then the surrounding sentences have been built to match the broken one.

## Keep the premises

**A slide is not a shortened version of the source. It is the same reasoning laid out to be read once.**

Writing a deck from a document feels like summarizing, so the draft keeps the conclusions and drops the reasoning that led to them. Those dropped steps are exactly what the reader needed. This was measured: on the reference deck, revisions that *lengthened* a passage outnumbered revisions that shortened one by more than two to one, and nearly all of them were putting back a premise the draft had cut.

A source passage carried five facts:

```
① the build cache is keyed on a hash of the lockfile
② so an unchanged dependency tree reuses the previous build
③ the hash is taken over the file's raw bytes, line endings included
④ CI checks the repository out with different line endings than developer machines
⑤ so the key was changed to a hash of the resolved dependency list
```

The draft kept ③ and ⑤:

```
✗ the cache key hashed raw bytes, so CI never hit.
  → replaced with a hash of the resolved list.
```

Correct, and unreadable to anyone who did not already know what the tool does. The final version carried all five:

```
✓ The build cache reuses a previous build when the dependency tree has not changed,
  and it decides that by hashing the lockfile. The hash covers the file's raw bytes,
  line endings included — and CI checks the repository out with different line endings
  than a developer machine, so the key never matched.
  → The key now hashes the resolved dependency list instead.
```

Roughly two and a half times the length, and the first version people could follow.

**What counts as a premise, and must survive:**

- **Where a constant came from.** `900s` alone is an arbitrary number; `900s, the runner's hard timeout` is a reason. A formula carrying an unexplained factor (`× 1024`) is the same failure.
- **What a named thing is.** A tool, technique, or metric named but not explained is a hole the reader cannot fill.
- **What the abstraction refers to concretely.** `made the step hermetic` means `stopped it reading anything outside the workspace` — write the second one.
- **The alternative that was rejected, when the sentence is a decision.** A decision without its alternative reads as arbitrary.

**Do not solve a long slide by cutting these.** The lever is slide count, not sentence length — see `SKILL.md` § Step 3. Where a premise physically goes on the slide is a layout question with a specific answer: `design-system.md` § Where premises go.

## Nine patterns

### 1. Do not compress a claim into a noun phrase

A claim packed into a single noun phrase is grammatical and unreadable. The reader has to unpack which part is the subject, which is the action, and which is the result.

```
✗ A workflow that cut build times by validating the cache strategy against measurements
```

Three actions — choosing the strategy, measuring it, rebuilding the workflow — crushed into one noun. This was a deck title, and the reaction to it was that the sentence could not be parsed at all.

```
✓ Build times fell by half once the cache key was rebuilt around the resolved dependency list.
```

Concrete input, concrete action, concrete output. Unfold the noun phrase into a verb.

### 2. State the conclusion, then the evidence

```
✗ Timing the runner pool at four workers and at eight showed that queue time and
  test flakiness move in exactly opposite directions. This is the quantitative
  basis for the pool size that was chosen.
```

The reader holds a method and a result in mind before learning what they were for. A slide is read in one pass and cannot be re-read at the reader's pace.

```
✓ The pool runs six workers. The basis is measurement.
  Timing four and eight separately showed queue time and flakiness moving in
  opposite directions — either extreme gave up more than it bought.
```

Decision first, then why.

### 3. Replace negation with a comparison

```
✗ The absolute build time was not the goal. Rather than defending the current
  number, this deck presents the decomposition of where the minutes go.
```

Two negations make the reader work out what *is* being claimed by inverting what is not.

```
✓ The total build time matters, but what mattered more was finding which stage
  owns each minute and leaving a path to cut it.
```

`A matters, but B mattered more` states both terms positively and ranks them. The reader gets the ranking without doing the inversion.

### 4. Drop metaphors and compressed abstractions

```
✗ Rather than defending the number, the delays were carved into four buckets and
  each was handed a remedy.
```

`defending`, `carved`, `handed a remedy` are all figurative. Each costs a small translation step, and they compound across a slide.

```
✓ Instead of arguing about the total, we identified which stage each delay came
  from and wrote a fix for each one.
```

Plainer and longer beats compressed and figurative. Slides are read once.

### 5. Replace abstract principles with the concrete fact

```
✗ A four-stage workflow. Each stage carries exactly one responsibility.
```

"Each stage carries one responsibility" is a design principle, not information about *this* workflow. The reader learns nothing they can check.

```
✓ A four-stage workflow. Only Build reaches the network, and it pulls from two
  places: the package registry and the image registry.
```

Countable facts, verifiable against the diagram beside them.

### 6. Attach numbers inside the sentence as evidence

A number sitting on its own line below a claim reads as decoration. One revision on the reference deck was exactly this — a whole-deck figure had been dropped as a loose line of prose under the table it belonged to.

```
✗ Steps depending on a specific runner image: 0
✓ Not one step depends on a specific runner image.
```

The scope and the number belong in the same clause. A number without its scope means nothing.

### 7. No first-person plural

```
✗ The cache key we designed feeds the invalidation check directly.
✓ The cache key feeds the invalidation check directly.
```

In a report deck the author is implied. Naming them adds length and a faintly defensive tone.

### 8. Do not force a colon in body prose

Colons get inserted into body sentences to make them look structured. When the two halves are not actually label-and-value, use a period.

```
✗ The cache key was chosen: from the resolved dependency list
✓ The cache key was chosen from the resolved dependency list.
```

**This rule is about body prose only.** Titles are the opposite case — a colon there is the normal, correct form. Read [Titles](#titles) before writing one. Applying this pattern to titles is a measured failure: on one deck built from this skill, 0 of 52 titles used a colon and 35 of them were instead split into two fragments with a period, which was the first thing the reviewer objected to.

### 9. Make examples something a person would actually say

Abstract category labels are invisible. On the reference deck three question types were listed as `duration lookup · cache behaviour · stage ranking`, and were replaced with the questions themselves:

```
✓ Why did this build take twelve minutes when yesterday's took four?
  If I add one test file, does the cache still hit?
  Which stage is slowest on a cold cache?
```

Keep the abstract labels when they carry structure, but show at least one real utterance. The concrete version is what makes the abstraction land.

## Titles

A title is read before anything else on the slide and gets rewritten more often than any other single line. Two measured decks built from the same source disagreed on titles more than on any other axis, so the shape is prescribed here rather than left to judgement.

### Four formats

A title takes one of four shapes. Which one is not a matter of taste — it follows from whether the slide argues something, and if so whether the argument splits into a topic and a finding.

**Noun phrase** — the slide presents material rather than arguing. Emphasis optional, and often there is nothing to emphasize.

```html
<div class="ttl">Contents</div>
<div class="ttl">System overview</div>
<div class="ttl">Latency by endpoint</div>
<div class="ttl">Three decisions</div>
<div class="ttl">The <em>four</em> failures this run hit</div>
```

A title that counts things emphasizes the count and stops there. Do not append a colon and list the items — the cards below are the list.

**A conventional label is the whole title.** A contents page is titled *Contents*, a closing slide *Summary*, in the deck's own language. Do not invent a phrase to fill the line — an observed run titled its contents page *Six items*, which names nothing the reader did not already see. If the slide has a conventional name, that name is the title.

**Topic and finding** — the slide has something new to say, and it splits. Left of the colon is the subject; right of it is what this slide found, carrying the `<em>`.

```html
<div class="ttl">Retry policy: <em>fixed intervals doubled the failure rate</em></div>
<div class="ttl">Cache hit rate: <em>84% at p50, 11% at p99</em></div>
<div class="ttl">Index design: <em>the access pattern decided it</em></div>
```

The test is to read the right side alone. If it states that something is some way, the colon is right. If it reads as a list of names or as a preview of the cards below, the colon is wrong and the title is a noun phrase.

```
✗ Three decisions: request scope, cache layer, retry budget
✓ Three decisions
```

**Statement** — the slide argues something that will not split. One sentence, no colon.

```html
<div class="ttl">The cache key and the invalidation check <em>had to change together</em></div>
<div class="ttl">Two of the four stages <em>cannot run in parallel</em></div>
<div class="ttl">A cache miss and a cache skip <em>are not the same event</em></div>
```

**Numbered** — siblings share a running number. Only inside an enumerated run; without the number this is just the topic-and-finding form.

```html
<div class="ttl">① Symptom: <em>what the team actually reported</em></div>
<div class="ttl">② Cause: <em>where the minutes were going</em></div>
<div class="ttl">③ Fix: <em>what changed, and what it cost</em></div>
<div class="ttl">Stages in detail: ① Checkout · ② Build · ③ Test</div>
```

### Choosing

Does the slide argue something?

- No, it presents material → **noun phrase**
- Yes, and topic and finding can be stated separately → **topic and finding**
- Yes, but splitting it reads badly → **statement**
- Siblings share a running number → **numbered**

**All four appear in a healthy deck.** If one format covers most of the titles, the same frame has been forced onto slides of different kinds — and the observed failure is specifically the topic-and-finding form spreading onto slides that only present material, because a short title feels unfinished. It is not. A slide showing a table needs no finding in its title; the table is the finding.

### The cover

The cover is the first thing anyone reads, so nothing has been explained yet. Three things follow.

**Read the title by itself. Can you tell what the deck is about?** If not, it is not finished.

```
✗ Stage three is where the time goes
```

**The title is about the whole deck, not one slide.** To check: move it onto a body slide. If it fits there, it belongs there.

```
✗ The lockfile was never the right cache key
```

**No contrasts.** `A, not B` needs the reader to already believe B, and on the cover they believe nothing yet. The same goes for any term the deck defines later.

```
✗ Not the lockfile, but the resolved list
✓ Cutting CI from twelve minutes to five
```

#### The subtitle and the meta row

The title does not have to carry everything. Around it sit an eyebrow, a subtitle, and a row of key/value pairs.

**The eyebrow says what the title does not** — whose document this is, what kind, from when. If it restates the title in shorter words, delete it; two lines saying one thing waste the first line of the deck.

**The subtitle takes what the reader needs before opening the deck.** **The meta row takes facts they can check without reading it** — not claims.

**What belongs in either one changes with the deck.** Who reads it, and what they are deciding, is what settles it:

```html
<!-- internal review — colleagues, who want the result and the scope -->
<div class="eyebrow">Platform · Q3</div>
<h1>Cutting CI from twelve minutes to five</h1>
<div class="sub"><strong>Every team waits on this before a deploy.</strong><br>
  Four stages re-timed; the fix turned out to be in the cache key.</div>
<div class="meta">Scope · 12 repos | Window · 6 weeks | Result · p50 4m 40s</div>
```

```html
<!-- external proposal — a client, who wants the offer and the price -->
<div class="eyebrow">Acme Corp · proposal</div>
<h1>Why your builds cost more than your servers</h1>
<div class="sub"><strong>Prepared for the Acme platform team.</strong><br>
  What two weeks of build logs showed, and what we propose to do about it.</div>
<div class="meta">Engagement · discovery + 8-week pilot | Team · 3 engineers | Submitted · 2026-03-14</div>
```

The meta row goes from `Scope · Window · Result` to `Engagement · Team · Submitted`. Neither is a default. Decide who reads the deck, then write what that person checks first.

### Never split a title with a period

```
✗ Cache key. <em>Hashing raw bytes meant CI never hit</em>
✗ ② Build · ③ Test. <em>Compiling and running were split apart</em>
✓ Cache key: <em>hashing raw bytes meant CI never hit</em>
✓ ② Build · ③ Test: <em>compiling and running were split apart</em>
```

A period ends a sentence, so the reader parses the title as two sentences that happen to share a line. The colon says "topic, then claim," which is what a title is. This is the single most common title defect and it comes from over-applying [pattern 8](#8-do-not-force-a-colon-in-body-prose).

### Keep it short

The title is not the slide's argument — the cards are. Around 25 characters of Korean, or 6–8 words of English, is the working band; the reference deck averaged 23 characters and the failing one averaged 27.

Number prefixes eat that budget. Keep them to a bare marker outside the `<em>` — `① Symptom:`, not `Delay 3. Cold cache on the test stage.` If a title needs a stage number *and* an item number *and* a claim, the slide is carrying two slides' worth of content.

### The emphasized fragment goes last

Wrap it in `<em>`, and keep it on the same side of the colon across a whole section. On the reference deck two adjacent slides put the `<em>` on opposite sides and the inconsistency was noticed immediately.

### Hold one sentence style across every title

Titles drift in ending form more easily than body text does, because each one is written alone and looks fine alone. Decide the ending form once — a noun phrase, or a full predicate in the deck's standard politeness level — and hold it for all of them. `language-notes.md` gives the exact forms per language; for Korean this is not optional, since the language marks the register in the ending itself.

## Line breaks

More revisions asked for a line break than for any change other than wording itself. Treat spacing as content, not styling.

**The rule depends on how wide the card is.** A break helps when a sentence ends near the right edge anyway; it hurts when the sentence was already going to wrap.

### Full-width blocks — break between sentences

Accent cards, bottom conclusion cards, `.lead` paragraphs, section divider descriptions, and anything spanning the frame:

```html
<p class="lead">One card carries one claim. Two sentences or more, break the line.<br>
The second sentence carries the evidence or the consequence of the first.</p>
```

Use `<br>` for a tight pair, or a second `<p style="margin-top:18px">` when the second sentence is a distinct move — a caveat, a consequence, a number.

**Section divider descriptions always break.** Two lines, one idea each.

**A parenthetical that closes a thought gets a break after it.** Otherwise the next sentence reads as still inside the parenthesis.

**Bottom cards on dense slides break.** They carry the slide's conclusion and get read last, often quickly. A wall of text there gets skipped.

### Grid cards — do not break, shorten instead

Cards inside `grid3`, `grid4`, or a narrow `grid2` column are roughly a third of the frame wide, so a single sentence already occupies two or three lines. Adding `<br>` after it leaves a two- or three-word orphan line, and the card reads as fragments:

```html
✗ <p>The cache key is built from the resolved dependency list.<br>
  Rather than hashing the lockfile's bytes, it hashes what the resolver actually produced.</p>
```
```
   renders as:   The cache key is built from the
                 resolved dependency list.
                 Rather than hashing the lockfile's
                 bytes, it hashes what the resolver
                 actually produced.
```

The first sentence wrapped on its own and then broke again — two ragged endings in a five-line card.

```html
✓ <p>The cache key is built from the resolved dependency list.
  Rather than hashing the lockfile's bytes, <strong>it hashes what the resolver actually produced</strong>.</p>
```

Let the sentences run together with an ordinary space and let the column wrap them. Separation comes from `<strong>`, not from a break.

If a grid card genuinely needs visual separation, the content is too long for the width. Cut to two sentences of roughly 40 characters each, or move the card to a full-width row.

### When in doubt

Break in a full-width block. Shorten in a grid card. No revision ever asked for a break to be removed from a wide block, and none ever asked for one to be added to a narrow one.

## Emphasis

**Emphasis goes at the end of the sentence.** The reader's eye stops on the last bold phrase, so that phrase should be the takeaway.

```
✗ <strong>Measurement settled the pool size.</strong> Four and eight workers were timed separately.
✓ Timing four and eight workers separately showed queue time and flakiness moving in <b class="hl">opposite directions</b>.
```

**Three tools, three jobs.**

- `<strong>` — raises to `--ink`. For the load-bearing clause. Most emphasis is this.
- `<b class="hl">` — `--s1` blue. For the single phrase the slide exists to deliver. One per card.
- `<b class="hc">` — `--critical` red. For a failure or a hard constraint. Red is what makes a constraint read as a constraint rather than as another fact.

**Slide titles put the emphasized fragment last**, in `<em>`. See [Titles](#titles) for the form the rest of the title takes.

**Inside a grid card, emphasis is what separates the sentences** — a card whose two sentences both run plain reads as one undifferentiated block, and it is the narrow cards where that matters most, since a `<br>` is not available there. Two or three `<strong>` runs per card is normal; a single highlighted phrase and nothing else leaves the rest flat.

## Terminology

**Never introduce a term the source document does not use.** Coined vocabulary drew repeated objections, and each time the question was whether the term was appropriate for this project at all.

The terms removed from the reference deck shared one shape: each was a *shorter*, more technical-sounding word that felt more precise while writing and was less precise when read. A term borrowed from a formal discipline the project never otherwise touched. A vague noun that could have named the output of any stage. A word of art standing where the plain word would do.

If a term appears in the deck but not in the source, either it is wrong or the source needs it too. Check which.

**Collect the vocabulary while reading the source, before writing any slide.** Note the words the document uses for its own entities, metrics, stages, and artifacts. That short list is the deck's vocabulary; write from it. When a slide needs a word the list does not have, go back to the source and find how it names that idea rather than coining something.

Doing this first is the cheap moment. A term settled after fifty slides exist has to be chased through every slide and through the source document as well — on the reference deck, dropping one term meant a deck-wide grep across both files.

**When a technical term must stay, keep its original form.** Identifiers, tool names, and API names are not translated or reformatted: `npm`, `kubectl`, `curl`, `--dry-run`. A translated identifier cannot be matched against the code or the source data. This also means table headers are never uppercased — see `design-system.md`.

**A domain term that reads worse in translation stays in its original language.** This is the mirror of the rule above and it cost several rounds to learn: a metric or a term of art translated into the deck's prose language can come out either unidiomatic or ambiguous, and when it does, the original word is the clearer one. Transliterating into the local script does not help — it reads as neither language. `language-notes.md` has the observed cases.

## Parallel consistency

Cards in the same grid, and slides playing the same role in a section, must share a sentence pattern. This was the third most common cause of rework.

Check three things across siblings:

- **Ending form.** If one card ends in a noun, all end in a noun. If one ends in a full predicate, all do.
- **Role of each position.** If the top card on one slide is a one-line statement of a constraint, the top card on its sibling is also one line — not a two-sentence explanation. When this drifted, the fix was always to re-read the sibling and match it rather than to invent a new shape.
- **Emphasis position.** Same side of the title, same number of highlighted phrases per card.

When you change the pattern on one slide, list its siblings and change them too, or say explicitly that you are leaving them. A pattern change on one slide of a set of five is a bug in the other four.

## When the user dictates wording

This deserves its own rule because violating it produced the sharpest reactions in the entire history.

**If the user supplies the replacement text, use it verbatim.** Fix spacing and grammatical particles if needed; do not improve the phrasing, do not merge it with your own version, do not apply "the spirit of" it.

**If the user describes a direction rather than text** — "make it read as a distinction between these two" — write to that direction and nothing beyond it. Do not also rewrite the neighboring sentence you happened to dislike.

For the full protocol on which requests permit editing at all, read `revision-protocol.md`. The short version: a request to *propose* a fix does not authorize touching the file.
