# Rendering and delivery — encodes, previews, chunks, verification, playback

What leaves the building: a plain MP4 that plays in every browser, phone and working VLC, and a log that proves
it. This file holds the exact commands and the numbers.

---

## 1. Delivery format (what a finished master is)

| property | value |
|---|---|
| container | MP4 (ISO-BMFF, brands `isom/iso2/avc1/mp41`), **faststart** (moov before mdat) |
| video | H.264 / AVC (`avc1`), **High profile, Level 5.0**, yuv420p 8-bit 4:2:0, progressive, SAR 1:1, DAR 16:9 |
| colour | `bt709` primaries / transfer / matrix, **tv** range (in-band H.264 VUI matches) |
| rate | **30/1 fps CFR** (`r_frame_rate == avg_frame_rate == 30/1`), 1026 frames, 34.200 s |
| picture | 1920×1080 canvas; 2.39:1 band (y 138–942) for footage; cards full-frame |
| audio | AAC-LC, 48 kHz stereo, 320 kb/s, 1605 frames, 34.200 s |
| loudness | −14.0 LUFS integrated, LRA ≈ 5–6, true peak ≤ −1.0 dBTP (measured after AAC) |
| reference sizes | B&W 108,205,401 B (108 MB, ~25.0 Mb/s video); red type 145,898,663 B (~146 MB, ~33.8 Mb/s); colour 111,363,430 B (~111 MB, ~25.7 Mb/s); red+colour orbit 117,711,568 B (~118 MB, ~27.2 Mb/s); 720p preview 71,917,511 B (~72 MB, ~16.5 Mb/s) |

Level 5.0 is simply what x264 `preset slow` + the bitrate landed on; it is standard and plays on desktops, phones
and browsers. Only if a target hardware decoder ever demands a lower level, constrain with `-profile:v high
-level 4.1` **and re-verify** decode and quality.

---

## 2. Engine render entry points (`bw_fx.py`)

```bash
export FONTCONFIG_FILE=/dev/null        # silence fontconfig; use the project .venv

python bw_fx.py --preview               # 960x540 CRF 24 veryfast picture -> work/bwfx/preview.mp4 (no audio)
python bw_fx.py --stills 612,752,882,967,1000        # full-res RGB frames -> work/bwfx/stills/
python bw_fx.py --sheet "349,358,372,376,383,384,525,541,542,559,576"   # labelled contact sheet
python bw_fx.py --blocks                # mid-frame of every block, 3 columns -> work/bwfx/blocks_*.jpg

# one-pass full 1080p render (writes work/bwfx/master.mp4, builds audio_mix.wav, muxes)
python bw_fx.py --render work/bwfx/master.mp4 --crf 20 --preset slow
# resumable chunk (global frame numbers; --start inclusive, --stop exclusive)
python bw_fx.py --chunk work/bwfx/chunks/c2.mp4 --start 414 --stop 594 --crf 20 --preset slow
# red-type variant: same commands + --red-fonts (RGB24 input instead of gray)
python bw_fx.py --chunk work/redfx/chunks/c2.mp4 --start 414 --stop 594 --crf 20 --preset slow --red-fonts
```

`--chunk`/`--render` use CRF 20 preset slow chunks in the SEVEN. pipeline (`-threads 6 -x264-params
rc-lookahead=20:sync-lookahead=0`, GOP 60, keyint_min 1, sc_threshold 0, bf 2), then a final CRF 23 re-encode
(section 4). A fresh master of an approved look should skip the chunks and render once at CRF 23 (section 5).

---

## 3. Exact delivery encode (matching the SEVEN. masters)

```bash
ffmpeg -y -hide_banner -v error \
  -i work/bwfx/video_crf20.mp4 -an \
  -c:v libx264 -preset slow -crf 23 -pix_fmt yuv420p -r 30 -fps_mode cfr \
  -g 60 -keyint_min 1 -sc_threshold 0 -bf 2 -threads 4 \
  -x264-params rc-lookahead=16:sync-lookahead=0 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv \
  -movflags +faststart work/bwfx/final_only.mp4
```

- `-r 30 -fps_mode cfr` guarantees constant frame rate even if the input has odd timestamps.
- `-g 60 -keyint_min 1 -sc_threshold 0 -bf 2` → a keyframe every 2 s, no scene-cut insertion, 2 B-frames
  (deterministic GOP for scrubbing).
- `-movflags +faststart` moves the moov atom in front (required for instant playback and for our atom check).
- `-threads 4` keeps memory modest. `rc-lookahead=16:sync-lookahead=0` matches the decoder-friendly lookahead.
- The input is **video only**; audio is muxed separately so the same audio encode can be shared by every master.

