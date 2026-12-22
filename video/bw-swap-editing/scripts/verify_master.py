#!/usr/bin/env python3
"""Verify a rendered delivery master from the decoded file (stdlib + ffmpeg/ffprobe only).

Checks
  1. container atoms: index atom (moov) before media data (mdat) = faststart; atoms tile the file
  2. video stream: codec/profile/pixel format/dimensions/colour tags (defaults: h264 High, yuv420p, bt709/tv),
     constant frame rate at --fps, expected frame count and duration
  3. audio stream: AAC 48 kHz stereo
  4. full decode with -xerror (no corrupt packets / frames)
  5. packet cadence: every PTS delta == 1/fps (no gaps, no duplicates)
  6. decoded-audio MD5 (prove "same audio" across every master sharing a mix)
  7. EBU R128: integrated LUFS, LRA, true peak (ffmpeg ebur128=peak=true)

Usage (FLAGS below are optional; only pass the ones you want enforced)
  python verify_master.py out/master.mp4 --frames FLAGS --seconds FLAGS --size WxH \
      --audio-md5 <32-hex> --lufs -14.0 --lra 5.6 --tp -1.8 --json work/verify.json
  python verify_master.py out/master.mp4 --json work/verify.json
  python verify_master.py out/master.mp4 --fps 24 --codec hevc --profile Main --pix-fmt yuv420p10le \
      --size 3840x2160 --skip-colour-check --tp -1.0

Exit code 0 = every check passed, 1 = at least one failure. No third-party Python packages.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import subprocess
import sys
from pathlib import Path


def run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, errors="replace")


def atoms(path: Path) -> list[tuple[str, int, int]]:
    """Top-level ISO-BMFF atoms: (type, offset, size)."""
    out: list[tuple[str, int, int]] = []
    total = path.stat().st_size
    with path.open("rb") as f:
        pos = 0
        while pos + 8 <= total and len(out) < 32:
            f.seek(pos)
            head = f.read(16)
            size, typ = struct.unpack(">I4s", head[:8])
            if size == 1:                      # 64-bit largesize
                size = struct.unpack(">Q", head[8:16])[0]
            elif size == 0:                    # runs to EOF
                size = total - pos
            if size < 8:
                break
            out.append((typ.decode("latin1"), pos, size))
            pos += size
    return out


def probe(path: Path) -> dict:
    r = run(["ffprobe", "-v", "error", "-count_frames", "-show_entries",
             "format=format_name,duration,size,bit_rate,start_time:"
             "stream=index,codec_type,codec_name,profile,level,width,height,pix_fmt,"
             "r_frame_rate,avg_frame_rate,time_base,nb_read_frames,nb_frames,"
             "color_range,color_space,color_transfer,color_primaries,sample_rate,channels,"
             "sample_aspect_ratio,display_aspect_ratio,bit_rate",
             "-of", "json", str(path)])
    if r.returncode != 0:
        raise SystemExit(f"ffprobe failed: {r.stderr.strip()}")
    return json.loads(r.stdout)


def pts_deltas(path: Path) -> list[float]:
    r = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
             "packet=pts_time", "-of", "csv=p=0", str(path)])
    pts = sorted(float(x) for x in r.stdout.split() if x.strip() and x.strip() != "N/A")
    return [pts[i] - pts[i - 1] for i in range(1, len(pts))]


def decoded_audio_md5(path: Path) -> str:
    r = run(["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:a:0", "-f", "md5", "-"])
    m = re.search(r"MD5=([0-9a-f]{32})", r.stdout + r.stderr)
    return m.group(1) if m else ""


def ebur128(path: Path) -> dict:
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-filter_complex",
             "ebur128=peak=true", "-f", "null", "-"])
    txt = r.stderr
    i = re.search(r"I:\s+(-?\d+(?:\.\d+)?)\s+LUFS", txt[txt.rfind("Integrated loudness"):])
    lra = re.search(r"LRA:\s+(-?\d+(?:\.\d+)?)\s+LU", txt[txt.rfind("Loudness range"):])
    tp = re.search(r"Peak:\s+(-?\d+(?:\.\d+)?)\s+dBFS", txt[txt.rfind("True peak"):])
    return {
        "integrated_lufs": float(i.group(1)) if i else None,
        "lra": float(lra.group(1)) if lra else None,
        "true_peak_dbtp": float(tp.group(1)) if tp else None,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("master", type=Path)
    ap.add_argument("--frames", type=int, default=None, help="expected decoded video frame count")
    ap.add_argument("--fps", type=float, default=30.0)
    ap.add_argument("--seconds", type=float, default=None, help="expected duration (tolerance 0.05 s)")
    ap.add_argument("--size", default=None, help="WxH, e.g. 1920x1080")
    ap.add_argument("--codec", default="h264")
    ap.add_argument("--profile", default="High")
    ap.add_argument("--pix-fmt", default="yuv420p")
    ap.add_argument("--audio-md5", default=None, help="expected decoded-audio MD5")
    ap.add_argument("--lufs", type=float, default=None, help="expected integrated LUFS (tolerance 0.2)")
    ap.add_argument("--lra", type=float, default=None, help="expected LRA (tolerance 0.5)")
    ap.add_argument("--tp", type=float, default=-1.0, help="minimum allowed true peak ceiling: true peak must be <= this")
    ap.add_argument("--max-cadence-dev", type=float, default=0.005, help="max |delta - 1/fps| seconds")
    ap.add_argument("--skip-colour-check", action="store_true", help="do not require bt709/tv tags")
    ap.add_argument("--json", type=Path, default=None)
    a = ap.parse_args()

    if not a.master.exists():
        raise SystemExit(f"missing {a.master}")
    rows: list[tuple[str, bool, str]] = []

    def check(name: str, ok: bool, detail: str) -> None:
        rows.append((name, bool(ok), detail))

    # 1. atoms -----------------------------------------------------------------
    at = atoms(a.master)
    types = [t for t, _, _ in at]
    order_ok = "moov" in types and "mdat" in types and types.index("moov") < types.index("mdat")
    size_ok = True
    pos = 0
    for _, off, sz in at:
        size_ok &= (off == pos) and sz >= 8
        pos += sz
    size_ok &= pos == a.master.stat().st_size
    check("faststart (moov before mdat)", order_ok, f"atoms={[(t, s) for t, _, s in at]}")
    check("atom sizes tile the file exactly", size_ok, f"end={pos} file={a.master.stat().st_size}")

    # 2. streams ---------------------------------------------------------------
    info = probe(a.master)
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    au = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    if not v or not au:
        raise SystemExit("missing video or audio stream")
    fmt = info["format"]
    check("video codec", v.get("codec_name") == a.codec, f"{v.get('codec_name')} profile={v.get('profile')} level={v.get('level')}")
    check("video profile", (v.get("profile") or "").lower() == a.profile.lower(), v.get("profile", ""))
    check("pixel format", v.get("pix_fmt") == a.pix_fmt, v.get("pix_fmt", ""))
    if a.size:
        ew, eh = (int(x) for x in a.size.lower().split("x"))
        check("dimensions", v.get("width") == ew and v.get("height") == eh, f"{v.get('width')}x{v.get('height')} (want {a.size})")
    if not a.skip_colour_check:
        check("colour tags bt709/tv",
              v.get("color_space") == "bt709" and v.get("color_transfer") == "bt709"
              and v.get("color_primaries") == "bt709" and v.get("color_range") == "tv",
              f"{v.get('color_space')}/{v.get('color_transfer')}/{v.get('color_primaries')}/{v.get('color_range')}")
    fr = v.get("r_frame_rate") or "0/1"
    ar = v.get("avg_frame_rate") or "0/1"

    def _fps(s: str) -> float:
        try:
            n, d = s.split("/")
            return float(n) / float(d or 1)
        except Exception:
            return 0.0

    check("constant frame rate", ar == fr and abs(_fps(fr) - a.fps) < 1e-6, f"r={fr} avg={ar} (want {a.fps})")
    nframes = int(v.get("nb_read_frames") or 0)
    if a.frames:
        check("decoded frame count", nframes == a.frames, f"{nframes} (want {a.frames})")
    dur = float(fmt.get("duration", 0))
    if a.seconds:
        check("duration", abs(dur - a.seconds) <= 0.05, f"{dur:.6f} s (want {a.seconds})")
    check("audio codec", au.get("codec_name") == "aac" and au.get("sample_rate") == "48000" and au.get("channels") == 2,
          f"{au.get('codec_name')} {au.get('profile')} {au.get('sample_rate')} Hz {au.get('channels')} ch")
    check("A/V start at 0", fmt.get("start_time") == "0.000000", f"format start_time={fmt.get('start_time')}")

    # 3. full decode -----------------------------------------------------------
    r = run(["ffmpeg", "-v", "error", "-xerror", "-i", str(a.master), "-f", "null", "-"])
    check("full decode (-xerror)", r.returncode == 0 and not r.stderr.strip(), (r.stderr.strip().splitlines() or ["clean"])[0][:160])

    # 4. cadence ---------------------------------------------------------------
    d = pts_deltas(a.master)
    target = 1.0 / a.fps
    worst = max((abs(x - target) for x in d), default=0.0)
    check("packet cadence (PTS deltas)", len(d) >= 1 and worst <= a.max_cadence_dev,
          f"{len(d) + 1} packets, worst |delta-1/fps|={worst * 1000:.3f} ms")
    if a.frames:
        check("packet count == frames", len(d) + 1 == a.frames, f"{len(d) + 1} packets")

    # 5. audio MD5 -------------------------------------------------------------
    md5 = decoded_audio_md5(a.master)
    if a.audio_md5:
        check("decoded-audio MD5", md5 == a.audio_md5.lower(), f"{md5} (want {a.audio_md5.lower()})")
    else:
        rows.append(("decoded-audio MD5", True, md5))

    # 6. loudness --------------------------------------------------------------
    e = ebur128(a.master)
    if a.lufs is not None:
        check("integrated loudness", e["integrated_lufs"] is not None and abs(e["integrated_lufs"] - a.lufs) <= 0.2,
              f"{e['integrated_lufs']} LUFS (want {a.lufs})")
    if a.lra is not None:
        check("loudness range", e["lra"] is not None and abs(e["lra"] - a.lra) <= 0.5,
              f"{e['lra']} LU (want {a.lra})")
    check("true peak ceiling", e["true_peak_dbtp"] is not None and e["true_peak_dbtp"] <= a.tp,
          f"{e['true_peak_dbtp']} dBTP (max {a.tp})")

    # report -------------------------------------------------------------------
    failed = [r for r in rows if not r[1]]
    for name, ok, detail in rows:
        print(f"[{'PASS' if ok else 'FAIL'}] {name:32s} {detail}")
    print(f"\n{'PASS' if not failed else 'FAIL'}  {a.master.name}: {len(rows) - len(failed)}/{len(rows)} checks, "
          f"{nframes} frames, {dur:.3f} s, {a.master.stat().st_size:,} bytes")
    report = {
        "file": str(a.master), "bytes": a.master.stat().st_size, "frames": nframes, "seconds": dur,
        "video": {k: v.get(k) for k in ("codec_name", "profile", "level", "pix_fmt", "width", "height",
                                         "r_frame_rate", "avg_frame_rate", "color_range", "color_space",
                                         "color_transfer", "color_primaries", "bit_rate")},
        "audio": {k: au.get(k) for k in ("codec_name", "profile", "sample_rate", "channels", "bit_rate")}
        | {"decoded_md5": md5} | e,
        "atoms": [{"type": t, "offset": o, "size": s} for t, o, s in at],
        "checks": [{"name": n, "ok": ok, "detail": d} for n, ok, d in rows],
        "passed": not failed,
    }
    if a.json:
        a.json.parent.mkdir(parents=True, exist_ok=True)
        a.json.write_text(json.dumps(report, indent=1))
        print("report ->", a.json)
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
