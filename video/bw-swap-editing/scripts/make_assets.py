#!/usr/bin/env python3
"""Build a poster (one full-res frame) and a labelled contact sheet from a delivered master.

Defaults
  poster         frame at ~97.5 % of the film (usually inside the final lockup) -> JPEG q93 4:4:4
                 override with --poster-frame N
  contact sheet  --samples evenly spaced samples from --first (0.3 s) to --last (duration - 0.2 s),
                 4 columns, 480x270 cells, label `fNNNN  SS.SSs` under each cell
                 (pass --step SECONDS for fixed spacing instead of --samples)
  variant frames --add-frames 12,40,41 --add-label "SWAP" forces key frames into the sheet and tags them,
                 so a short swapped block is not hidden between regular samples

Usage
  python make_assets.py out/master.mp4 --poster out/name_poster.jpg --contact out/name_contact_sheet.jpg
  python make_assets.py out/master.mp4 --poster out/name_poster.jpg --contact out/sheet.jpg \
      --add-frames 100,105,110 --add-label "SWAP (colour)"
  python make_assets.py out/master.mp4 --poster-only out/name_poster.jpg --poster-frame 0
Requires: opencv-python (cv2), Pillow, numpy.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import cv2
from PIL import Image, ImageDraw, ImageFont

FONT_CANDIDATES = [
    "/usr/share/fonts/TTF/JetBrainsMono-ExtraBold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    "/System/Library/Fonts/Menlo.ttc",
    "C:/Windows/Fonts/consolab.ttf",
]


def load_font(size: int) -> ImageFont.ImageFont:
    for p in FONT_CANDIDATES:
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            continue
    return ImageFont.load_default()


class Reader:
    """Frame grabber: sequential reads when asked in order, seek otherwise."""

    def __init__(self, path: str):
        self.cap = cv2.VideoCapture(path)
        if not self.cap.isOpened():
            raise SystemExit(f"cannot open {path}")
        self.fps = float(self.cap.get(cv2.CAP_PROP_FPS) or 30.0)
        self.total = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        if self.total <= 0:
            raise SystemExit(f"cannot read frame count of {path}")
        self.next = 0

    def get(self, n: int):
        n = max(0, min(self.total - 1, int(n)))
        if n == self.next:
            ok, fr = self.cap.read()
        else:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, n)
            ok, fr = self.cap.read()
        if not ok:
            raise SystemExit(f"cannot read frame {n}")
        self.next = n + 1
        return cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)

    def close(self):
        self.cap.release()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--poster", default=None)
    ap.add_argument("--poster-frame", type=int, default=None, help="default: frame at 97.5%% of the film")
    ap.add_argument("--poster-only", default=None, help="write one poster JPEG here and stop")
    ap.add_argument("--contact", default=None)
    ap.add_argument("--samples", type=int, default=36, help="number of evenly spaced samples (ignored with --step)")
    ap.add_argument("--first", type=float, default=0.3, help="first sample time in seconds")
    ap.add_argument("--last", type=float, default=None, help="last sample time (default: duration - 0.2 s)")
    ap.add_argument("--step", type=float, default=None, help="fixed sample spacing in seconds (overrides --samples/--last)")
    ap.add_argument("--add-frames", default="", help="comma-separated extra frame numbers to force into the sheet")
    ap.add_argument("--add-label", default="KEY", help="label suffix for the added frames")
    ap.add_argument("--cols", type=int, default=4)
    ap.add_argument("--cell", default="480x270")
    ap.add_argument("--fps", type=float, default=None, help="override detected fps for time labels")
    ap.add_argument("--sheet-max", type=int, default=0, help="if >0, cap the contact sheet at this many cells")
    a = ap.parse_args()

    r = Reader(a.video)
    fps = a.fps or r.fps
    duration = r.total / fps
    poster_frame = a.poster_frame if a.poster_frame is not None else int(round(0.975 * (r.total - 1)))
    poster_path = a.poster_only or a.poster
    if poster_path:
        Path(poster_path).parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(r.get(poster_frame)).save(poster_path, quality=93, subsampling=0)
        print("poster ", poster_path, f"(f{poster_frame} = {poster_frame / fps:.2f}s of {duration:.2f}s)")
    if a.poster_only:
        r.close()
        return

    if a.step:
        frames = [int(round((a.first + k * a.step) * fps)) for k in range(a.samples)]
    else:
        last = a.last if a.last is not None else max(a.first, duration - 0.2)
        n = max(1, a.samples)
        frames = [int(round((a.first + k * (last - a.first) / max(1, n - 1)) * fps)) for k in range(n)]
    frames = [min(r.total - 1, max(0, f)) for f in frames]
    extra = sorted({int(x) for x in a.add_frames.split(",") if x.strip()})
    extra = [min(r.total - 1, max(0, f)) for f in extra]
    cells = sorted(set(frames) | set(extra))
    if a.sheet_max and len(cells) > a.sheet_max:
        idx = [round(i * (len(cells) - 1) / (a.sheet_max - 1)) for i in range(a.sheet_max)]
        cells = sorted({cells[i] for i in idx} | set(extra))
    cw, ch = (int(x) for x in a.cell.lower().split("x"))
    pad, label_h = 6, 26
    rows = (len(cells) + a.cols - 1) // a.cols
    W = a.cols * cw + (a.cols + 1) * pad
    H = rows * (ch + label_h) + (rows + 1) * pad
    sheet = Image.new("RGB", (W, H), (10, 10, 10))
    d = ImageDraw.Draw(sheet)
    font = load_font(16)
    for i, n in enumerate(cells):
        im = Image.fromarray(r.get(n)).resize((cw, ch), Image.LANCZOS)
        x = pad + (i % a.cols) * (cw + pad)
        y = pad + (i // a.cols) * (ch + label_h + pad)
        sheet.paste(im, (x, y))
        label = f"f{n:04d}  {n / fps:5.2f}s" + (f"  {a.add_label}" if n in extra else "")
        d.text((x + 4, y + ch + 3), label, fill=(215, 215, 215), font=font)
    out = a.contact or "contact_sheet.jpg"
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=88)
    r.close()
    print("contact", out, f"({len(cells)} cells, {sheet.size[0]}x{sheet.size[1]})")


if __name__ == "__main__":
    main()