**Mux (video copy + AAC 320k):**

```bash
ffmpeg -y -hide_banner -v error \
  -i work/bwfx/final_only.mp4 -i work/bwfx/audio_mix.wav \
  -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 320k -ar 48000 -ac 2 \
  -movflags +faststart -shortest out/seven_bw_fx_cut.mp4
```

- `-map 0:v:0 -map 1:a:0` prevents stray streams; `-c:v copy` keeps the encoded picture bit-identical.
- AAC settings identical across masters → identical decoded-audio MD5 (`95b45d7c3cad5d0b87094502f8d89792`).
- `-movflags +faststart` again on the muxed file (muxing rewrites the container).
- `-shortest` trims to the shorter stream (both are 34.2 s; AAC ends at 34.2).
- Optional metadata for clean deliverables: `-map_metadata -1 -metadata title="SEVEN."`.

---

## 4. Chunks vs single pass

**Chunked pipeline (used for the iterative masters):**

```bash
# ranges: c0 0-210, c1 210-414, c2 414-594, c3 594-839, c4 839-1026
for r in "c0 0 210" "c1 210 414" "c2 414 594" "c3 594 839" "c4 839 1026"; do
  set -- $r; python bw_fx.py --chunk work/bwfx/chunks/$1.mp4 --start $2 --stop $3 --crf 20 --preset slow
done
cd work/bwfx/chunks && printf "file 'c0.mp4'\nfile 'c1.mp4'\nfile 'c2.mp4'\nfile 'c3.mp4'\nfile 'c4.mp4'\n" > list.txt && cd -
ffmpeg -y -f concat -safe 0 -i work/bwfx/chunks/list.txt -c copy -movflags +faststart work/bwfx/video_crf20.mp4
# then the CRF-23 delivery encode (section 3) and mux
```

- A chunk is only valid for the **exact engine state** that produced it. Keep the chunk's frame count
  (`ffprobe -count_frames`), and when re-rendering a section, re-render every chunk that touches the changed range.
- **Never** reuse a chunk after a timeline edit that shifts later blocks. This is how the colour-orbit experiments
  went 17 frames out of sync at frame 542 (see [timeline-and-sync.md](timeline-and-sync.md) §7). If in doubt,
  ignore chunks and do a single pass.
- Concat with `-c copy` requires identical codec parameters (same encoder settings, same size, same pixel format);
  all chunks come from the same engine function so they match. Concatenating differently-sized/parametered files
  without re-encoding fails or produces corrupt timestamps.
- Verify after concat: frame count, PTS spacing uniform (0.033333 s), then the full review.

**Single pass (preferred for a new master or a variant):**

One Python process loops `f = 0…1025` in order, writes raw RGB24 frames into ffmpeg's stdin with the delivery
settings, then muxes. It is first-generation, avoids stale chunks entirely, and is still faster than a
two-stage encode. Memory stays bounded by the clip cache. Launch detached and log progress + ETA:

```python
cmd = ["ffmpeg", "-y", "-hide_banner", "-v", "error",
       "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", "30", "-i", "-",
       "-vf", "scale=in_range=full:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1,"
              "setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709",
       "-c:v", "libx264", "-preset", "slow", "-crf", "23", "-pix_fmt", "yuv420p",
       "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
       "-r", "30", "-fps_mode", "cfr", "-g", "60", "-keyint_min", "1", "-sc_threshold", "0",
       "-bf", "2", "-threads", "4", "-x264-params", "rc-lookahead=16:sync-lookahead=0",
       "-movflags", "+faststart", str(video_only)]
proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for f in range(1026):                       # explicit 1026 — do NOT use bw_fx.TOTAL (it is 34)
    frame = orbit_frame_red_colour(f) if 525 <= f <= 541 else bf.render_frame_red(f)   # (H,W,3) uint8 RGB
    proc.stdin.write(frame.tobytes())
proc.stdin.close(); assert proc.wait() == 0
# mux: ffmpeg -i video_only.mp4 -i work/bwfx/audio_mix.wav ... (section 3)
```

Observed speed on SEVEN.'s 16 GB machine: ~0.37 s/frame → ~6.5 min for 1026 frames at 1080p (the 17 colour-orbit
frames cost ~10 s total), peak RSS ~1 GB. The 720p preview took ~95 s.

**Detached run pattern** (survives tool timeouts; a tool kill otherwise kills plain `nohup … &` children):

```bash
setsid nohup bash -c 'cd <root> && FONTCONFIG_FILE=/dev/null .venv/bin/python work/.../render_x.py \
  > work/.../render_x.log 2>&1; echo EXIT:$? >> work/.../render_x.log' >/dev/null 2>&1 < /dev/null &
```

