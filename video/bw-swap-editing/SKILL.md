---
name: BW Swap Editing
description: Cut real archive footage into a film-grade B&W FX edit and render look variants (Ferrari-red type, full colour, one colour block inside a B&W cut) from one immutable frame-exact timeline. Covers timeline and beat matching, engine components, typography, audio layering, 720p previews, 1080p delivery, chunk-vs-single-pass rendering and master QC. Use when editing archive/broadcast footage to music, building swap variants, fixing timeline drift or A/V sync, or rendering and verifying a delivery master.
---

# B&W Swap Editing

A field manual for cutting real archive footage into a short film with kinetic typography and a film finish
(the **B&W FX Cut** style), and for producing **swap variants** — same cut, frame for frame, different look:
Ferrari-red type, full colour, or colour footage inside one block of an otherwise monochrome film.

Everything here was learned on a real 34.2 s, 1026-frame, 42-block archive edit carried through 16+ passes and
five delivered renders. The worked example is referenced throughout as **SEVEN.**; the principles are general.

Read this file first. Go to `references/` only for the part you are doing:

| File | What it holds |
|---|---|
| [references/first-principles.md](references/first-principles.md) | why the method works: story, look, type, motion, colour, taste, what was rejected |
| [references/engine-components.md](references/engine-components.md) | the engine in detail: blocks, clip bank, grade, FX primitives, Skia type canvas, finish, orbit dial, variant toggles, code patterns |
| [references/timeline-and-sync.md](references/timeline-and-sync.md) | frame math, beat grid, block edits, A/V sync, voice placement, alignment audits, determinism |
| [references/audio-craft.md](references/audio-craft.md) | untouched instrumental, sparse SFX, room-filtered commentary drops, mix equation, mastering, audio QA |
| [references/rendering-and-delivery.md](references/rendering-and-delivery.md) | exact ffmpeg recipes, previews, chunks vs single pass, mux, assets, docs, the verification battery, VLC/playback |
| [references/dos-and-donts.md](references/dos-and-donts.md) | the exhaustive Do / Don't catalogue, grouped by phase |
| [references/case-study-seven.md](references/case-study-seven.md) | the full SEVEN. record: timeline, records, audio numbers, failure log, evolution, commands |
| `scripts/verify_master.py` | stdlib + ffmpeg master verifier (atoms, codec, CFR, decode, audio MD5, EBU R128) |
| `scripts/audit_swap.py` | frame-by-frame alignment + change-scope + chroma/bars audit of a variant against its reference |
| `scripts/make_assets.py` | poster + labelled contact sheet (can force variant frames into the sheet) |

---

## When to use

- Editing real archive / broadcast / YouTube footage to a supplied instrumental into a 20–60 s film with titles, HUD tags and data graphics.
- Building or changing a **B&W FX cut** with a filmic monochrome grade, grain, halation, weave and 2.39:1 letterbox inside 16:9.
- Producing **look swaps** from one cut: all typography in Ferrari red `#FF2800`; full broadcast colour; colour footage in one block of a B&W film (e.g. a records "orbit" interlude).
- Diagnosing **timeline drift / stale chunks** ("the ending few parts are still black and white", "the later clips look wrong", audio lagging picture).
- Rendering **720p previews** for look approval and **1080p masters** for delivery, then verifying them from the decoded file.
- Adding **background archive commentary** over an untouched song without ducking or echo.

Not for: sourcing footage from scratch (use the `source-anything` skill for discovery/download/credits), UI motion
work, or generic code review. The review tooling referenced here (`review.py`, `tempo.py`) comes from the
Cinetic Studio skill (`~/.agents/skills/cinetic-studio/scripts/`); if it is not installed, the verify script and
the ffprobe/ffmpeg checks in this skill cover the hard technical gates.

---

## First principles

