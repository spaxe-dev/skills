# Rendering and delivery — encodes, previews, chunks, verification, playback

What leaves the building: a plain MP4 that plays in browsers, phones and any working player, plus a log that
proves it. Recipes below are the house defaults; worked-example measurements are labelled **example**.

---

## 1. Delivery format (default)

| property | default |
|---|---|
| container | MP4 (ISO-BMFF, `isom/iso2/avc1/mp41`), **faststart** (index atom before media data) |
| video | H.264/AVC `avc1`, High profile, yuv420p 8-bit 4:2:0, progressive, SAR 1:1, DAR 16:9 |
| colour | `bt709` primaries / transfer / matrix, **tv** range |
| rate | constant frame rate: `r_frame_rate == avg_frame_rate == FPS/1` (e.g. 30/1); frame count = `TOTAL` |
| picture | project resolution (1080p base; letterbox band for footage, full-frame cards) |
| audio | AAC-LC, 48 kHz stereo, 320 kb/s (mux of `audio_mix.wav`) |
| loudness | target integrated (default −14.0 LUFS), LRA ≈ 5–6, true peak ≤ −1.0 dBTP after AAC |
| examples | B&W ~25 Mb/s / 108 MB; accent-ink type ~34 Mb/s / 146 MB; colour ~26 Mb/s / 111 MB; ink + colour block ~27 Mb/s / 118 MB; 720p preview ~16.5 Mb/s / 72 MB |

Bitrate follows resolution, grain, colour type and content; never promise a specific MB. Level 5.0 is simply what
x264 `preset slow` + the bitrate landed on for 1080p grain — standard for browsers and desktop/phone decoders. If
a target hardware decoder demands a lower level, constrain with `-profile:v high -level 4.1` **and re-verify**
decode and quality.

---

## 2. Engine CLI patterns

```bash
export FONTCONFIG_FILE=/dev/null           # silence fontconfig; use the project venv

python edit_bw.py --preview                 # small fast picture preview (e.g. 960x540, no audio)
python edit_bw.py --stills 612,752,882,967  # full-res RGB frames -> work/.../stills/
python edit_bw.py --sheet "349,358,376,384" # labelled contact sheet
python edit_bw.py --blocks                  # mid-frame of every block, 3 columns

# one-pass full render (writes a video-only master plus audio and muxes, depending on your CLI)
python edit_bw.py --render work/edit/master.mp4 --crf 20 --preset slow
# resumable chunk (GLOBAL frame numbers; --start inclusive, --stop exclusive)
python edit_bw.py --chunk work/edit/chunks/c2.mp4 --start 414 --stop 594 --crf 20 --preset slow
# ink-type variant: same commands + --ink (RGB24 input instead of gray)
python edit_bw.py --chunk work/ink/chunks/c2.mp4 --start 414 --stop 594 --crf 20 --preset slow --ink
```

Chunk/render calls in the reference pipeline use CRF 20 preset slow chunks (`-threads 6 -x264-params
rc-lookahead=20:sync-lookahead=0`, GOP 60, keyint_min 1, sc_threshold 0, bf 2), then a final CRF 23 encode (§4).
A new master or variant should skip chunks and render once at CRF 23 (§3, §5).

---

## 3. Exact delivery encode

```bash
ffmpeg -y -hide_banner -v error \
  -i work/edit/video_crf20.mp4 -an \
  -c:v libx264 -preset slow -crf 23 -pix_fmt yuv420p -r 30 -fps_mode cfr \
  -g 60 -keyint_min 1 -sc_threshold 0 -bf 2 -threads 4 \
  -x264-params rc-lookahead=16:sync-lookahead=0 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv \
  -movflags +faststart work/edit/final_only.mp4
```

- `-r 30 -fps_mode cfr` guarantees constant frame rate even if the input has odd timestamps.
- `-g 60 -keyint_min 1 -sc_threshold 0 -bf 2` → keyframe every 2 s, no scene-cut insertion, 2 B-frames:
  deterministic GOP for scrubbing/streaming.
