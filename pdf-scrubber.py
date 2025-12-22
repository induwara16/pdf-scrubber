#!/usr/bin/env python3

import sys
import os
import shutil
import tempfile
import argparse
import pymupdf as pdf
import numpy as np
from PIL import Image

from pathlib import Path


def is_ad_page(
    page: pdf.Page, threshold=20, downscale=0.5, grid_size=(4, 4), coverage_ratio=0.5
) -> bool:
    mat = pdf.Matrix(downscale, downscale)
    pix = page.get_pixmap(matrix=mat)
    img = Image.frombytes("RGB", (int(pix.width), int(pix.height)), pix.samples)
    img_np = np.array(img).astype(np.float32)

    R, G, B = img_np[:, :, 0], img_np[:, :, 1], img_np[:, :, 2]
    h, w = R.shape
    rows, cols = grid_size
    cell_h, cell_w = h // rows, w // cols

    colorful_cells = 0
    total_cells = rows * cols

    for r in range(rows):
        for c in range(cols):
            cell_R = R[r * cell_h : (r + 1) * cell_h, c * cell_w : (c + 1) * cell_w]
            cell_G = G[r * cell_h : (r + 1) * cell_h, c * cell_w : (c + 1) * cell_w]
            cell_B = B[r * cell_h : (r + 1) * cell_h, c * cell_w : (c + 1) * cell_w]

            rg = np.abs(cell_R - cell_G)
            yb = np.abs(0.5 * (cell_R + cell_G) - cell_B)
            stdRoot = np.sqrt(rg.std() ** 2 + yb.std() ** 2)
            meanRoot = np.sqrt(rg.mean() ** 2 + yb.mean() ** 2)
            colorfulness_score = stdRoot + 0.3 * meanRoot

            if colorfulness_score > threshold:
                colorful_cells += 1

    return (colorful_cells / total_cells) >= coverage_ratio


def process_file(fpath: Path, optimize: bool, backup: bool, dry_run: bool):
    print(f"Processing {fpath}...")

    if dry_run:
        print(
            f"[dry-run] Would open, scrub and {'optimize and ' if optimize else ''}save {fpath}"
        )
        return

    try:
        doc = pdf.open(str(fpath))
    except Exception as e:
        print(f"Error opening {fpath}: {e}")
        return

    try:
        if getattr(doc, "is_encrypted", False):
            print(f"Skipping encrypted file: {fpath}")
            return

        rem_pg: list[int] = []
        # Remove links from each page
        print("Removing links and ads...")
        for page in doc:
            i = int(page.number if page.number is not None else 0)
            if is_ad_page(page):
                print(f"  - Removing ad page {i + 1}")
                rem_pg.append(i)
            for link in page.get_links():
                page.delete_link(link)

        for i in reversed(rem_pg):
            doc.delete_page(i)

        # Clean each page's content streams (sanitizes malformed operators)
        for page in doc:
            page.clean_contents(sanitize=True)

        # Save to a temporary file first (atomic replace), optionally optimizing
        tmp = None
        try:
            tmpf = tempfile.NamedTemporaryFile(
                delete=False, suffix=".pdf", dir=str(fpath.parent)
            )
            tmp = Path(tmpf.name)
            tmpf.close()

            if optimize:
                # perform a full save with garbage collection + compression
                # `garbage` removes unused objects; `deflate=True` enables stream compression
                doc.save(str(tmp), garbage=4, deflate=True)
            else:
                # full save without optimization (safer than incremental in batch scripts)
                doc.save(str(tmp))

            doc.close()

            # create backup if requested
            if backup:
                bak = fpath.with_name(fpath.name + ".bak")
                shutil.copy2(str(fpath), str(bak))
                print(f"Backup created: {bak}")

            # move temp over original
            shutil.move(str(tmp), str(fpath))
            print(f"Saved: {fpath}")

        except Exception as e:
            print(f"Error saving {fpath}: {e}")
            # cleanup temp file if it exists
            if tmp and tmp.exists():
                try:
                    tmp.unlink()
                except Exception:
                    pass

    finally:
        try:
            # ensure doc handle closed
            if not doc.is_closed:
                doc.close()
        except Exception:
            pass


def main():
    parser = argparse.ArgumentParser(
        description="Scrub and optionally optimize PDFs in a folder"
    )
    parser.add_argument("folder", help="Folder to scan for PDF files")
    parser.add_argument(
        "--optimize",
        action="store_true",
        help="Perform full save with garbage collection and compression before replacing files",
    )
    parser.add_argument(
        "--backup",
        action="store_true",
        help="Create .bak copy of original before replacing",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be done without modifying files",
    )

    args = parser.parse_args()

    folder = args.folder
    flist: list[Path] = []

    for dirname, _dirs, files in os.walk(folder):
        for file in files:
            if Path(file).suffix.lower() == ".pdf":
                full_path = Path(dirname) / file
                flist.append(full_path)

    for fpath in flist:
        process_file(
            fpath, optimize=args.optimize, backup=args.backup, dry_run=args.dry_run
        )


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: pdf-scrubber.py <folder>")
        sys.exit(1)
    main()