Then poll the log occasionally (not in a tight loop), read `EXIT:` and the final line.

---

## 5. 720p preview (the iteration tool)

The reviewer's standing rule: **previews are 720p only**; 1080p is for the approved master.

`work/bwfx/make_red_orbit_color_preview.py` (preview of a variant without touching chunks):

1. Open the approved reference master (`out/seven_bw_fx_red_fonts.mp4`) with `cv2.VideoCapture`; assert 1026 frames.
2. For every frame `f`: read the master frame; if `f` is in the swap range, ignore it and render the variant frame
   instead (`orbit_frame_red_colour(f)` → RGB uint8 1080p); resize with `cv2.resize(rgb, (1280,720),
   interpolation=cv2.INTER_AREA)`; write RGB24 to ffmpeg stdin.
3. Encode 1280×720: `-preset slow -crf 18`, same colour `-vf`/flags/`-r 30 -fps_mode cfr` as delivery.
4. Mux the same `work/bwfx/audio_mix.wav` with the same AAC 320k command → `out/…_preview_720p.mp4` (≈ 72 MB for
   34.2 s; ~16.5 Mb/s video).
5. Verify with `audit_swap.py preview_720p.mp4 master.mp4 --changed 525-541 --skip-search` (expect shift-0 mean
   ~0.87, max ~1.2 on unchanged frames; changed frames diff 5.5–36.8) and `review.py` at 1280×720.

Why reading the approved master is right for a preview: it guarantees every non-swapped frame is the approved
picture (no stale-chunk risk, no re-render time), and the small generation loss of one 1080p→720p resize is
acceptable for look approval. For the **master**, render from the engine — never from the 720p preview or a
re-encoded master.

Preview packaging for the reply: link the 720p file, show a labelled strip (B&W neighbour → swapped frames →
B&W next frames → following blocks), and state the numbers (resolution, size, audio MD5, alignment/chroma audit).
Keep the preview in `out/` after approval if it is useful (`…_preview_720p.mp4`), or move it to `work/.../` when
it is superseded; never leave broken experiments in `out/`.

---

## 6. Colour-in-one-block master recipe (the SEVEN. red-type + colour-orbit example)

`work/bwfx/render_red_orbit_color_master.py`:

```
F0, F1 = 525, 541                  # the whole orbit block (17 frames)
SAT_BOOST = 1.20
ORBIT_COLOUR_SPECS = [("x20_hold",4,1.12,500.0,0.0,0.004), ("x08_mem",3,1.15,330.0,0.0,0.007),
                      ("0350_20_helmet_dusk",4,1.24,330.0,0.0,0.007), ("x14_mem",2,1.15,330.0,0.0,0.007),
                      ("x26_spray",8,1.34,40.0,0.0,0.007)]

for f in range(1026):
    frame = orbit_frame_red_colour(f) if F0 <= f <= F1 else bf.render_frame_red(f)
    pipe frame.tobytes() to ffmpeg (delivery encode)  -> red_orbit_color_video.mp4
mux with work/bwfx/audio_mix.wav (AAC 320k)          -> out/seven_bw_fx_red_orbit_color.mp4
```

- `orbit_frame_red_colour` is described in [engine-components.md](engine-components.md) §10: `cf.active` colour
  band (grade + echo/flash + scrim + 1.2× saturation), zeroed RGB plate (bars black), red dial/tags via Skia alpha,
  `bf.finish_rgb(grain=1.12)`.
- After render: `make_assets_red_orbit_color.py` (poster f1000 + contact sheet with the four orbit frames added
  and labelled), `audit_swap.py` against `out/seven_bw_fx_red_fonts.mp4`, `verify_master.py`, `review.py`.
- Result: 117,711,568 B; 1026 f; 34.2 s; High@L5.0 yuv420p bt709/tv ~27.2 Mb/s; MD5 `95b45d7c…`;
  −14.0 / 5.6 / −1.8; non-orbit shift-0 diff mean 1.20 max 1.48; orbit chroma 27–108 vs neighbours 0.5–3.7; bars
  spread ≤ 1.3.

---

## 7. The verification battery

Run these on the **delivered file** (decoded), never on the WAV or on a middle render.

### 7.1 `scripts/verify_master.py` (this skill)

```bash
python scripts/verify_master.py out/master.mp4 --frames 1026 --seconds 34.2 --size 1920x1080 \
  --audio-md5 95b45d7c3cad5d0b87094502f8d89792 --lufs -14.0 --lra 5.6 --tp -1.8 --json work/verify.json
```