- `-movflags +faststart` moves the moov atom to the front.
- `-threads 4` keeps memory modest; `rc-lookahead=16:sync-lookahead=0` matches the reference recipe.
- Input is video only; audio is muxed separately so every master shares one audio encode.

**Mux (video copy + AAC 320k):**

```bash
ffmpeg -y -hide_banner -v error \
  -i work/edit/final_only.mp4 -i work/edit/audio_mix.wav \
  -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 320k -ar 48000 -ac 2 \
  -movflags +faststart -shortest out/<deliverable>.mp4
```

- `-map 0:v:0 -map 1:a:0` prevents stray streams; `-c:v copy` keeps the video bitstream untouched.
- Identical AAC settings across masters → identical decoded-audio MD5.
- `-movflags +faststart` again (muxing rewrites the container); `-shortest` trims to the shorter stream.
- Optional clean metadata: `-map_metadata -1 -metadata title="…"`.

For non-30 rates, change `-r`/`-g` accordingly (GOP = 2 × FPS). For a different delivery codec, update the
verifier arguments and re-run the battery.

---

## 4. Chunks vs single pass

**Chunked pipeline (resumable; historical default):**

```bash
# five ranges, e.g. c0 0-210, c1 210-414, c2 414-594, c3 594-839, c4 839-1026
for r in "c0 0 210" "c1 210 414" "c2 414 594" "c3 594 839" "c4 839 1026"; do
  set -- $r; python edit_bw.py --chunk work/edit/chunks/$1.mp4 --start $2 --stop $3 --crf 20 --preset slow
done
cd work/edit/chunks && printf "file 'c0.mp4'\nfile 'c1.mp4'\nfile 'c2.mp4'\nfile 'c3.mp4'\nfile 'c4.mp4'\n" > list.txt && cd -
ffmpeg -y -f concat -safe 0 -i work/edit/chunks/list.txt -c copy -movflags +faststart work/edit/video_crf20.mp4
# then the delivery encode (§3) and mux
```

- A chunk is valid only for the **exact engine state** that produced it. Keep each chunk's frame count
  (`ffprobe -count_frames`). When re-rendering a section, re-render every chunk that touches the changed range.
- **Never reuse a chunk after a timeline edit that shifts later blocks.** This is how a colour-swap experiment went
  17 frames out of sync at its swap boundary (see [timeline-and-sync.md](timeline-and-sync.md) §7). If in doubt,
  ignore chunks and do a single pass.
- `concat -c copy` requires identical codec parameters across chunks (same encoder settings, size, pixel format).
  Mixed parameters fail or produce broken timestamps.
- After concat verify: frame count, uniform PTS spacing (1/FPS), then the full review.

**Single pass (preferred for any new master or variant):** one Python process loops `f = 0…TOTAL-1` in order,
writes raw RGB24 / gray frames into ffmpeg's stdin with the delivery settings, then muxes. First generation, no
stale chunks, faster than a two-stage encode. Launch detached and log progress + ETA:

```python
cmd = ["ffmpeg", "-y", "-hide_banner", "-v", "error",
       "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
       "-vf", "scale=in_range=full:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1,"
              "setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709",
       "-c:v", "libx264", "-preset", "slow", "-crf", "23", "-pix_fmt", "yuv420p",
       "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
       "-r", str(FPS), "-fps_mode", "cfr", "-g", "60", "-keyint_min", "1", "-sc_threshold", "0",
       "-bf", "2", "-threads", "4", "-x264-params", "rc-lookahead=16:sync-lookahead=0",
       "-movflags", "+faststart", str(video_only)]
proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for f in range(TOTAL):                        # explicit TOTAL; assert sum(block.n) == TOTAL first
    frame = render_swapped(f) if in_swap_range(f) else render_base(f)   # (H,W,3) uint8 RGB or (H,W) gray
    proc.stdin.write(frame.tobytes())
proc.stdin.close(); assert proc.wait() == 0
# mux: ffmpeg -i video_only.mp4 -i audio_mix.wav … (§3)
```

