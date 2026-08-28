# Design System

The frame, palette, type scale, and component set for a slide deck. Every value here was measured on a real deck, not chosen from taste. `assets/template.html` is the runnable form of this document — start from it rather than writing CSS from scratch.

## Contents

- [Frame](#frame) — canvas size, padding, vertical rhythm
- [Palette](#palette) — the eleven tokens and what each is for
- [Type scale](#type-scale) — sizes by role
- [Slide types](#slide-types) — cover, section divider, standard body
- [Where premises go](#where-premises-go) — background up top, claims in the cards
- [Components](#components) — which one the content calls for, then each in turn
- [Mark specs](#mark-specs) — bars, KPI tiles, tags
- [Text handling](#text-handling) — the parts that depend on language
- [What not to do](#what-not-to-do)

---

## Frame

```css
.slide { width: 1920px; height: 1080px; padding: 60px 84px 56px;
         overflow: hidden; display: flex; flex-direction: column; }
```

`1920×1080` captured at `device_scale_factor=2` gives a 3840×2160 PNG, which is what the overflow and fill-ratio check reads. The same canvas prints to PowerPoint's standard 16:9 page: 1920px is 20in at 96dpi, so `template.html` zooms two-thirds under `@media print` to land 13.333 × 7.5in. Change the canvas and both of those stop lining up.

`overflow: hidden` is deliberate. Content that exceeds the frame must be *found*, not scrolled — `render_slides.py` reports it by measuring `scrollHeight`. A slide that scrolls looks fine in a browser and arrives truncated in the PDF.

Three bands stack vertically: header (`flex: 0 0 auto`), body (`flex: 1 1 auto`), and nothing else. The body centers its children vertically:

```css
.body { flex: 1 1 auto; min-height: 0; display: flex; flex-direction: column;
        justify-content: center; gap: 28px; }
```

Center, not top. This was tested both ways across a full deck. Top alignment pools every bit of slack into one block at the bottom of the frame, which reads as an unfinished slide; centering splits the same slack above and below, where it reads as margin. Cards keep their natural height either way, so a sparse slide never gets hollow card interiors.

Slides run 60–100% full and that is fine. `render_slides.py` flags anything under 60% as a candidate for more content — cover and section slides are exempt, since wide margins are the point there.

## Palette

Eleven tokens. Each has one job; using `--critical` as an accent or `--s2` for a warning breaks the reader's ability to infer meaning from color.

| Token | Value | Use for |
|---|---|---|
| `--surface` | `#1a1a19` | the slide face |
| `--plane` | `#0d0d0d` | page behind the slides |
| `--ink` | `#ffffff` | primary text, `<strong>` |
| `--ink2` | `#c3c2b7` | body copy — this is the default, not `--ink` |
| `--muted` | `#898781` | captions, table headers, axis labels |
| `--s1` | `#3987e5` | primary accent, series 1 |
| `--s2` | `#d95926` | series 2 |
| `--s3` | `#199e70` | series 3 |
| `--good` | `#0ca30c` | pass states |
| `--warn` | `#fab219` | caveats, `.warnbox` |
| `--critical` | `#d03b3b` | **failure values only** |
| `--grid` | `#2c2c2a` | bar tracks, table rules |
| `--line` | `#383835` | baselines under table headers |

Body copy is `--ink2`, not `--ink`. Full white for everything flattens the hierarchy and leaves `<strong>` with no room to stand out.

Cap emphasis colors at three per slide. Beyond that the reader stops reading color as meaning and starts reading it as decoration.

The face carries two radial gradients that lift the top-right and bottom-left corners. They are ambient, not content — never place a gradient behind text you need read.

## Type scale

Three levels of hierarchy per slide, no more. A fourth level does not read as a level; it reads as inconsistency.

| Role | Size | Class |
|---|---|---|
| Cover headline | 92 | `.cover h1` |
| Section number | 150 | `.sec .sn` |
| Section title | 66 | `.sec .st` |
| Slide title | 46 | `.ttl` |
| KPI value | 78 | `.kpi .v` |
| Lead paragraph | 29 | `p.lead` |
| Body | 26 | `p`, `li` |
| Card heading | 25 | `.ch` |
| Table cell | 25 | `td` |
| Table header | 21 | `th` |
| Caption / note | 21–22 | `.note`, `.kpi .s` |

Do not shrink body text below 26px to fit more content. A deck that needs more room needs more slides — that is the honest trade, and it was the explicit conclusion on the reference deck: covering the material in full while staying readable at 1080p leaves no other lever.

There is no target slide count to hit. The test is per slide: everything this slide has to say fits, and a first-time reader can follow it. A slide that fails becomes two, however many times that happens.

## Slide types

Three, and only three.

**Cover** (`.slide.cover`) — one per deck. Eyebrow, headline, two-line subtitle, then a metadata row of 3–4 key/value pairs separated by a top border.

**Section divider** (`.slide.sec`) — one per section. Oversized translucent number, title, and a two-line description of what the section answers. These exist to let a reader re-orient, so keep them sparse.

**Standard body** (`.slide`) — everything else, and about 85% of a real deck. Header (`kick` + `ttl` + page number) over a body of cards.

The header's `kick` is the section label and the `ttl` is the claim. Put the emphasized fragment of the title at the *end*, wrapped in `<em>` — the reader's eye lands last on what it should remember.

At 46px the `ttl` holds about 25 characters of Korean or 6–8 English words on one line before it wraps, and a wrapped title pushes the body band down on every slide that has one. Number prefixes come out of that budget, so keep them to a bare marker. `slide-writing.md` § Titles has the four formats and why a period between fragments is not one of them.

## Where premises go

`slide-writing.md` § Keep the premises says the background a claim rests on must survive into the deck. This is where it goes on the slide.

**Background and premises go in one full-width block at the top. The cards below carry one claim each.**

```
┌────────────────────────────────────────────────────────────┐
│  .card.accent — the setup, in two or three sentences.      │   premises, once
│  Why this problem, what was assumed, what the terms mean.  │
└────────────────────────────────────────────────────────────┘
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│ ● claim one  │  │ ● claim two  │  │ ● claim three│             one claim each
└──────────────┘  └──────────────┘  └──────────────┘
```

Repeating the setup inside each narrow card is what breaks the layout. A `grid3` column takes roughly a third of the frame, so a card holding both its premise and its claim runs four or five lines and the sentences fragment across them. The premise is also the same in all three cards, so writing it three times costs three times the space to say one thing once.

This is why `slide-writing.md` § Line breaks forbids `<br>` inside grid cards and asks for short sentences there — not because grid cards deserve less content, but because their content is supposed to be one claim, with the shared background already stated above them.

When a slide has no top block and its cards each need setup, the slide is two slides: the setup and the claims.

**This is not the skeleton of every slide.** A slide that is one table needs no top block — the header row already declares the axis, and a summary card above it says the same thing twice. Some of the densest slides on the reference deck were a single table and nothing else.

The top block earns its place when the cards below it share a background. When the items are independent, or already lined up as rows of a table, leave it out.

### In a table, a premise is a column

There is a third place a premise can go, and missing it costs the table.

Each item needs its background, so each item's text grows to two or three sentences. Long text does not fit a table cell, so the items become cards — and a set of rows that should have been one table turns into three slides of cards. This is `slide-writing.md` § Keep the premises pushing against the table, and the way out is not to drop the premise.

**Split the text into two columns instead: what it is, and why it is needed.** The premise goes in the first, the claim in the second, and each cell is back to one or two sentences.

```
✗  four cards, each: ● Name — what it is, why it is needed, what breaks without it

✓  | Name | What it is | Why it is needed |
   |------|------------|------------------|
```

Do not abandon a table because the items need explaining. Ask which part of the explanation is the same question answered for every item — that part is a column.

### When a slide overflows

The renderer reports overflow. Fix it in this order:

1. **Cut the qualifiers.** Parentheticals, secondary figures, method notes, hedges. The claim stays untouched. `Build 11m 40s · queue 2m 10s · test 6m 05s · mean of 5 runs, σ 22s` became `Build 11m 40s` — the number the slide was about survived and everything decorating it went.
2. **Move a card to another slide.** Whole card, not a trimmed one.
3. **Split the slide.**

Never shrink the type, and never cut a premise to make room — cutting premises is the failure `slide-writing.md` opens with. Step 1 handles most cases; on the reference deck it was the most common fix by a wide margin.

## Components

### Choosing one

**Table or cards — put the items side by side and it shows.**

If the same kind of thing sits in the same position in every item, that position is a column. When each item makes you write *what it is called / what it is / why it is needed* again, those three are the columns and the items are the rows. As a table the axis is named once and the reader compares down a column.

If the items say different kinds of things, they are cards. One ends at a number, the next needs background, the third needs a counterexample — there is no shared axis, and forcing columns leaves most cells empty.

**Signs that something belonging in a table was written as cards**

- The card headings share a grammar even when the words differ — every one is `name: a sentence about it`, or every one is `name · what it is`. That shared shape is the column split, already written out
- Every card opens with the same words — *"X is …, because …"* repeating down the row
- The name of the axis gets restated inside each item's prose
- Only three or four fit on a slide, so one kind of content spreads across several slides

**Signs that something belonging in cards was forced into a table**

- One cell becomes a paragraph and its row runs several times the height of the others
- Some cells are blank and it is not clear what would go in them
- The phrase worth emphasizing sits in a different column on every row

When it is not obvious, sketch the table first. If the columns do not fill, that is the answer.

This is measured, not stylistic. Two decks built from the same source: the one that used a table 23 times ran 50 slides, the one that used it 13 times ran 59. Slide count rose 18% while content per slide fell 14% — the same material, spread thinner over more pages.

| Shape of the content | Component |
|---|---|
| Items repeating a shared axis | `table` |
| Items whose logic differs | `card` × N |
| A contrast between two or three | `grid2` / `grid3` |
| Ordered stages | `flow`, `rows` |
| Sizes compared across items | `bars` |
| The figures the slide turns on | `kpis` |

`kpis` and `bars` both carry numbers and answer different questions. A figure that matters on its own — the one number the slide exists to state — is a KPI tile. Figures that mean something next to each other, where the point is which is larger and by how much, are bars. Putting a comparison in a table instead makes the reader do the subtraction.

The sections below are ordered by how often each gets used.

### card — the workhorse

The workhorse. **One card carries one claim**, in two or three sentences.

**The heading carries the claim. The body carries the evidence for it.** A heading that names the topic instead — "Where domain knowledge was needed" — forces the reader to read the body to find out what is being said about that topic. Skimming a slide means reading its headings, and headings that are topic labels leave a skimmer with a table of contents instead of an argument.

```html
<div class="card">
  <div class="ch"><span class="dot"></span>The claim, as a sentence</div>
  <p>What supports it, with the number inline.</p>
</div>
```

When a draft card opens with its point in the first body sentence, move that sentence up into the heading and leave the rest:

```
✗  ● Where the cache key mattered
   The lockfile does not say what the resolver produced. The key had to be built
   from the resolved list, and the same rule was applied to both the save step and
   the restore step. The restore step was verified by replaying last week's builds.

✓  ● Resolved by keying on the resolved dependency list
   The same rule was applied to both the save step and the restore step. The
   restore step was verified by replaying last week's builds.
```

Nothing was deleted — the claim moved to where a skimmer sees it. This promotion was one of the most frequent edits on the reference deck.

**A card body is prose or it is label-and-value rows. Not both.** Bullets stacked above a paragraph is the usual mixture, and it breaks the reading rhythm twice — once entering the list and once leaving it.

**The moment a value attaches to a label, it is a table.** Two facts each carrying a number are not a list of sentences; they are rows whose values line up in a column, and that alignment is what makes them comparable. Use the header-less `<tbody>` form shown under [table](#table). Reserve `<ul>` for enumeration with nothing attached — names, options, steps without figures.

Variants: `.card.accent` for the slide's main assertion, blue-tinted; `.card.warnbox` for caveats and limitations, amber-tinted. Keep caveats in a `warnbox` rather than mixed into body cards — mixing an assertion and its reservation in one block blurs both.

The `.ch` dot cycles `--s1` → `.o` (`--s2`) → `.a` (`--s3`) across sibling cards, which reads as "these are parallel items."

### table

Two jobs: a table can fill the slide, and it can sit inside a card to line up label-and-value pairs. No vertical rules, `--grid` horizontal rules only. Right-align numbers with `.n` and center-align verdicts with `.c`; both get `font-variant-numeric: tabular-nums` so digits line up in a column.

**Inside a card, drop the header row.** The card heading already names what the rows are, so a `<tbody>` alone is the whole table:

```html
<div class="card">
  <div class="ch"><span class="dot o"></span>What the retry budget bought</div>
  <table style="font-size:24px"><tbody>
    <tr><td>Checkout API</td><td class="c"><strong>3 attempts</strong></td></tr>
    <tr><td>Search API</td><td class="c"><strong>1 attempt</strong></td></tr>
    <tr><td>Added at p99</td><td class="c"><b class="hc">+240ms</b></td></tr>
  </tbody></table>
</div>
```

This is what makes the values form a column. The same three lines written as prose or bullets read as a list of unrelated facts.

Never uppercase table headers. Lowercase tool names like `npm` and `curl` become `NPM` and `CURL`, which read as different tokens than the ones in the source data.

Wrap cells that must not break mid-token in `.nw` — document names, number-plus-unit pairs.

### grid2 / grid3 / rows

`grid2` for two parallel items, `grid2.w` (1.35fr 1fr) when the left side carries more, `grid2.n` for the reverse. `grid3` for three. `rows` for a vertical stack with consistent gaps.

Parallel slots demand parallel sentences. If one card ends in a noun, all of them end in a noun. Inconsistency between sibling slides is one of the most common revision triggers.

A `grid3` column is about a third of the frame, so one sentence already wraps to two or three lines there. Do not put `<br>` between sentences inside these cards — keep each card to two sentences of roughly 40 characters and let the column wrap them. `slide-writing.md` § Line breaks shows what the break does to a narrow card.

### bars

For comparing a handful of values, especially two series across the same items. See [Mark specs](#mark-specs).

### kpis

Three tiles, each a label / value / sub-caption. Use for the two or three numbers the deck is actually about. A grid of six KPI tiles is a table that lost its headers.

### pre

Directory trees and short code. `<b>` for the highlighted path, `<i>` for the trailing comment. `white-space: pre` with `overflow: hidden` — the frame check catches anything too wide.

### flow

A horizontal pipeline of steps sharing borders. `.step.api` tints the steps that call something external. Use once, for the architecture overview.

### tag / note / quote

`.tag` for inline verdicts in table cells (`.best`, `.bad`, `.na`). `.note` for a muted line under a block. `.quote` for a cited passage with a left rule.

## Mark specs

**Bars.** 20px thick. Round only the data end (`border-radius: 0 4px 4px 0`) so the axis edge stays a hard line. Track is `--grid`, fill is a series color.

A two-series pair stacks in a `.bpair` with a 2px gap — close enough to read as one item, separated enough to read as two measurements.

A zero value still needs a visible mark: `.btrack > i.z` gives it `--critical` and `min-width: 3px`. A bar of literally zero width reads as "not measured" rather than "measured zero," and that distinction usually matters.

Label bars directly *and* provide a legend when there are two series. Redundant labeling costs nothing at this size.

**KPI tiles.** Value at 78px, label at 22px above, caption at 21px below. `.kpi.blue` tints the value `--s1` — use it on the one KPI that carries the slide.

**Tags.** Pill-shaped, 20px, semantic color from the palette. `.best` blue, `.bad` red, `.na` muted.

## Text handling

Three properties depend on the deck's language rather than on this design system. Set them per deck.

| Property | What it depends on |
|---|---|
| `word-break` / `overflow-wrap` | Whether the script breaks at word boundaries or at characters |
| `text-wrap: balance` on headings | Safe for some scripts, harmful where it fights an explicit break rule |
| Font stack and `lang` | Which scripts appear, and which one carries the identifiers |

`language-notes.md` gives the exact values per language and the failures each one prevents. Getting these wrong produces breaks in the middle of words and mismatched glyph weights inside a single sentence — both are visible at 26px and neither shows up until the deck is rendered.

Two rules here are not language-dependent and are worth stating once:

**Never uppercase for emphasis.** `text-transform: uppercase` destroys lowercase proper nouns — `npm` and `curl` become `NPM` and `CURL`, which read as different tokens than the ones in the source data. Table headers stay as written. The `.kick` eyebrow is the single intentional exception and it carries no data.

**Use `.nw` on runs that must not break** — document names, value-plus-unit pairs, anything where a break inside changes what the reader sees.

**A code or data literal must not wrap.** When it does, the indentation of the second line invents structure the original does not have. The observed failure was a list literal breaking mid-element and the remainder landing indented under it, which reads as nesting:

```
✗  ['build', 'restore-cache, compile,
           bundle', '11m40s']
```

In order: **wrap it in parentheses and inline it into the sentence before it**, which is what the reference deck settled on; failing that, put `.nw` on it; failing that, shorten the value itself. Never shrink the font and never leave it to automatic wrapping.

```
✓  The step log already holds the row exactly. (['build', 'restore-cache, compile, bundle', '11m40s'])
```

For how sentences should be built, where emphasis goes, and when to break a line, read `slide-writing.md`. That file, not this one, is where most of the revision risk lives.

## What not to do

**No animation or transitions.** Slides are captured as static PNGs; an animation mid-flight gets captured mid-flight. This also rules out entrance effects and anything time-based.

**No external resources.** No CDN scripts, no web font links, no remote images. The renderer waits for `networkidle`, and a slow or blocked request either stalls the capture or bakes a missing-asset state into the PNG.

**No chart libraries.** Chart.js and friends draw to canvas on a timer, which fights the capture. The bar and KPI components here cover what a deck needs; anything more complex is usually a table wearing a costume.

**No scrolling containers.** `overflow: hidden` on the frame is the contract. If content does not fit, split the slide.

**No fourth hierarchy level, no fourth emphasis color.** Both read as noise rather than structure.
