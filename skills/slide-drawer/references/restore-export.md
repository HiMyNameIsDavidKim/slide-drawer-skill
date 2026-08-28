# Restore and Export

Two different jobs.

**Restore** turns an existing PDF or PPTX back into an HTML deck — one file, semantic markup, no images at all, then rendered to PDF. You do this by *looking at the pages and writing the HTML*, not by running a converter.

**Export** ships a deck you authored in Create mode, through `render_slides.py` → `export_deck.py`.

## Contents

- [What restore is for](#what-restore-is-for)
- [Why there is no restore script](#why-there-is-no-restore-script)
- [Reading the source](#reading-the-source)
- [Writing the HTML](#writing-the-html) — the markup contract
- [Three CSS traps](#three-css-traps) — read these before debugging a layout
- [What to keep and what to drop](#what-to-keep-and-what-to-drop)
- [Rebuilding shapes, tables, and charts](#rebuilding-shapes-tables-and-charts) — recipes
- [Placeholders](#placeholders) — for what cannot be rebuilt
- [Rendering to PDF](#rendering-to-pdf)
- [Checking the result](#checking-the-result)
- [Cleaning up](#cleaning-up) — the page images are not a deliverable
- [Exporting an authored deck](#exporting-an-authored-deck)
- [Why PPTX export embeds images](#why-pptx-export-embeds-images)

---

## What restore is for

The output is read by people **and by language models**. Assume the deck will be handed to an LLM as source material. That single assumption settles most decisions:

- Text must be text. A heading is `<h1>`, a list is `<ul>`, a table is `<table>`.
- Nothing that carries meaning may stay locked inside an image.
- **No images.** Not inline base64, not an `assets/` folder. Shapes, tables, and simple charts get rebuilt in HTML and CSS; anything that cannot be rebuilt becomes a labelled placeholder box. The HTML is genuinely one file, and a caption reading `Portrait of the minister` carries more information to a reader than the photograph would.
- The file stays small. Content is a few KB per slide; much larger means you are shipping packaging.

## Why there is no restore script

There was one. It was 625 lines, it parsed font cmaps and clip stacks and measured pixel differences, and it produced decks that were **99.8% base64 padding** — one 34-page file came to 26.4MB carrying 56KB of actual text. Every page was a background raster with glyph-by-glyph coordinates floating on top:

```html
<text x="172.25 183.17 200.66 211.59 218.42" y="386.45">171.5</text>
```

Change `171.5` to `180.2` and the five x coordinates no longer match the glyph count. Add a word and the line does not re-wrap. An LLM reading it cannot tell a heading from a footnote.

The failure was not in the code. It was in trying to make code do the judging. Deciding "this is a title, these four things are a KPI row, that is a table" takes a second by eye and cannot be recovered from font sizes — the "largest text is the title" heuristic makes `6.5%` the title on any page built around a figure.

**So: look at the page, then write the HTML.** The shell commands below only turn pages into images and HTML into PDF. Do not build a converter.

## Reading the source

For a PPTX, convert to PDF first:

```bash
soffice --headless --convert-to pdf --outdir . deck.pptx
```

Render every page to an image:

```bash
mkdir -p pg && python -c "import fitz; d=fitz.open('deck.pdf'); [d[i].get_pixmap(dpi=150).save(f'pg/p{i+1:02d}.png') for i in range(len(d))]"
```

Then open `pg/p01.png`, `pg/p02.png`, … with the Read tool and **read the words off the page**.

This is not optional detail: source decks routinely bake text into pictures. Measured on a government report deck, 34 pages held 1,527 extractable characters against 280 images, and **18 of the 34 pages extracted under 30 characters**. A text-layer extractor recovers about 30% of such a deck. Your eyes recover all of it.

There is no image-extraction step. You are not going to place any images.

## Writing the HTML

**One file for the whole deck.** Shared CSS at the top, one `<section class="slide">` per page.

Settle the shared CSS *before* writing slides. Skim the deck, then fix the palette, the type scale, and the recurring layouts. Per-slide CSS produces an inconsistent deck and a large file.

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Q2 2026 Business Results (restored)</title>
<style>
:root{ --navy:#1428a0; --ink:#111827; --muted:#6b7280; --card:#fff; --bg:#f4f5f7; }
*{margin:0;padding:0;box-sizing:border-box}
body{background:#555;padding:16px}

.slide{position:relative;flex:none;margin:0 auto;
       width:1440pt;height:810pt;background:var(--bg);
       font-family:system-ui,'Segoe UI',sans-serif;color:var(--ink);overflow:hidden}

@page{size:1440pt 810pt;margin:0}
@media print{
  body{background:#fff;padding:0}
  .slide{break-after:page}
  .slide:last-child{break-after:auto}
}
</style>
</head>
<body>
<section class="slide" id="p6">…</section>
</body>
</html>
```

Rules that matter:

- **`.slide` carries the source's own page size in points.** 720×540pt for 4:3, 1440×810pt for 16:9. Do not force a deck into a frame it did not have.
- **`@page` must match `.slide`,** and print rules must break after each slide. This is what makes the PDF come out at the right size, one slide per page.
- **Semantic tags first.** Headings, lists, and tables carry structure an LLM can use. Reach for `<div>` only when nothing else fits.
- **Layout: flow inside, position outside.** Put blocks where the original had them — `position:absolute` or a `grid` on the slide — and let text flow inside each block.
- **Line breaks are worth matching.** Where the original breaks a line, write `<br>`. Wrap position is the first thing a reader notices and it is cheap to preserve.
- **Colours as variables.** Take exact values from the source; three or four cover most decks.
- **No embedded fonts.** Name a system stack. Glyph shapes are not the deliverable.
- **Emphasis is meaning.** Text the original coloured or bolded for emphasis becomes `<em>` or `<strong>`, not a coloured span.

## Three CSS traps

Each of these cost a debugging pass. They look like restoration problems and are not.

**1. A flex `body` shrinks the slide.** With `body{display:flex}`, a 1920px-wide slide is squeezed to fit the viewport — measured at 1248px. Fixed `pt` columns keep their size while `1fr` columns collapse, so a table looks broken when the real problem is the page. Give the slide `flex:none`, or do not make `body` a flex container.

**2. A `<table>`'s automatic column widths cannot be controlled.** `table-layout:fixed` does not help when the parent is narrow. Keep the semantics and take over the layout:

```css
table{display:grid;grid-template-columns:150pt 118pt 118pt minmax(0,1fr);row-gap:9pt}
thead,tbody,tr{display:contents}
```

`display:contents` removes the row wrappers from the box tree so cells become grid items directly. The markup stays a real table for anything reading it.

**3. Grid items overflow instead of shrinking.** Use `minmax(0,1fr)`, never bare `1fr`, for any column holding long text.

## What to keep and what to drop

| Source element | Do |
|---|---|
| Text, including text baked into an image | Read it off the page, write it as real text in semantic tags |
| Bullet lists | `<ul><li>` |
| Tables, even when drawn as a picture | `<table>` with grid layout — read the cells off the page |
| Shapes that structure content: boxes, rules, title bars, tinted panels, badges | CSS `background`, `border`, `border-radius` |
| Simple charts — donut, pie, bar, stacked bar | Rebuild in CSS. Recipes below |
| Charts whose values are printed as labels | Rebuild from those numbers |
| Photographs — people, sites, products | **Placeholder box** naming what it was |
| Charts whose values cannot be read | **Placeholder box** naming what it showed |
| Decoration — gradient arrows, paper texture, drop shadows, ornamental icons, logo flourishes | **Drop it** |

The test for any element: *if this were missing, would a reader lose information?* If not, it goes. If yes but it cannot be rebuilt, it becomes a placeholder.

## Rebuilding shapes, tables, and charts

Measured on a real IR deck: a donut chart, a four-row comparison table, and a set of cards all came back correctly, and the whole slide came to 9KB.

**Donut / pie.** `conic-gradient` plus a hole. Percentages are each value over the total; take the numbers from the labels on the page.

```css
.donut{width:196pt;height:196pt;border-radius:50%;
  background:conic-gradient(#111 0 67.9%, #3a6ea5 67.9% 93.5%,
                            #7ba7d7 93.5% 97.5%, #b8d4ee 97.5% 100%)}
.donut::after{content:"";position:absolute;inset:31%;background:#fff;border-radius:50%}
```

Segment labels are absolutely positioned spans over the ring; the centre figure is a flex column centred on the whole box.

**Bar / column.** A flex row of bars, each with `height:%` of its value against the axis maximum. Value labels go above the bar, category labels below.

```css
.bars{display:flex;align-items:flex-end;gap:14pt;height:180pt}
.bar{flex:1;background:var(--navy);border-radius:4pt 4pt 0 0}
```

**Stacked bar.** One flex column per stack, each segment a `flex-basis` of its share.

**Line / area.** Inline `<svg>` with a `polyline`. Only do this when the values are printed on the page — reading a curve off pixels produces numbers that are wrong in a way nobody can check later. If the values are not printed, use a placeholder.

**Flow diagrams.** Boxes are CSS blocks; connectors are borders or a `::after` triangle. A left-to-right flow is a flex row with a chevron between steps.

**Icons.** Drop them. `Semiconductor Division` already says what a chip glyph says.

## Placeholders

For a photograph, or a chart whose values cannot be recovered. Keep the original's position and size so the layout still holds.

```html
<figure class="ph" style="left:60pt;top:120pt;width:160pt;height:200pt">
  <figcaption>Portrait of the minister</figcaption>
</figure>
```

```css
.ph{position:absolute;border:1.5pt dashed #b0b6bd;border-radius:6pt;
    display:flex;align-items:center;justify-content:center;background:#fafbfc}
.ph figcaption{font-size:11pt;color:#6b7280;text-align:center;padding:8pt}
```

Write the caption as a description, not a filename: `Site photo from the 2025 safety inspection`, `Quarterly market-share trend chart (source values not legible)`. That sentence is what an LLM reads in place of the picture, so it should say what the picture said.

## Rendering to PDF

**Restoring means producing both the HTML and the PDF.** Do not stop at the HTML and wait to be asked.

```bash
python -c "
from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page()
    g.goto(Path('deck.html').resolve().as_uri()); g.wait_for_load_state('networkidle')
    g.pdf(path='deck.pdf', print_background=True, prefer_css_page_size=True)
    b.close()"
```

`prefer_css_page_size=True` takes the size from the `@page` rule, so the PDF comes out at the source's dimensions with one slide per page. Text stays vector text — the PDF is selectable and searchable.

## Checking the result

Render the PDF back to images and look at them beside the originals:

```bash
python -c "import fitz; d=fitz.open('deck.pdf'); [d[i].get_pixmap(dpi=150).save(f'pg/out{i+1:02d}.png') for i in range(len(d))]"
```

Judge by eye. A pixel-difference score was tried and it does not work here: on decks confirmed correct by eye the number ranged from 5.9 to 41.2 depending only on text density, which means it separates nothing.

What to look for:

- Content that went missing — a caption, a table row, a figure that was inside an image
- Line breaks that moved
- Blocks in the wrong place, or overlapping
- Emphasis that lost its colour
- A collapsed column, which is almost always one of the [three CSS traps](#three-css-traps)

What not to worry about: a glyph one or two pixels off, a slightly different typeface, antialiasing.

Work in batches — settle the shared CSS, write five to ten slides, render, look, fix, continue. Writing fifty slides before the first render means finding a systematic problem fifty times over.

## Cleaning up

Every image the job creates is working material, not a deliverable. That means both kinds: the pages rendered from the source, and the pages rendered from your own output to check it. They accumulate quietly — one measured run left 49MB of them sitting next to the deck.

When the deck is confirmed, delete all of them, plus the intermediate PDF if the source was a PPTX. Deliver `deck.html` and `deck.pdf`, nothing else, and treat it as part of the job rather than waiting to be asked.

Delete what you actually created, by the paths you actually used. A fixed cleanup command written into a skill file is worse than none: it misses whatever landed somewhere else, and it deletes whatever else happens to sit at that path.

---

## Exporting an authored deck

For decks built in Create mode, not restored ones.

An authored deck goes out as `deck.html` and `deck.pdf`. The PDF comes from Chromium's print path, the same as a restored deck — `template.html` carries `@page{size:13.333in 7.5in}` and a `zoom` of two-thirds, because 1920px is 20in at 96dpi. Text stays vector text.

```bash
python scripts/render_slides.py deck.html --out build/png   # overflow + fill check
python -c "
from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page()
    g.goto(Path('deck.html').resolve().as_uri()); g.wait_for_load_state('networkidle')
    g.pdf(path='deck.pdf', print_background=True, prefer_css_page_size=True)
    b.close()"
```

The PNGs exist to read the overflow and fill-ratio report. Delete them afterwards.

**PPTX only on request.** Never offer it.

```bash
python scripts/export_deck.py build/png --format pptx --out deck.pptx
```

It creates a deck at `Inches(13.333) × Inches(7.5)` and places each PNG on slide layout 6 (the blank layout) at `left=0, top=0` filling the slide.

`export_deck.py` still has a `--format pdf` path that stacks the PNGs at `resolution=288`. It produces an image-only PDF and is no longer the route for either mode.

The result is an image deck. Text is not editable in PowerPoint, which the script says on every run so nobody discovers it in a meeting.

## Why PPTX export embeds images

Rebuilding HTML as native PowerPoint text boxes is possible and was rejected. The constraints are documented by projects that took that path.

`alchaincyf/huashu-design`, whose `html2pptx.js` does exactly this with pptxgenjs, opens its reference with a warning: the HTML must be written to four hard constraints **from the first line**, and retrofitting an existing deck triggers "2–3 hours of rework" (their measurement, 2026-04). Two of those four constraints are incompatible with this skill's design system:

- **No text directly inside a `div`** — every string must sit in `<p>` or `<h1>`–`<h6>`, because PowerPoint text must live in a text frame. `.card > p` satisfies this but `.ch`, `.kpi .v`, `.step .nm`, and the whole `.bars` component do not.
- **No CSS gradients, solid colors only.** The slide face carries two radial gradients and `.card.accent` / `.card.warnbox` are linear gradients. These are not decoration that can be dropped; they are how the accent and caveat cards read as different from body cards.

`mucsbr/ppt-agent-workflow-san`'s QA reference adds failure modes that persist even when the constraints are met: PowerPoint's font metrics differ from the browser's, so text boxes overflow after conversion; a font substitution shifts every line break in the deck; **mixed CJK and Latin text drifts its wrap positions**; and `fit: 'shrink'` does not reliably fire until the file is opened and edited.

For any deck that mixes scripts, the wrap drift alone undoes the line-break discipline that `slide-writing.md` spends most of its length establishing.

The trade accepted here: **appearance is exact, editability is gone.** If a user needs to edit slides in PowerPoint, the honest answer is to edit the HTML and re-export, not to hand them a native PPTX whose layout has silently shifted.