19 checks: faststart/atom tiling, codec/profile, yuv420p, size, bt709/tv, CFR, decoded frame count, duration,
AAC 48k stereo, start 0, `-xerror` decode, packet cadence (worst |Δ−1/30| ≤ 5 ms; SEVEN. 0.001 ms), packet count,
decoded-audio MD5, LUFS/LRA/true-peak. Exit 0 = pass.

### 7.2 `scripts/audit_swap.py` (this skill) — for any variant

```bash
python scripts/audit_swap.py out/seven_bw_fx_red_orbit_color.mp4 out/seven_bw_fx_red_fonts.mp4 \
  --changed 525-541 --chroma 518-546 --json work/audit.json
```

Prints non-orbit shift-0 diff stats, changed-frame diffs, shift search results, and per-frame chroma/bars
(picture chroma, `%>25`, bar lum/spread, left-region chroma). Exit 0 = alignment, change scope, bars OK.

### 7.3 Cinetic `review.py` (structural + A/V + sheets)

```bash
rm -rf work/bwfx/review_x
.venv/bin/python ~/.agents/skills/cinetic-studio/scripts/review.py out/master.mp4 \
  --out work/bwfx/review_x --fps 30 --size 1920x1080 --seconds 34.2 --web --auto --max-peak -1
python - <<'PY'
import json; r = json.load(open("work/bwfx/review_x/report.json")); i = r["inspect"]
print(r["errors"], r["frames"], r["seconds"], r["fps"], r["dimensions"])
print("irregular", i["irregular_timestamps"], "doubled", i["possible_doubled_frames"],
      "low-motion", i["low_motion_runs"], "near-solid", i["near_solid_runs"])
print("flashes", len(i["local_flashes_xy"]), "largest", i["largest_changes"])
print(r["audio"])
PY
```

Expected on SEVEN. masters: `errors: []`, 1026 frames, 34.2 s, 30.0 fps, [1920, 1080]; irregular/doubled/low-motion
empty; near-solid only the final fade (e.g. [[1021, 1025]]); ~24 local flash candidates — inspect every one and
know what it is (hard cuts, handheld, zoom punch, flash entries); largest changes are the intended cuts
(f594 garage→fists, f542 orbit→CROWN 07, f856 memory 01→02, f17, f104, f910, f349, f487); audio offset 0.0 ms,
integrated −14.0, true peak −1.8.

If `review.py` reports a real issue (doubled frames, irregular timestamps, unexpected low-motion run, error), fix
the encode — never ship around it.

### 7.4 `tempo.py` (pace)

```bash
.venv/bin/python ~/.agents/skills/cinetic-studio/scripts/tempo.py out/master.mp4 --out work/bwfx/pace_x.json
```

SEVEN. B&W master: median changed area 33.0 %, pairs ≥ 8 % in 94.8 %, < 1 % in 0.0 %; quietest deliberate holds:
arms-up hero 13.7 %, final lockup 8.9 %; strongest 12.6–14.0 s (56.7 %). Red type: median 35.6 %, ≥ 8 % 96.0 %.
Colour: median 41.6 %, ≥ 8 % 97.0 %. Treat these as sanity bands, not hard gates: look for > 5 % of pairs under
1 % (dead film) or quiet runs where there should be motion.

### 7.5 `ffprobe` one-liner (manual)

```bash
ffprobe -v error -count_frames -show_entries \
  format=duration,size,bit_rate,start_time:stream=index,codec_name,profile,level,width,height,pix_fmt,\
r_frame_rate,avg_frame_rate,time_base,nb_read_frames,color_range,color_space,color_transfer,color_primaries,\
sample_rate,channels,bit_rate -of default=nw=1 out/master.mp4
```

Expect: `h264 High level=50 1920 1080 yuv420p tv bt709 bt709 bt709 30/1 30/1 1026`; `aac 48000 2 319715`;
`duration=34.200000`, `start_time=0.000000`.

### 7.6 Visual proof

- **Full-res stills:** poster frame (f1000 lockup), mid-frame of every block (`--blocks`), every swapped frame
  checked at 100 % at least once (not only thumbs).
- **Native-cadence strips** through every transition: f510–560 (crown 06 → orbit → crown 07 → red card),
  f342–446 (card → champagne → flag), f520–615 (orbit → crown 07 → card → garage → fists), f626–712
  (TGH → aerial). Strips are labelled `fNNNN  ss.sss` and can carry the measured chroma.
- **Before/after sheet** for bug fixes: old vs new at the same frames (e.g. bug_vs_fixed at f530/540/545/552).
- Look at what the numbers say is fine — chroma can be present and the clip still read grey; the eye decides.

