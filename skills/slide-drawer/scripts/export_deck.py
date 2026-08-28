"""Stack slide PNGs into a single PDF or PPTX.

Consumes the ``slide_XX.png`` set written by ``render_slides.py``, in numeric order.
Both formats use a 13.33 x 7.5 inch page, which is PowerPoint's standard 16:9 size —
a viewer in full-screen mode fills the screen with no letterboxing.

The PPTX path places one full-bleed PNG per slide. It does not translate the HTML
into text boxes. The reasoning is recorded in ``references/restore-export.md``; in
short, that path forbids CSS gradients and text directly inside a ``div``, and a
font substitution shifts every line break in the deck.

Example:
    python export_deck.py build/png --format pdf
    python export_deck.py build/png --format pptx --out deck.pptx
    python export_deck.py build/png --format pdf --quality 85
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# 3840px / 288dpi = 13.33in. Height lands at 2160/288 = 7.5in, holding 16:9.
RESOLUTION = 288

# PowerPoint's standard 16:9 page. Same physical size RESOLUTION points at.
SLIDE_WIDTH_IN = 13.333
SLIDE_HEIGHT_IN = 7.5

# JPEG quality. Around 90 is the floor before table rules and code glyphs smear.
DEFAULT_QUALITY = 92


def collect_slides(png_dir: Path) -> list[Path]:
    """Gather slide PNGs in numeric order.

    Args:
        png_dir: Directory holding ``slide_XX.png`` files.

    Returns:
        Paths sorted from ``slide_01.png`` onward.

    Raises:
        SystemExit: If the directory holds no matching PNGs.
    """
    paths = sorted(png_dir.glob("slide_*.png"))
    if not paths:
        sys.exit(f"No slide PNGs found in {png_dir}")
    return paths


def build_pdf(paths: list[Path], out_path: Path, quality: int) -> None:
    """Stack the PNGs into a PDF.

    Args:
        paths: Slide PNGs in numeric order.
        out_path: Destination PDF path.
        quality: JPEG encoding quality (1-95).
    """
    from PIL import Image

    pages = [Image.open(path).convert("RGB") for path in paths]
    pages[0].save(
        out_path,
        "PDF",
        save_all=True,
        append_images=pages[1:],
        resolution=RESOLUTION,
        quality=quality,
    )
    width, height = pages[0].size
    for page in pages:
        page.close()

    size_mb = out_path.stat().st_size / 1024 / 1024
    print(f"=== {len(paths)} slides -> {out_path.name} ({size_mb:.1f}MB) ===")
    print(f"Page size: {width / RESOLUTION:.2f} x {height / RESOLUTION:.2f} inch")


def build_pptx(paths: list[Path], out_path: Path) -> None:
    """Place one full-bleed PNG on each slide of a new PPTX.

    Args:
        paths: Slide PNGs in numeric order.
        out_path: Destination PPTX path.
    """
    from pptx import Presentation
    from pptx.util import Inches

    deck = Presentation()
    deck.slide_width = Inches(SLIDE_WIDTH_IN)
    deck.slide_height = Inches(SLIDE_HEIGHT_IN)

    # Layout 6 is the blank layout. No placeholders means nothing but the image.
    blank = deck.slide_layouts[6]
    for path in paths:
        slide = deck.slides.add_slide(blank)
        slide.shapes.add_picture(
            str(path),
            left=0,
            top=0,
            width=deck.slide_width,
            height=deck.slide_height,
        )

    deck.save(out_path)

    size_mb = out_path.stat().st_size / 1024 / 1024
    print(f"=== {len(paths)} slides -> {out_path.name} ({size_mb:.1f}MB) ===")
    print(f"Slide size: {SLIDE_WIDTH_IN:.2f} x {SLIDE_HEIGHT_IN:.2f} inch")
    print("This is an image deck. Text is not editable in PowerPoint.")


def main() -> None:
    """CLI entry point."""
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(
        prog="python export_deck.py",
        description="Stack slide_XX.png files into a single PDF or PPTX.",
    )
    parser.add_argument("png_dir", type=Path, help="directory holding slide_XX.png")
    parser.add_argument(
        "--format",
        choices=("pdf", "pptx"),
        default="pdf",
        help="output format (default pdf)",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="output file path (default: <png_dir>/deck.<format>)",
    )
    parser.add_argument(
        "--quality",
        type=int,
        default=DEFAULT_QUALITY,
        help=f"JPEG quality for PDF, 1-95 (default {DEFAULT_QUALITY})",
    )
    args = parser.parse_args()

    if not args.png_dir.is_dir():
        parser.error(f"Directory not found: {args.png_dir}")

    module, install = ("PIL", "pillow") if args.format == "pdf" else ("pptx", "python-pptx")
    try:
        __import__(module)
    except ImportError:
        sys.exit(f"{install} is required:\n  pip install {install}")

    paths = collect_slides(args.png_dir)
    out_path = args.out or args.png_dir / f"deck.{args.format}"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    if args.format == "pdf":
        build_pdf(paths, out_path, args.quality)
    else:
        build_pptx(paths, out_path)


if __name__ == "__main__":
    main()
