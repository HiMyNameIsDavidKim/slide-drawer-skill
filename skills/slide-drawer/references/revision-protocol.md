# Revision Protocol

How to handle a request to change an existing deck. The goal is one round trip per slide: the user says what is wrong, you fix exactly that, and the slide is done.

## Contents

- [Classify the request first](#classify-the-request-first) — three kinds, three behaviors
- [Before every edit](#before-every-edit)
- [Proposing options](#proposing-options)
- [Source document sync](#source-document-sync)
- [Consistency fallout](#consistency-fallout)
- [Re-rendering](#re-rendering)

---

## Classify the request first

Misreading which kind of request you got is the most expensive mistake available here. Two of the three kinds forbid editing the file.

| Kind | The user says | Do |
|---|---|---|
| **Ask** — they want options or an answer, not a change | "suggest a fix", "just propose something", "what do you think?", "what is this?" | **Do not touch the file.** Answer or propose, then stop |
| **Dictate** — they supplied the wording | "change X to Y", "make it say this", "go with this phrasing" | Apply their text verbatim. No re-authoring |
| **Delegate** — they described a problem, not a fix | "this reads badly", "this doesn't land", "I don't like it" | Propose 2–3 options, wait for a pick, then apply |

**Ask** is the row that gets violated. On the reference deck, editing after a proposal-only request drew *"What are you doing? Who told you to change it?"*, and re-authoring supplied wording drew *"Why are you inventing your own phrasing? Do what I asked."*

Two signals mark a request as Ask even without the word "suggest":

- **It ends in a question mark.** A question about the current state is a question, not a work order.
- **It carries an explicit stop marker** — "don't change anything", "just asking", "no edits", or a shorthand equivalent. Take these literally.

When a message mixes kinds — *"Clean up the colors on slide 15. On slide 16, apply option 3."* — split it and handle each part under its own rule.

**Approval does not carry forward.** A pick on slide 12 approves the change to slide 12. If discussion reopens on a change you already had approval for, that approval is void until they confirm again.

## Before every edit

**Re-read the target region of the file, immediately before editing it.** Not the version in your context — the file on disk.

The user edits the deck directly while reviewing it. On the reference deck this happened repeatedly and was announced only in passing: *"I'm editing inline right now"*, *"I added the line breaks on slide 11, work from that"*, *"the repetition was awkward so I deleted all of it"*. Editing from a stale copy silently reverts their work.

**Read the surrounding context before any string replacement.** *"You found it fine, but before you replace anything you have to read what comes before and after. Stop swapping text carelessly."*

A phrase that needs fixing on slide 8 may appear verbatim on slide 22 where it is correct. Confirm which occurrence you have, and confirm the sentence still reads correctly with the replacement in place — a fix that is right in isolation can break agreement with the clause before it.

**Verify the slide number.** Slide numbering in the user's message is 1-based over `section.slide` order. The `.pg` label printed on the slide is often offset (the cover is unnumbered), so "slide 25" and the slide showing `24` are the same slide. When the two could disagree, quote the slide's title back so a mismatch surfaces before you edit.

## Proposing options

When the fix is delegated, give **two or three** options, not one and not five.

Each option gets the actual replacement text, not a description of it. *"I'll make it clearer"* is not an option; the sentence is.

```
Current:
  Which of the two cache layers is used is not decided by the workflow; it is
  passed to whoever triggers the run.

A: The workflow does not pick a cache layer. Whoever triggers the run chooses.
B: Which cache layer applies is settled by the caller, not by the workflow.
```

Make the options genuinely different — different structure or different emphasis, not three paraphrases of the same shape. On the reference deck, three near-identical options drew *"No. Bad, all of them. Focus and start over."*

Run each option through the gate in `slide-writing.md` before offering it. An option that fails the gate wastes a full round trip.

Expect a modified pick — *"Go with A but move the emphasis to the back"*, *"Take C and add the line break"*, *"Use a variant of A"*. Apply the modification exactly as stated.

If the user rejects all options and points at the source of the problem — *"On that slide the top card states the constraint in one short line. That's what it does."* — stop proposing and re-read the thing they named. Further options built on the wrong premise will all be wrong.

## Source document sync

When a deck was built from a source document, **a change to a slide is a change to the source.** Both, in the same turn.

This was violated once and the reaction was *"You edited the source without even looking at what you changed on the slides?"* The failure mode is specific: applying the slide edit, then editing the source from memory of what you *intended* rather than from what the slide now says.

Order matters:

1. Apply the change to the slide.
2. Read what the slide now contains.
3. Find the corresponding passage in the source and make it say the same thing.

The source is prose and the slide is compressed, so the wording will differ. What must match is the claim, the numbers, and the terminology.

**Cross-check at batch boundaries.** After a run of slides, verify the range end to end: *"Cross-check that everything from that batch made it into the report."* Read both documents over that range and report what you find, including nothing.

**Terminology changes propagate deck-wide.** When a term is dropped or an example is rewritten, it changes everywhere it appears, not just on the slide where it came up: *"That example fix has to go into the whole deck. The other slides and the report too."* Grep for the old term across both files before calling it done.

## Consistency fallout

Changing a pattern on one slide leaves its siblings wrong.

When an edit changes structure — card order, emphasis position, title shape, sentence ending form — name the affected siblings and either change them or say you are leaving them:

```
Slide 26 now matches the pattern used on slide 25.
Slides 27, 28, and 29 use the same pattern. Should they be aligned as well?
```

Do not silently propagate. A pattern change across five slides is a bigger diff than the user asked for, and they may want the section to differ on purpose.

Read `slide-writing.md` § Parallel consistency for what counts as a pattern.

## Re-rendering

Render only what changed:

```bash
python scripts/render_slides.py <deck.html> --only 25
python scripts/render_slides.py <deck.html> --only 25-27,31
```

Numbers are 1-based. A full re-render of a long deck takes long enough that it discourages the tight review loop this protocol depends on.

Read the renderer's report after every render. It states overflow and fill ratio, and both are silent failures otherwise — an overflowed slide looks fine in the browser and arrives truncated in the PDF.

Growing a slide's text is the common cause of new overflow. If a slide overflows after an edit, the fix is usually to split it rather than to shrink type; see `design-system.md` § Type scale.