Typical speed: ~0.35–0.6 s/frame at 1080p in Python/numpy/OpenCV on a 16 GB desktop → ~6–10 min for 1,000 frames,
peak RSS ~1 GB. A 720p preview (re-encoded from an approved master) takes ~1.5 min.

**Detached run pattern** (survives tool timeouts; a tool kill otherwise kills plain `nohup … &` children):

```bash
setsid nohup bash -c 'cd <root> && FONTCONFIG_FILE=/dev/null .venv/bin/python work/.../render_x.py \
  > work/.../render_x.log 2>&1; echo EXIT:$? >> work/.../render_x.log' >/dev/null 2>&1 < /dev/null &
```

Poll the log occasionally (not in a tight loop); read `EXIT:` and the final line.

---

## 5. Previews (the iteration tool)

Preview at the size the reviewer asks for (a common standing rule: **720p only** for previews, so the final 1080p
master stays special).

Variant preview without touching chunks:

1. Open the approved reference master; assert `TOTAL` frames.
2. For every frame `f`: read the master frame; if `f` is in the swap range, ignore it and render the variant frame
   instead; resize to preview size (`cv2.resize(rgb, (1280,720), interpolation=cv2.INTER_AREA)`); write RGB24 to
   ffmpeg stdin.
3. Encode preview size: `-preset slow -crf 18`, same colour `-vf`/bt709 flags, `-r FPS -fps_mode cfr`.
4. Mux the same `audio_mix.wav` with the same AAC 320k command.
5. Verify: `audit_swap.py preview.mp4 master.mp4 --changed <range> --skip-search` (expect shift-0 mean ≈ 1/255 on
   unchanged frames; changed frames diff > 1) and `review.py` at the preview size.

Why reading the approved master is right for a preview: every non-swapped frame is the approved picture (no
stale-chunk risk, no re-render time); the single downscale loss is acceptable for look approval. For the
**master**, render from the engine — never upscale or re-encode the preview.

Packaging: link the preview file, show a labelled strip (B&W neighbour → swapped frames → next block → following
blocks) and state the numbers (resolution, size, audio MD5, alignment/chroma audit). Keep the preview in `out/`
after approval if useful (`…_preview_720p.mp4`), or move it to `work/.../` when superseded; never leave broken
experiments in `out/`.

---

## 6. Colour-block master recipe (generic)

```
SWAP_F0, SWAP_F1 = <first>, <last>          # the whole swapped block, inclusive
COLOUR_BG = [...per-item saturated clips...]
SAT_BOOST = 1.20

def main():
    for f in range(TOTAL):
        frame = colour_block_frame(f) if SWAP_F0 <= f <= SWAP_F1 else render_base(f)
        pipe frame.tobytes() to ffmpeg (delivery encode)  -> video_only.mp4
    mux with audio_mix.wav (AAC 320k)                     -> out/<variant>.mp4
```

- `colour_block_frame` = colour band (colour grade + echo/flash + scrim + saturation lift), zeroed RGB plate (bars
  black), type/graphics drawn on a canvas in the variant ink, `finish_rgb(grain=…)` — see
  [engine-components.md](engine-components.md) §10.
- After render: assets script (poster + contact sheet with the swapped frames added and labelled), `audit_swap.py`
  against the reference master, `verify_master.py`, `review.py`.
- Worked example: 117,711,568 B; 1026 f; 34.2 s; High@L5.0 ~27.2 Mb/s; audio MD5 shared; −14.0 / 5.6 / −1.8;
  non-orbit shift-0 diff mean 1.20 max 1.48; block chroma 27–108 vs neighbours 0.5–3.7; bars spread ≤ 1.3.

---

## 7. The verification battery

Run on the **delivered file** (decoded), never on the WAV or an intermediate.

### 7.1 `scripts/verify_master.py` (this skill)

```bash
python scripts/verify_master.py out/master.mp4 --frames TOTAL --seconds DUR --size 1920x1080 \
  --audio-md5 <32-hex> --lufs -14.0 --lra 5.6 --tp -1.8 --json work/verify.json
```

