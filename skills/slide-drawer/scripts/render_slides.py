"""Capture each slide of an HTML deck to PNG and report how well it fits the frame.

Every ``section.slide`` in the HTML is treated as one slide and saved as its own
PNG. The viewport is 1920x1080 and ``device_scale_factor=2``, which lands a
3840x2160 image. Capturing at screen scale instead produces a blurry upscale once
the images are stacked into a PDF; this factor is what removes that.

Two things are measured alongside the capture:

* **Overflow** — content that ran past the 1080px frame. An overflowed slide looks
  correct in a browser and only reveals the truncation after export, so it has to
  be reported rather than seen.
* **Fill ratio** — how much of the frame height the content occupies. Below 60% a
  slide reads as thin, so it is flagged as a candidate for more content. Cover and
  section slides are exempt, since wide margins are the point there.

Example:
    python render_slides.py deck/slides.html
    python render_slides.py deck/slides.html --only 5,7-9
    python render_slides.py deck/slides.html --out build/png --sparse-below 70
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Slide frame size (16:9). Must match the .slide rule in the HTML.
SLIDE_WIDTH = 1920
SLIDE_HEIGHT = 1080

# Render at this factor for sharpness. Produces 3840x2160 PNGs.
DEVICE_SCALE_FACTOR = 2

# A fill ratio below this is reported as a slide with room to spare.
DEFAULT_SPARSE_BELOW = 60.0

# Cover and section slides are meant to be sparse. Flagging them on every run
# would bury the body slides that genuinely need more content.
SPARSE_EXEMPT_CLASSES = ("cover", "sec")


def parse_only(spec: str, total: int) -> list[int]:
    """Expand an ``--only`` spec into zero-based slide indexes.

    Args:
        spec: One-based slide numbers written with commas and hyphens, such as
            ``"5"``, ``"5,7"``, or ``"7-9"``.
        total: Number of slides in the document.

    Returns:
        Zero-based indexes in ascending order.

    Raises:
        ValueError: If the spec contains a non-numeric fragment.
    """
    picked: set[int] = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            start, end = (int(x) for x in part.split("-", 1))
            picked.update(range(start - 1, end))
        else:
            picked.add(int(part) - 1)
    return sorted(i for i in picked if 0 <= i < total)


def render(
    html_path: Path,
    out_dir: Path,
    only: str | None,
    sparse_below: float,
) -> tuple[list[tuple[int, int]], list[tuple[int, float]]]:
    """Save each slide as a PNG and measure overflow and fill ratio.

    Args:
        html_path: Deck HTML containing ``section.slide`` elements.
        out_dir: Directory to write ``slide_XX.png`` into.
        only: Slide numbers to capture. ``None`` captures every slide.
        sparse_below: Fill ratio (percent) under which a slide is reported as thin.

    Returns:
        ``(overflowed, sparse)``. Each entry pairs a one-based slide number with
        its measurement — pixel height for overflow, percent for fill ratio.
    """
    from playwright.sync_api import sync_playwright

    out_dir.mkdir(parents=True, exist_ok=True)

    overflowed: list[tuple[int, int]] = []
    sparse: list[tuple[int, float]] = []

    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(
            viewport={"width": SLIDE_WIDTH, "height": SLIDE_HEIGHT},
            device_scale_factor=DEVICE_SCALE_FACTOR,
        )
        page.goto(html_path.resolve().as_uri())
        page.wait_for_load_state("networkidle")

        slides = page.locator("section.slide")
        total = slides.count()
        if total == 0:
            sys.exit(f"No section.slide elements found: {html_path}")

        targets = parse_only(only, total) if only else list(range(total))

        for index in targets:
            slide = slides.nth(index)
            height = slide.evaluate("el => el.scrollHeight")
            if height > SLIDE_HEIGHT:
                overflowed.append((index + 1, height))
            elif not any(slide.evaluate("el => el.className").split().count(name)
                         for name in SPARSE_EXEMPT_CLASSES):
                # Measure the vertical span the content actually occupies. .slide has
                # a fixed height, so scrollHeight cannot tell us: walk the children
                # and take the topmost and bottommost edges instead.
                ratio = slide.evaluate(
                    """el => {
                        const box = el.getBoundingClientRect();
                        let top = Infinity, bottom = -Infinity;
                        for (const node of el.querySelectorAll('*')) {
                            const r = node.getBoundingClientRect();
                            if (r.height === 0 && r.width === 0) continue;
                            top = Math.min(top, r.top);
                            bottom = Math.max(bottom, r.bottom);
                        }
                        if (!isFinite(top)) return 0;
                        return ((bottom - top) / box.height) * 100;
                    }"""
                )
                if ratio < sparse_below:
                    sparse.append((index + 1, ratio))

            out_path = out_dir / f"slide_{index + 1:02d}.png"
            slide.screenshot(path=str(out_path))
            print(f"  slide_{index + 1:02d}.png", file=sys.stderr)

        browser.close()

    print(f"\n=== {len(targets)} slides saved to {out_dir} ===")

    if overflowed:
        print(f"[overflow: {len(overflowed)}] content ran past the "
              f"{SLIDE_HEIGHT}px frame:")
        for number, height in overflowed:
            print(f"  - slide_{number:02d}: {height}px (+{height - SLIDE_HEIGHT})")
    else:
        print("No overflowing slides")

    if sparse:
        print(f"[thin: {len(sparse)}] fill ratio under {sparse_below:.0f}% — "
              f"candidates for more content:")
        for number, ratio in sorted(sparse, key=lambda x: x[1]):
            print(f"  - slide_{number:02d}: {ratio:.0f}%")

    return overflowed, sparse


def main() -> None:
    """CLI entry point."""
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(
        prog="python render_slides.py",
        description=f"Capture each slide of an HTML deck as a "
                    f"{SLIDE_WIDTH * DEVICE_SCALE_FACTOR}x"
                    f"{SLIDE_HEIGHT * DEVICE_SCALE_FACTOR} PNG.",
    )
    parser.add_argument("html", type=Path, help="path to the deck HTML")
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="output directory for the PNGs (default: alongside the HTML)",
    )
    parser.add_argument(
        "--only",
        default=None,
        help="slide numbers to capture, one-based. e.g. 5 / 5,7 / 7-9",
    )
    parser.add_argument(
        "--sparse-below",
        type=float,
        default=DEFAULT_SPARSE_BELOW,
        help=f"report slides whose fill ratio (%%) falls under this "
             f"(default {DEFAULT_SPARSE_BELOW:.0f})",
    )
    args = parser.parse_args()

    if not args.html.exists():
        parser.error(f"HTML file not found: {args.html}")

    try:
        import playwright  # noqa: F401
    except ImportError:
        sys.exit(
            "playwright is required:\n"
            "  pip install playwright\n"
            "  playwright install chromium"
        )

    render(args.html, args.out or args.html.parent, args.only, args.sparse_below)


if __name__ == "__main__":
    main()
