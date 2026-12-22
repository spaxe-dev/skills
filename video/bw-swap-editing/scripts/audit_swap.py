#!/usr/bin/env python3
"""Audit a LOOK VARIANT against its reference master, frame by frame.

Answers the three questions that "it looks fine" cannot:
  1. ALIGNMENT — does every frame outside the intended swap range sit at the same frame index (shift 0)?
     (A single stale chunk silently shifts everything after it - this catches that.)
  2. CHANGE SCOPE — which frames actually differ from the reference, and by how much?
  3. COLOUR SCOPE — on the swapped range, how colourful is the picture area, and do the letterbox bars
     stay neutral black (no colour bleeding into the bars)?

Usage
  python audit_swap.py VARIANT.mp4 REFERENCE.mp4 --changed 525-541 --chroma 518-546 \
      --json work/audit.json
  python audit_swap.py preview_720p.mp4 master_1080p.mp4 --changed 525-541 --skip-search

  --changed   inclusive frame range(s) the variant is SUPPOSED to differ in, e.g. 525-541 or 100-116,900-905
              (default: none -> every frame must match)
  --chroma    inclusive frame range(s) to print colour/bars stats for (use changed range +- neighbours)
  --bar-frac  top/bottom letterbox bar height as a fraction of frame height (default 138/1080 = 2.39:1 in 16:9)
  --search    +-N frame window for the best-match shift search (default 25)
  --skip-search  skip the shift search (faster; still does shift-0 diff + chroma)

Colour stats are normalised to the frame: picture area = inside the letterbox band, right 47 % of the width;
bars = plain rows near the top/bottom edges; left region = dial/type side. Thresholds are scale-free.
Exit 0 = no unexpected shift, no unexpected frame diffs, bars neutral on the chroma range.
Requires: opencv-python (cv2), numpy.  ffmpeg/ffprobe not needed.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

try:
    import cv2
    import numpy as np
except ImportError as e:  # pragma: no cover
    raise SystemExit("needs opencv-python + numpy: pip install opencv-python numpy (%s)" % e)

THUMB = (320, 180)


def parse_ranges(spec: str | None) -> list[tuple[int, int]]:
    out = []
    for part in (spec or "").split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            out.append((int(a), int(b)))
        else:
            out.append((int(part), int(part)))
    return out


def in_ranges(n: int, ranges: list[tuple[int, int]]) -> bool:
    return any(a <= n <= b for a, b in ranges)


def read_all(path: str):
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        raise SystemExit(f"cannot open {path}")
    i = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        yield i, frame
        i += 1
    cap.release()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("variant")
    ap.add_argument("reference")
    ap.add_argument("--changed", default="", help="frame ranges the variant is allowed/expected to differ in")
    ap.add_argument("--chroma", default="", help="frame ranges for the colour/bars audit")
    ap.add_argument("--search", type=int, default=25, help="best-match shift window (+-N frames)")
    ap.add_argument("--skip-search", action="store_true")
    ap.add_argument("--max-diff", type=float, default=4.0, help="max mean |diff| on unchanged frames (0-255 thumbs)")
    ap.add_argument("--max-bar-spread", type=float, default=3.0, help="max mean channel spread on plain bar rows")
    ap.add_argument("--bar-frac", type=float, default=138.0 / 1080.0, help="top/bottom letterbox bar height / frame height")
    ap.add_argument("--json", type=Path, default=None)
    a = ap.parse_args()

    changed = parse_ranges(a.changed)
    chroma_r = parse_ranges(a.chroma)

    # ---- pass 1: thumbnails + colour stats while streaming sequentially -----------------------------
    ref_thumb: dict[int, np.ndarray] = {}
    for n, f in read_all(a.reference):
        ref_thumb[n] = cv2.resize(f, THUMB, interpolation=cv2.INTER_AREA).astype(np.int16)
    var_thumb: dict[int, np.ndarray] = {}
    diff0: dict[int, float] = {}
    chroma: dict[int, dict] = {}
    for n, f in read_all(a.variant):
        t = cv2.resize(f, THUMB, interpolation=cv2.INTER_AREA).astype(np.int16)
        var_thumb[n] = t
        if n in ref_thumb:
            diff0[n] = float(np.abs(ref_thumb[n] - t).mean())
        if in_ranges(n, chroma_r):
            h, w = f.shape[:2]
            rgb = f[:, :, ::-1].astype(np.int16)
            bar = int(round(h * a.bar_frac))                     # letterbox band height
            y0, y1 = bar + int(round(h * 0.055)), h - bar - int(round(h * 0.055))
            pic = rgb[y0:y1, int(round(w * 0.52)):int(round(w * 0.99))]
            sp = pic.max(2) - pic.min(2)
            top_plain = rgb[0:max(1, int(h * 0.05))]
            bot_plain = rgb[int(round(h * 0.95)):h]
            bars = np.concatenate([top_plain.reshape(-1, 3), bot_plain.reshape(-1, 3)], axis=0)
            left = rgb[int(round(h * 0.28)):int(round(h * 0.74)), int(round(w * 0.015)):int(round(w * 0.365))]
            chroma[n] = {
                "pic_chroma": round(float(sp.mean()), 2),
                "pic_frac_gt25": round(float((sp > 25).mean() * 100), 1),
                "bar_lum": round(float(bars.mean()), 2),
                "bar_spread": round(float((bars.max(1) - bars.min(1)).mean()), 2),
                "left_chroma": round(float((left.max(2) - left.min(2)).mean()), 2),
            }

    n_ref, n_var = len(ref_thumb), len(var_thumb)
    print(f"frames: reference {n_ref} | variant {n_var}")
    problems: list[str] = []
    if n_ref != n_var:
        problems.append(f"frame count differs: variant {n_var} vs reference {n_ref}")

    common = [n for n in range(min(n_ref, n_var))]
    unchanged = [n for n in common if not in_ranges(n, changed)]
    changed_n = [n for n in common if in_ranges(n, changed)]

    # ---- 2: shift-0 diff ---------------------------------------------------------------------------
    d_unch = np.array([diff0[n] for n in unchanged]) if unchanged else np.array([0.0])
    over = [n for n in unchanged if diff0[n] > a.max_diff]
    print(f"shift-0 diff vs reference, frames OUTSIDE the changed range ({len(unchanged)} f): "
          f"mean {d_unch.mean():.2f}  max {d_unch.max():.2f}  >{a.max_diff}: {len(over)}")
    if over:
        problems.append(f"{len(over)} unchanged frame(s) exceed max-diff {a.max_diff}: {over[:20]}")
    if changed_n:
        dc = {n: round(diff0[n], 2) for n in changed_n}
        print("changed-range diffs:", dc if len(dc) <= 40 else f"{len(dc)} frames, min {min(dc.values()):.2f} max {max(dc.values()):.2f}")

    # ---- 3: best-match shift search ----------------------------------------------------------------
    wrong_shift = []
    if not a.skip_search and n_ref == n_var:
        # Only frames that fail the shift-0 test need a search: a frame that already matches its own index
        # at <= max_diff cannot be "shifted". (Keeps the search linear instead of O(N*2*search).)
        suspect = [n for n in unchanged if diff0[n] > a.max_diff]
        for n in suspect:
            best = (1e9, 0)
            for m in range(max(0, n - a.search), min(n_ref - 1, n + a.search) + 1):
                d = float(np.abs(ref_thumb[m] - var_thumb[n]).mean())
                if d < best[0]:
                    best = (d, m - n)
            if best[1] != 0:
                wrong_shift.append((n, best[1], round(best[0], 2), round(diff0[n], 2)))
        print(f"shift search (+-{a.search} f): {len(suspect)} unchanged frame(s) differed at shift 0; "
              f"{len(wrong_shift)} of them best-match a different index")
        for row in wrong_shift[:20]:
            print(f"   variant frame {row[0]} best matches reference {row[0] + row[1]} (shift {row[1]:+d}) "
                  f"diff {row[2]} vs own-index {row[3]}")
        if wrong_shift:
            problems.append(f"{len(wrong_shift)} unchanged frame(s) are shifted vs the reference")

    # ---- 4: colour / bars audit --------------------------------------------------------------------
    if chroma:
        print("\nchroma audit  frame | picChroma  frac>25% | barLum barSpread | leftChroma")
        for n in sorted(chroma):
            c = chroma[n]
            tag = " <== changed" if in_ranges(n, changed) else ""
            if len(chroma) <= 64 or n % 2 == 0 or in_ranges(n, changed):
                print(f"   f{n:4d}  {c['pic_chroma']:7.2f}  {c['pic_frac_gt25']:6.1f}%  {c['bar_lum']:6.2f}  {c['bar_spread']:6.2f}  {c['left_chroma']:8.2f}{tag}")
        bad_bar = [n for n, c in chroma.items() if c["bar_spread"] > a.max_bar_spread]
        if bad_bar:
            problems.append(f"letterbox bars not neutral on frames {bad_bar[:12]} (spread > {a.max_bar_spread})")
        if changed_n:
            cin = [chroma[n]["pic_chroma"] for n in chroma if in_ranges(n, changed)]
            cout = [chroma[n]["pic_chroma"] for n in chroma if not in_ranges(n, changed)]
            if cin and cout:
                print(f"   picture chroma: changed-range mean {np.mean(cin):.1f} (min {min(cin):.1f}) "
                      f"vs surroundings mean {np.mean(cout):.1f} (max {max(cout):.1f})")

    print()
    if problems:
        for p in problems:
            print("[FAIL]", p)
    else:
        print("[PASS] alignment, change scope and colour/bars audit clean")
    if a.json:
        a.json.parent.mkdir(parents=True, exist_ok=True)
        a.json.write_text(json.dumps({
            "variant": a.variant, "reference": a.reference, "changed_ranges": changed,
            "frames": {"variant": n_var, "reference": n_ref},
            "unchanged_diff": {"mean": float(d_unch.mean()), "max": float(d_unch.max()),
                               "over_max": over, "max_allowed": a.max_diff},
            "changed_diff": {str(n): round(diff0[n], 3) for n in changed_n},
            "wrong_shift": wrong_shift, "chroma": {str(k): v for k, v in chroma.items()},
            "problems": problems, "passed": not problems,
        }, indent=1))
        print("report ->", a.json)
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