Checks: faststart/atom tiling, codec/profile/pix_fmt/size, bt709/tv, CFR, decoded frame count, duration, AAC
48k stereo, start 0, `-xerror` decode, packet cadence (worst |Δ−1/fps| ≤ 5 ms), packet count, decoded-audio MD5,
LUFS/LRA/true-peak. Exit 0 = pass. Pass only the optional flags you know; defaults assume the §1 format.

### 7.2 `scripts/audit_swap.py` (this skill) — for any variant

```bash
python scripts/audit_swap.py out/variant.mp4 out/reference_master.mp4 \
  --changed <a-b> --chroma <a-b> --json work/audit.json
```

Prints unchanged-frame shift-0 diff stats, changed-frame diffs, shift-search results, and per-frame chroma/bars
(picture chroma, % > 25, bar lum/spread, left-region chroma). `--bar-frac` changes the band geometry. Exit 0 =
alignment, change scope, bars OK.

### 7.3 Cinetic `review.py` (structure + A/V + sheets)

```bash
rm -rf work/review_x
.venv/bin/python ~/.agents/skills/cinetic-studio/scripts/review.py out/master.mp4 \
  --out work/review_x --fps 30 --size 1920x1080 --seconds 34.2 --web --auto --max-peak -1
python - <<'PY'
import json; r = json.load(open("work/review_x/report.json")); i = r["inspect"]
print(r["errors"], r["frames"], r["seconds"], r["fps"], r["dimensions"])
print("irregular", i["irregular_timestamps"], "doubled", i["possible_doubled_frames"],
      "low-motion", i["low_motion_runs"], "near-solid", i["near_solid_runs"])
print("flashes", len(i["local_flashes_xy"]), "largest", i["largest_changes"]); print(r["audio"])
PY
```

Expect `errors: []`, frame count = TOTAL, expected duration/fps/dimensions, empty irregular/doubled/low-motion,
near-solid only the intended fade, A/V offset 0.0 ms, loudness at target. **Inspect every local flash candidate
and largest change and know what caused each** (hard cuts, handheld, zoom punch, flash entries, swapped-block
boundary). If `review.py` reports a real issue (doubled frames, irregular timestamps, unexpected low-motion run,
errors), fix the encode — do not ship around it.

### 7.4 `tempo.py` (pace)

```bash
.venv/bin/python ~/.agents/skills/cinetic-studio/scripts/tempo.py out/master.mp4 --out work/pace_x.json
```

Reports median changed area, % of pairs changing ≥ 8 %, < 1 %, quiet runs and the strongest passage. Treat values
as sanity bands, not targets: look for > 5 % of pairs under 1 % (dead film) or quiet runs where motion is intended.
Worked example: B&W median 33 %, ≥ 8 % in 94.8 %, < 1 % 0.0 %; colour median 41.6 %, ≥ 8 % 97.0 %.

### 7.5 `ffprobe` one-liner

```bash
ffprobe -v error -count_frames -show_entries \
  format=duration,size,bit_rate,start_time:stream=index,codec_name,profile,level,width,height,pix_fmt,\
r_frame_rate,avg_frame_rate,time_base,nb_read_frames,color_range,color_space,color_transfer,color_primaries,\
sample_rate,channels,bit_rate -of default=nw=1 out/master.mp4
```

### 7.6 Visual proof

- **Full-res stills:** poster frame, mid-frame of every block, every swapped frame checked at 100 % at least once.
- **Native-cadence strips** through every transition (swapped block ± neighbours and the following blocks, card
  runs, the ending). Strips are labelled `fNNNN  ss.sss` and may carry the measured chroma.
- **Before/after sheet** for bug fixes: old vs new at the same frames.
- Look even when numbers say fine — chroma can be present while a clip still reads grey; the eye decides.

---

## 8. Assets: poster and contact sheet

`scripts/make_assets.py`:

```bash
python scripts/make_assets.py out/master.mp4 \
  --poster out/<name>_poster.jpg --contact out/<name>_contact_sheet.jpg \
  --add-frames 527,533,537,540 --add-label "SWAP (colour)"
```

