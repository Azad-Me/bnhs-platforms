"""Create a searchable PDF page from a source PDF and a revision JSON.

The revision format is the same one used by the JBNHS stitching service. A
single revision describes one page; ``source_page`` in the JSON selects that
page from the source PDF unless ``--page`` is supplied.

Run from ``bnhs-platforms`` with:
    python -m services.jbnhs.pipeline.stitch_pdf source.pdf revision.json
"""
from __future__ import annotations

import argparse
import json
from io import BytesIO
from pathlib import Path
from typing import Any

import fitz

from services.common.constant import StitchTextMode
from services.jbnhs.src.stitching.stitch import (
    _PageAsset,
    _render_pdf_to_path,
)


class _MemoryBody(BytesIO):
    """Small boto-compatible response body for the shared stitch renderer."""


class _MemoryS3:
    def __init__(self, image: bytes, revision: bytes) -> None:
        self.objects = {"source-page": image, "revision": revision}

    def get_object(self, *, Bucket: str, Key: str) -> dict[str, Any]:
        del Bucket
        try:
            return {"Body": _MemoryBody(self.objects[Key])}
        except KeyError as error:
            raise FileNotFoundError(f"Missing in-memory object: {Key}") from error


def stitch_pdf(
    source_pdf: Path,
    revision_json: Path,
    output_pdf: Path,
    *,
    page_number: int | None = None,
    dpi: int = 300,
    text_mode: StitchTextMode = StitchTextMode.INVISIBLE,
) -> Path:
    """Render one source PDF page with searchable text from its revision."""
    if dpi < 1:
        raise ValueError("DPI must be a positive integer.")
    revision_bytes = revision_json.read_bytes()
    try:
        revision = json.loads(revision_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError("Revision file must be valid UTF-8 JSON.") from error
    if not isinstance(revision, dict):
        raise ValueError("Revision JSON must contain an object.")

    selected_page = page_number if page_number is not None else revision.get("source_page", 1)
    if not isinstance(selected_page, int) or isinstance(selected_page, bool) or selected_page < 1:
        raise ValueError("Page number must be a positive integer.")

    document = fitz.open(source_pdf)
    try:
        if selected_page > document.page_count:
            raise ValueError(
                f"Page {selected_page} requested, but the PDF has "
                f"{document.page_count} pages."
            )
        page = document.load_page(selected_page - 1)
        pixmap = page.get_pixmap(
            matrix=fitz.Matrix(dpi / 72, dpi / 72),
            colorspace=fitz.csRGB,
            alpha=False,
        )
        image_bytes = pixmap.tobytes("png")
    finally:
        document.close()

    output_pdf.parent.mkdir(parents=True, exist_ok=True)
    _render_pdf_to_path(
        s3_client=_MemoryS3(image_bytes, revision_bytes),
        bucket="local",
        assets=[_PageAsset(page_number=selected_page, image_key="source-page", revision_key="revision")],
        pdf_path=output_pdf,
        title=f"Stitched page {selected_page}",
        text_mode=text_mode,
    )
    return output_pdf


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Create a searchable PDF page from a source PDF and revision JSON."
    )
    parser.add_argument("pdf", type=Path, help="Input source PDF")
    parser.add_argument("revision_json", type=Path, help="One-page revision JSON")
    parser.add_argument("-o", "--output", type=Path, help="Output PDF (default: <pdf-stem>-stitched.pdf)")
    parser.add_argument(
        "--page", type=int,
        help="1-based source PDF page (default: source_page from revision JSON, or 1)",
    )
    parser.add_argument("--dpi", type=int, default=300, help="PDF rasterization resolution (default: 300)")
    parser.add_argument(
        "--text-mode",
        choices=[mode.value for mode in StitchTextMode],
        default=StitchTextMode.INVISIBLE.value,
        help="Invisible searchable text, or visible text with diagnostic boxes.",
    )
    args = parser.parse_args()
    if not args.pdf.is_file():
        parser.error(f"PDF not found: {args.pdf}")
    if not args.revision_json.is_file():
        parser.error(f"Revision JSON not found: {args.revision_json}")
    output = args.output or args.pdf.with_name(f"{args.pdf.stem}-stitched.pdf")
    try:
        result = stitch_pdf(
            args.pdf,
            args.revision_json,
            output,
            page_number=args.page,
            dpi=args.dpi,
            text_mode=StitchTextMode(args.text_mode),
        )
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))
    print(f"Created {result.resolve()}")


if __name__ == "__main__":
    main()