1. **The cut is the product; the look is a parameter.** A film is one integer-frame timeline (`f = 0 … TOTAL-1`).
   B&W, red type, colour, a colour block — all are transforms of that same timeline. Any variant must match the
   reference frame for frame everywhere the swap does not reach. If one master differs by a frame, it is a bug.
2. **Real footage only; draw typography, never imagery.** Every picture is a real archive clip from a credited
   source. Graphics are type, rules, ticks, particles, light streaks, grain — no generated people, cars or logos.
3. **Frame-exact or it didn't happen.** Sync, cut points, block lengths and alignment are arithmetic. Verify them
   against the decoded file. Eyeballing fails on 0.5 s blocks, 17-frame interludes and 17-frame stale chunks.
4. **The current engine is the source of truth; chunks are cache.** Old chunk files, old concatenations and old
   previews lie silently when the timeline changes. Never splice fresh frames into a stale chunk. Prefer a
   single first-generation render for masters.
5. **The song is untouched.** Original speed, original pitch, full level, never ducked. Any voice is an archive
   commentary drop placed *behind* the music, room-filtered, faded in and out.
6. **A preview is small; a master is rendered once.** 720p previews are for look approval. Once approved, render
   the 1080p master from the engine in one pass, encode at delivery quality, mux the audio, verify.
7. **Compute, then look.** Measure alignment, chroma, loudness and cadence; then open full-resolution frames
   and strips at native cadence. Numbers catch what eyes miss; eyes catch what numbers cannot name.
8. **The user's perception is data.** A note like "the ending few parts of the orbit are still black and white"
   is a bug report, not a taste opinion. Reproduce the exact region, find the cause, fix it, show the proof.
9. **One new thing per pass, then lock it.** Each pass answers one note, records what changed and what was
   checked, and leaves approved masters untouched.
10. **Restraint.** No technical self-labels on screen, no song-title words, no duplicate sections, no effect
    without a beat to serve. Hamilton is the subject; the edit is there to make the archive footage land.

---

## The pipeline at a glance

```
[0] BRIEF          what the film is: subject, one thesis, duration, supplied song, constraints
[1] FOOTAGE BANK   download credited sources, extract named clips at 1920x1080@30, verify frame counts
[2] TIMELINE       beat grid -> section plan -> 42-block table (f0, n, purpose) -> assert contiguous & sums
[3] ENGINE         block registry, clip bank + grade, FX primitives, Skia tag canvas, film finish
[4] AUDIO          untouched instrumental + procedural SFX layer (+ optional background commentary drops)
[5] LOOK           B&W master first; then swap variants (red type, colour, colour-in-one-block)
[6] PREVIEW        720p only -> strip + numbers -> reviewer approves or notes -> back to [2]-[5]
[7] MASTER         1080p single pass from the engine -> delivery encode -> AAC 320k mux -> out/
[8] VERIFY         stat + decode + review.py + alignment/chroma audit + native-cadence strips -> PASS
[9] PACKAGE        poster, contact sheet, README row/section/rebuild commands, credits; keep old files
```

Details per step are in the references; the rest of this file is the essential contract.

---

## Timeline model (the thing every variant shares)

- **Film time is integer frames at 30 fps.** `TOTAL = 1026` frames = `34.2 s`. Frame `f` plays at `f / 30` s and
  covers `[f/30, (f+1)/30)`.
- **Blocks are a contiguous partition.** Each block is `(f0, n)` with `n >= 1`; `BLOCKS[i+1].f0 == BLOCKS[i].f0 + n`;
  the sum of `n` equals `TOTAL`. Local frame `l = f - f0` drives every animation inside the block.
- **Geometry:** 1920×1080 canvas; `BAR = 138` px top and bottom → active band 804 px high (`2.388:1 ≈ 2.39:1`);
  bars are `BLACK = 4.0` (not 0) on footage blocks and pure black on full-frame cards; `fade_out=21` on the final
  block fades the last 21 frames with `cos^1.2`.