- **Poster:** one full-res frame of the final lockup (or a chosen hero frame), JPEG quality 93, 4:4:4
  (`subsampling=0`). Default frame = the frame at ~97.5 % of the film; pass `--poster-frame N` to choose.
- **Contact sheet:** evenly spaced samples across the film (default 36 cells, 4 columns, 480×270, label
  `fNNNN  SS.SSs`; or `--first/--step` for fixed spacing). For a variant, **inject the swapped frames**
  (`--add-frames`) and label them — a regular grid can jump straight over a short block.
- Naming: `out/<name>_poster.jpg`, `out/<name>_contact_sheet.jpg`; proof strips in `work/.../` with descriptive
  names (`<variant>_strip.jpg`, `bug_vs_fixed_strip.jpg`).
- Check the assets visually before linking: poster readable, labels correct, no accidental B&W frames in a
  colour sheet.

---

## 9. Documenting a delivery

Every master/variant gets, in the shared README (and credits when it adds footage/looks):

1. **Cuts table row:** name, file link, format (`1920 × 1080 (16:9, band active picture) · 30 fps · duration · size`),
   one-sentence look.
2. **Section:** what it is; what is in it (differences from the reference); verification numbers (bytes, frames,
   seconds, codec, bitrate, audio MD5, LUFS/LRA/TP, review errors, alignment/chroma numbers); assets paths;
   bug-fix notes.
3. **Rebuild commands:** exact commands for render, assets, audit.
4. **Credits:** footage sources, fonts, component credits, rights notes.
5. **Honest limits:** source artefacts in footage (e.g. original broadcast HUD tags), illustrative pictures for
   abstract claims, uncleared music.

When a README is shared with other people/agents: re-read before editing, touch only your sections, make targeted
edits.

---

## 10. Playback: "codec unsupported" and other non-problems

- The file is standard H.264/AAC MP4. If a player rejects it, run `verify_master.py` and
  `ffmpeg -v error -xerror -i file -f null -` first. If those pass, the player is the problem.
- Real case: a Linux VLC 3.0.24 (Arch split packages) had `vlc-plugin-dav1d`, `-vpx`, `-faad2`, `-mpg123` … but
  **not `vlc-plugin-ffmpeg`**, so it had no H.264 decoder and failed with `Codec 'h264' is not supported` on every
  H.264 file, including approved masters and 720p previews. Diagnose:
  `cvlc -I dummy --vout=dummy --aout=dummy --play-and-exit -vv file 2>&1 | grep -i "decoder\|codec"` (if it fails
  on every H.264 file, it is the player). Fix: install the player's FFmpeg plugin (Arch: `sudo pacman -S
  vlc-plugin-ffmpeg`, 83 KiB). Never change the delivery codec to satisfy a broken player.
- Browser/Electron players decode H.264/AAC directly — quickest way to confirm playability.
- No re-encode is needed to "fix" a file whose `verify_master.py` passes.

---

## 11. Delivery checklist (before saying "done")

- [ ] Timeline invariants asserted; block table printed and diffed against the previous pass.
- [ ] Engine files saved; rebuild commands written; no chunk reused across a timeline change.
- [ ] Master rendered in one pass at delivery settings; muxed with the shared `audio_mix.wav` AAC 320k.
- [ ] `verify_master.py` PASS (atoms, codec, size, CFR, frames, duration, decode, cadence, MD5, loudness).
- [ ] `review.py` `errors: []`, A/V offset 0.0 ms; flash candidates / largest changes understood.
- [ ] `audit_swap.py` PASS vs reference master (shift 0, scope, bars, chroma) for variants.
- [ ] Full-res stills and native-cadence strips through every change looked at.
- [ ] Poster + contact sheet generated from this master and opened.
- [ ] README row/section, rebuild commands, credits updated; broken/superseded files moved out of `out/`.
- [ ] Approved predecessors untouched (same size + mtime; audio MD5 equal).
- [ ] Reply states: file link, what changed, proof strip, numbers, what was not verified.