---

## 8. Assets: poster and contact sheet

`scripts/make_assets.py` (this skill) or the project's `make_assets_*.py`:

```bash
python scripts/make_assets.py out/master.mp4 \
  --poster out/seven_bw_red_orbit_color_poster.jpg \
  --contact out/seven_bw_red_orbit_color_contact_sheet.jpg \
  --add-frames 527,533,537,540 --add-label "ORBIT (colour)"
```

- **Poster:** one full-res frame of the final lockup (f1000 = 33.33 s), JPEG quality 93, 4:4:4 (`subsampling=0`).
- **Contact sheet:** 36 evenly spaced samples `t = 0.3 + 0.94k` s at 30 fps (4 columns × 9 rows, 480×270 cells,
  label `fNNNN  SS.SSs`). For a variant, **inject the swapped frames** (`--add-frames`) and label them — SEVEN.'s
  contact sheet has 40 cells including f527, f533, f537, f540 labelled `ORBIT (colour)`, because the regular grid
  (f517, f545) would jump straight over the 17-frame orbit.
- Naming: `out/seven_<variant>_poster.jpg`, `out/seven_<variant>_contact_sheet.jpg`; proof strips live in
  `work/bwfx/` with descriptive names (`red_orbit_master_strip.jpg`, `bug_vs_fixed_strip.jpg`).
- Check the assets visually before linking them: poster readable, labels correct, no accidental B&W frames in a
  colour sheet.

---

## 9. Documentation of a delivery

Every master/variant gets, in the shared README (and `out/credits.md` when it adds footage/looks):

1. **Cuts table row:** name, file link, format (`1920 × 1080 (16:9, 2.39:1 active picture) · 30 fps · 34.2 s · X MB`),
   one-sentence look.
2. **Section:** what it is; what is in it (the differences from the reference master); verification numbers
   (bytes, frames, seconds, codec, bitrate, audio MD5, LUFS/LRA/TP, review errors, alignment/chroma numbers);
   assets paths; bug-fix notes.
3. **Rebuild commands:** exact commands for render, assets and audit.
4. **Credits:** footage sources (same ten videos + extras), fonts, OrbitList credit, rights notes.
5. **Honest limits:** archive HUD tags left in footage, illustrative pictures for abstract records, uncleared
   music.

Do not rewrite other sections while editing a shared README (other agents may be working in it); make targeted
edits and re-read the file first.

---

## 10. Playback: "VLC says unsupported" and other non-problems

- The file is standard H.264/AAC MP4. If a player rejects it, run `verify_master.py` and
  `ffmpeg -v error -xerror -i file -f null -` first. If those pass, the player is the problem.
- Real case: VLC 3.0.24 on Arch is packaged as separate plugin packages. The installed set had `vlc-plugin-dav1d`,
  `-vpx`, `-faad2`, `-mpg123`, … but **not `vlc-plugin-ffmpeg`**, so it had no H.264 decoder and failed with
  `Codec 'h264' is not supported` on every H.264 file (including the approved masters and the 720p preview).
  Diagnose with `cvlc -I dummy --vout=dummy --aout=dummy --play-and-exit -vv file 2>&1 | grep -i "decoder\|codec"`;
  fix with `sudo pacman -S vlc-plugin-ffmpeg` (83 KiB). Never change the delivery codec to satisfy a broken player.
- Browser/Electron players (the app viewer) decode H.264/AAC directly; that is the fastest way to confirm playability.
- No re-encode is needed to "fix" a file whose `verify_master.py` passes.

---

## 11. Delivery checklist (before saying "done")

- [ ] Timeline invariants asserted; block table printed and diffed against the previous pass.
- [ ] Engine files saved; rebuild commands written; no chunk reused across a timeline change.
- [ ] Master rendered in one pass at delivery settings; muxed with `audio_mix.wav` AAC 320k.
- [ ] `verify_master.py` PASS (atoms, codec, size, CFR, 1026 frames, 34.2 s, decode, cadence, MD5, loudness).
- [ ] `review.py` `errors: []`, A/V offset 0.0 ms; flash candidates / largest changes understood.
- [ ] `audit_swap.py` PASS vs reference master (shift 0, scope, bars, chroma) for variants.
- [ ] Stills at 100 % and native-cadence strips through every change looked at with your own eyes.
- [ ] Poster + contact sheet generated from this master and opened.
- [ ] README row/section, rebuild commands, credits updated; broken/superseded files moved out of `out/`.
- [ ] Approved predecessors untouched (same size + same mtime; audio MD5 equal).
- [ ] Reply states: file link, what changed, proof strip, numbers, what was not verified.