- **Beat grid:** for a 103 BPM instrumental, beat `n` is at `0.048 + n × 0.5821 s`; one bar = 70 frames
  (`2.333 s`); 13 bars = 910 frames + a 116-frame finale = 1026 frames. Cuts on beats land within ±2 frames;
  mid-beat cuts are deliberate accents.
- **The engine reads `f` and nothing else.** Every random choice (grain, dust, glitch, particles) is seeded by
  `f`, so frame `f` is reproducible in isolation, in any chunk, in any variant.

**Changing the timeline:** edit the block table, recompute every downstream `f0`, then re-render every affected
range and **prove** with a shift-0 frame comparison that untouched ranges are still aligned. One changed block
length ripples through all later blocks, their audio cues and any cached chunks.

---

## Engine components (mental model)

| Component | Role | Key detail |
|---|---|---|
| **Block registry** | ordered list of `{f0, n, fn, full, chapter, dim, fade_out, grain, bloom}` via a `@block(...)` decorator | `fn(f, l, n)` returns `(image, tags_fn)`; sorted by `f0`; `block_for(f)` finds the block |
| **Clip bank** | named 1080p30 clips in `CLIP_DIRS` | `clip(name)` caches at most 3 decoded clips (RAM bound); `active(name, idx, zoom, dx, dy)` returns the graded 804-px band; `full_look(...)` the whole graded frame |
| **B&W grade** | silver-gelatin contrast curve | luma mix `0.26R+0.58G+0.16B`; levels 0.032–0.952; gamma 1/1.045; smoothstep mixed 70/30; clarity 0.42; shoulder above 226 |
| **Colour grade** | used by the colour engine and colour swaps | hue-preserving S-curve on luma; saturation ×1.24; warm highlights / cool shadows; clarity 0.30; shoulder above 232 |
| **FX primitives** | echo, zoom/motion blur, lens streak, light sweep, glitch, VHS tear, flash, particles, scrims | all pure functions of the image (and `f` for seeded ones) |
| **Skia tag canvas** | all type and line graphics | draw in white alpha on a transparent 1920×1080 surface; snapshot RGBA; offset shadow `(4,3)`, blur σ 3.2, ×0.62; composite over the plate |
| **Film finish** | the pass that makes it a film | highlight bloom, vignette 0.30, gate weave (`rm.weave(f)`), flicker, two-layer 35 mm grain, rare dust/scratch, fade |
| **Encode / mux** | frames → H.264, audio → AAC | raw RGB24 pipe into ffmpeg; delivery CRF 23 slow; mux copies video, encodes AAC 320k |
| **Audio builder** | instrumental + SFX + commentary | `mix = instrumental + 0.80·sfx + commentary_layers`, never ducks; loudness-normalised to −14.0 LUFS |

Full signatures, formulas and code patterns: [references/engine-components.md](references/engine-components.md).

---

## Variant swaps — the four recipes

All four preserve the timeline. Render them from the current engine, not from old chunks.

### A. White type → Ferrari-red type (`render_frame_red`, `--red-fonts`)

- Keep the B&W plate, FX and finish identical. Replace only the composite: instead of `out*(1-a) + 255*a`,
  composite `out*(1-a) + (255,40,0)*a` in RGB, then run `finish_rgb()` (same bloom/vignette/weave/flicker/
  grain/scratch/fade as `finish()`, but per-channel halation and luminance-driven shared grain).
- `RED_TYPE = (255, 40, 0)` — Rosso Corsa `#FF2800`. Decoded glyph pixels measure ≈ RGB (250, 39, 4) after
  encode; footage pixels stay neutral (`|R−G|, |G−B| < 12` in 76–96 % of a frame).
- Result characteristics from SEVEN.: 145,898,663 bytes (~146 MB vs 108 MB B&W) because red chroma costs bits;
  ~33.8 Mb/s; same audio.

### B. B&W → full colour (`color_fx.py`)

- A parallel engine with the **same block table, edges, tags, FX and audio**; only clip handling and finishing
  change: RGB frames, colour grade, per-channel bloom, warm-white streaks, monochrome grain shared across channels.
- Keep `bw_fx.py` and `color_fx.py` in sync by convention: identical block `f0/n`, identical tag functions, identical
  text. Verify block edges match; verify audio MD5 matches the B&W master.
- Colour is an alternate, not automatically "better". On SEVEN. the reviewer preferred B&W overall; colour won on
  the Red Chapter and the 2022 overtake.

### C. Colour inside one block of a B&W film (the "colour orbit")

- Re-render **only** the swapped block in colour; everything else comes from the approved reference master
  (preview) or the current engine (master).
- For the orbit: colour band from `color_fx` with `SAT_BOOST = 1.20`; **bars stay black** (`rgb = zeros`; put the
  band at `[BAR:H-BAR]`); multiply by the engine's left scrim `SCRIM_O`; draw the dial/ticks/tags on top in red
  (or white) with the same shadow; `finish_rgb(rgb, f, grain=1.12)`.
- **Pick clips that read colour.** A clip can be "colour" and still look monochrome (black polo, grey building:
  chroma 12/255). Measure per-clip picture chroma; swap the near-grey clip for a saturated one from the same era
  (2020 helmet visor `0350_20_helmet_dusk` instead of the grey 2020 arms-out wide). Target picture chroma ≥ 25–27
  on every swapped frame; 1.2× saturation lift on top of the colour grade.
- **Keep the bars black with the type on top.** Bars are `rgb = 0` + grain/vignette (measured neutral spread
  ≤ 1.3; only the red type adds chroma in the type rows).
- Verify: non-swapped frames must be shift-0 identical to the reference; swapped frames must show chroma far above
  the B&W neighbours (SEVEN.: 27–108 vs 0.5–3.7), and the board must show the right clip after the block —
  not a replay of the block in B&W.

### D. A variant of a variant (red type + colour orbit)

Build it the same way as C, with `render_frame_red` as the base for every non-swapped frame. In SEVEN.:
`render_red_orbit_color_master.py` renders all 1026 frames in one pass — `render_frame_red(f)` outside 525–541,
`orbit_frame_red_colour(f)` inside — CRF 23 slow, mux `audio_mix.wav`. 117,711,568 bytes (~118 MB), 27.2 Mb/s,
shift-0 diff vs the red master mean 1.20/255 (max 1.48) on all 1009 non-orbit frames.

**The stale-chunk rule (learned the hard way):** the first two orbit experiments spliced a fresh colour block into
chunk files rendered before the timeline changed. Frames 542–593 ended up 17 frames behind: the colour orbit was
followed by *the same orbit replaying in B&W*, then the wrong cards. That was the reviewer's "the ending few parts
of the Orbit record catalog still are black and white". See [references/timeline-and-sync.md](references/timeline-and-sync.md)
for the detection method (shift search over every frame) and [references/case-study-seven.md](references/case-study-seven.md)
for the post-mortem.

---

## Audio contract

- **Instrumental:** the supplied edit, original speed and pitch, full level throughout; no re-timing, no pitch
  tricks (a 1.2×-pitched earlier cut was rejected), no ducking under any voice.
- **SFX layer:** sparse procedural accents (8 regions in 34.2 s on SEVEN.), built in code, quiet, no per-cut
  whooshes, no ticking, no dedicated spin sound for an orbit. Region list: title boom+air, two gentle whooshes,
  swell+impact into chapter card (7.02 s), one long build through the crowns (16.75→18.61 s, impact 18.655 s),
  swell+boom into `STILL CHASING.` (27.99 s), three low accents on the final lockup (30.40, 31.53, 32.67 s).
- **Commentary drops (optional):** dry pick → 100 Hz HP → cosine edge fades → **room band-pass HP 280 Hz (12 dB/oct)
  + LP 3.2 kHz (24 dB/oct)** → RMS-level → soft tanh ceiling (`ceil·tanh(x/ceil)`) → placed as a **background**
  layer with long cosine fade-in/out. No echo, no reverb, no ducking.
  - `tgh_room.wav` (rms 0.120, ceil 0.52): placed at **21.35 s**, fade-in 21.35–21.80, fade-out 22.93–24.05.
  - `seven_room.wav` (rms 0.132, ceil 0.55): placed at **30.574 s**, fade-in 30.574–31.08, fade-out 33.25–34.20;
    "seven-time" lands on the big `SEVEN.` hit at 31.53 s.
- **Mix:** `instrumental + 0.80·sfx + commentary`. Master to **−14.0 LUFS integrated**, LRA ≈ 5–6 LU, true peak
  ≤ −1.0 dBTP after AAC (SEVEN.: −14.0 / 5.6 / −1.8). Raw mix −13.6 LUFS / −1.6 dBTP + gain −0.4 dB → PCM
  −14.0 / −2.0 → AAC −14.0 / −1.8. No limiter when the gain keeps true peak ≤ −1.0; otherwise a limit pass is
  recorded in `audio_info.json`.
- **Audio-only passes do not touch picture:** rebuild `audio_mix.wav`, remux with `-c:v copy` into each master.
  All masters then share the same decoded-audio MD5 (`ffmpeg -i f -map 0:a -f md5 -`).

Details and dumped numbers: [references/audio-craft.md](references/audio-craft.md).

---

## Rendering contract

- **Preview (iteration): 720p only.** 1280×720, CRF 18 slow, frames decoded/resized with `cv2.INTER_AREA` and
  piped as RGB24, same `audio_mix.wav` AAC 320k. 34.2 s ≈ 72 MB. Never hand over a 1080p "preview" when the
  reviewer asked for 720p.
- **Master (approved): 1080p first generation, single pass from the engine.**
  `raw RGB24 → ffmpeg -vf scale=…bt709:tv,format=yuv420p … -c:v libx264 -preset slow -crf 23 -pix_fmt yuv420p
  -r 30 -fps_mode cfr -g 60 -keyint_min 1 -sc_threshold 0 -bf 2 -threads 4
  -x264-params rc-lookahead=16:sync-lookahead=0 -color_primaries bt709 -color_trc bt709 -colorspace bt709
  -color_range tv -movflags +faststart` → `-c:v copy -c:a aac -b:a 320k -ar 48000 -ac 2 -shortest`.
- **Chunks are a resumable cache, not a delivery format.** Five ranges 0–210 / 210–414 / 414–594 / 594–839 /
  839–1026, each rendered at CRF 20, concatenated with `-c copy`, then re-encoded at CRF 23. Acceptable only while
  every chunk comes from the *same* engine state; never reuse a chunk across a timeline change.
- **Run long renders detached** (`setsid nohup … > log 2>&1 &`, echo an exit marker to the log) so a tool timeout
  cannot kill the job; watch the log for progress/ETA.
- **Deliverable checks (all must pass):** 1026 frames, 34.200 s, 30/1 CFR, 1920×1080 yuv420p bt709/tv, H.264
  High@L5.0, AAC-LC 48 kHz stereo 320k, faststart, full decode clean, −14.0 LUFS / 5.6 / −1.8 dBTP, audio MD5
  equals the mix, `review.py` `errors: []` and A/V offset 0.0 ms, swap audit clean.
- **Playback:** the output is plain H.264 + AAC in MP4 — it plays in browsers, the app viewer, phones and any
  working VLC. If a local VLC refuses H.264, the VLC install is missing its FFmpeg plugin (on Arch:
  `vlc-plugin-ffmpeg`), not a codec problem in the file. Test with `ffmpeg -v error -xerror -i f -f null -` and a
  second player before changing any delivery setting.

Full commands, assets and the VLC note: [references/rendering-and-delivery.md](references/rendering-and-delivery.md).

---

## Verification gates

| Gate | How | Pass condition | SEVEN. reference |
|---|---|---|---|
| Container / atoms | `verify_master.py` | ftyp → moov → mdat (faststart); atoms tile the file | moov at 32, mdat to EOF |
| Streams | ffprobe | h264 High@L5.0, yuv420p, bt709/tv, 30/1 CFR; AAC-LC 48k stereo | 1920×1080, 1026 f, 34.2 s |
| Full decode | `ffmpeg -v error -xerror -i f -f null -` | exit 0, no output | clean |
| Cadence | PTS deltas of packets | every delta = 1/30 s (worst ≤ 0.005 ms) | 1026 packets, 0.001 ms |
| Loudness | `ebur128=peak=true` on the delivered file | −14.0 ± 0.2 LUFS; LRA 5–6; TP ≤ −1.0 dBTP | −14.0 / 5.6 / −1.8 |
| Audio identity | decoded-audio MD5 | same MD5 as the audio mix in every master | `95b45d7c3cad5d0b87094502f8d89792` |
| A/V sync | `review.py --web --auto --max-peak -1` | `errors: []`, offset 0.0 ms | offset 0.0 ms |
| Motion | `review.py` inspect / `tempo.py` | no irregular timestamps, no doubled frames, no low-motion runs; only intended near-solid fade | near-solid [1021–1025] only |
| Alignment | `audit_swap.py` vs reference master | shift 0 on every unchanged frame; mean diff ~1/255 (independent encode) | mean 1.20, max 1.48 |
| Colour scope | `audit_swap.py --chroma` | swapped frames clearly coloured; neighbours B&W; bars neutral | 27–108 vs 0.5–3.7; bars ≤ 1.3 |
| Look | full-res stills + native-cadence strips | every transition, card and swapped block correct at f±1 | strips f510–560, 518–615 |

Run `scripts/verify_master.py` and `scripts/audit_swap.py` first; then `review.py`; then look at strips.

---

## Dos and Don'ts (the short list)

**Do**
- Do make the timeline a contiguous integer-frame table and assert it sums to `TOTAL` on every run.
- Do render masters from the current engine in one first-generation pass; keep previews at 720p.
- Do compare every variant to its reference with a per-frame shift-0 diff and a shift search on outliers.
- Do measure picture chroma per clip before trusting a colour swap; swap near-grey clips.
- Do keep letterbox bars black with the type drawn over them; verify bar neutrality numerically.
- Do keep the instrumental at original speed/pitch at full level, never ducked.
- Do place commentary as room-filtered background layers with long cosine fades; align key words to picture/hits.
- Do verify from the decoded master (ffprobe, ebur128, MD5, review.py, strips) before saying a file is done.
- Do label and quarantine broken/stale outputs (`*_STALE_CHUNKS_BROKEN_SYNC.mp4` in `work/…/old/`) so nobody reopens them.
- Do record every pass in README/credits: file, byte size, codec, loudness, MD5, what changed, what was checked.

**Don't**
- Don't splice fresh frames into old chunks or reuse a chunk after the timeline changed.
- Don't trust `TOTAL`-like module globals in engines that reuse the name (SEVEN.'s `bw_fx.TOTAL` becomes 34); pass 1026 explicitly.
- Don't deliver 1080p previews when 720p was asked for.
- Don't claim frames are colour/identical without checking the whole relevant range against the reference.
- Don't put a voice in front of the song, duck the song, or add echo/reverb to a "room" drop.
- Don't add technical self-labels, song-title words, duplicate sections, or type that competes with the subject.
- Don't change codec/profile to satisfy one broken local player; verify the file independently.
- Don't overwrite or re-encode an approved master to make a variant — build the variant separately.
- Don't leave the reviewer guessing: give the file link, a strip that shows the fix, and the numbers.

The exhaustive list (174 items across 10 phases) is in [references/dos-and-donts.md](references/dos-and-donts.md).

---

## Pitfalls that actually bit (read before touching a variant)

1. **Stale chunks = silent timeline shift.** The colour-orbit test reused `c2.mp4` from before a timeline edit; frames 542–593 were 17 frames behind, so the orbit played twice — once in colour, once in B&W — and the wrong cards followed. Only a per-frame comparison against the master exposed it. Fix: build the preview by reading non-swapped frames from the approved master; build the master from the engine.
2. **`TOTAL` is not always the frame count.** `bw_fx.TOTAL` starts as 1026 and is reassigned to `N_ITEMS = 34` (orbit records) later in the module. A master script using `bf.TOTAL` rendered a 34-frame file. Always use an explicit 1026 / `len(BLOCKS)` invariant.
3. **A "colour" clip can read monochrome.** The 2020 arms-out wide had mean picture chroma 12.6 and colourfulness 15 — it looked B&W inside a colour swap. Swapped for the 2020 dusk PETRONAS helmet (visor, purple/gold/red) and added a 1.2× saturation lift; every orbit frame now measures ≥ 27.
4. **The orbit looked "still B&W" twice for two different reasons:** first because of that near-grey clip, then because of the stale-chunk replay. When a reviewer repeats a complaint, re-check the whole claim rather than defending the first fix.
5. **The first diagnosis was too narrow.** Measuring only the intended 17 frames (525–541) "proved" they were colour — while frames 542–558 replayed the same orbit in B&W. Audit the neighbourhood and the block edges, not just the target range.
6. **1080p previews frustrated the reviewer.** They asked for 720p-only previews so the final 1080p render stays special. Honour the preview format.
7. **Letterbox bars must stay black with red type over them.** The red orbit type is composited on a zeroed RGB frame, bars excluded from the picture band; check bar spread.
8. **VLC said "h264 not supported".** The local VLC 3.0.24 (Arch) is split into plugin packages and lacked `vlc-plugin-ffmpeg`; it failed on every H.264 file including the approved master. Fixed by installing the plugin, not by changing the file.
9. **Commentary leading picture.** The "Through goes Hamilton!" call started 0.35 s before the car arrived. Moving the audio layer +0.35 s (21.35 s) fixed it; picture untouched.
10. **Echo on the commentary was rejected**, as was in-front voice with ducking. The room is a band-pass, not a delay.

---

## Working with the reviewer

- Treat their words as the spec. Notes like "make it feel like it's part of a room, the low-pass/high-pass thing",
  "add back the stuff that was after the orbit", "make the one team text at top and bigger", "go back to the red
  font" each map to one concrete change.
- Reply with: what changed, the file link, a visual proof strip, the numbers (size, codec, loudness, audio MD5,
  checks), and what stayed untouched. Flag anything you did not verify.
- When the reviewer asks "which is better?", give a reasoned opinion tied to the work (e.g. B&W unifies eras and
  lets type own the frame; colour wins on the Red Chapter and the overtake) — then do what they decide.
- When the reviewer asks for a diagnosis ("go through it, check it out properly"), reproduce first, find the
  root cause, fix it, and show before/after evidence — never argue from the earlier partial check.

---

## Related skills and tools

- `source-anything` (separate repo `spaxe-dev/source-anything`) — find, verify, download and credit real footage.
- `cinetic-studio` (`~/.agents/skills/cinetic-studio`) — `review.py` (container/decode/CFR/audio/A-V offset/flash
  candidates/sheets), `tempo.py` (changed-area pace), plus script-first design discipline.
- `verification-before-completion` — the general gate habit this skill applies to film masters.
- The scripts in `scripts/` here are standalone (see each file's header for usage); the repo's `scripts/verify.ps1`
  validates skill structure and links, never runs them.
