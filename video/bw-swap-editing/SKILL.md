---
name: BW Swap Editing
description: Edit real archive footage into a film-grade black-and-white FX cut and render look variants from one immutable frame-exact timeline — accent-ink typography, full colour, or colour inside a single block. General method for archive/broadcast-to-music edits covering timeline and beat matching, reusable engine components, typography, audio layering, previews, delivery renders and master QC. Use when cutting archive footage to music, building look-swap variants, fixing timeline drift or A/V sync, or rendering and verifying a master.
---

# B&W Swap Editing

A field manual for cutting real archive footage into a short film with kinetic typography and a film finish
(the **B&W FX Cut** style), and for rendering **look-swap variants** of the same cut — frame for frame, different
look: accent-ink type (e.g. Ferrari red), full colour, or colour footage inside a single block of an otherwise
monochrome film.

The method was distilled from a 34.2 s, 42-block archive edit carried through 16+ passes and five delivered
renders, but **nothing here depends on that subject**. Frame counts, timings, colours, filters, thresholds and
sizes in this file and in `references/` are house defaults or **worked-example values**; every project-specific
number and command lives in [references/case-study-seven.md](references/case-study-seven.md). Substitute your own
footage, song, duration, copy and palette.

Read this file first. Go to `references/` only for the part you are doing:

| File | What it holds |
|---|---|
| [references/first-principles.md](references/first-principles.md) | why the method works: story, look, type, motion, colour, taste, what was rejected |
| [references/engine-components.md](references/engine-components.md) | the renderer in detail: blocks, clip bank, grades, FX primitives, type canvas, finish, accelerating list, variant toggles, code patterns |
| [references/timeline-and-sync.md](references/timeline-and-sync.md) | frame math, beat grid, block edits, A/V sync, voice placement, alignment audits, determinism |
| [references/audio-craft.md](references/audio-craft.md) | untouched instrumental, sparse SFX, room-filtered commentary drops, mix, mastering, audio QA |
| [references/rendering-and-delivery.md](references/rendering-and-delivery.md) | delivery format, ffmpeg recipes, previews, chunks vs single pass, assets, verification battery, playback |
| [references/dos-and-donts.md](references/dos-and-donts.md) | the exhaustive Do / Don't catalogue, grouped by phase |
| [references/case-study-seven.md](references/case-study-seven.md) | the complete worked example: timeline, records, audio numbers, failure log, evolution, commands |
| `scripts/verify_master.py` | master verifier using ffprobe/ffmpeg only (atoms, streams, CFR, decode, audio MD5, EBU R128) |
| `scripts/audit_swap.py` | frame-by-frame alignment + change-scope + chroma/bars audit of a variant against its reference |
| `scripts/make_assets.py` | poster + labelled contact sheet (can force variant frames into the sheet) |

---

## When to use

- Editing real archive / broadcast / YouTube footage to a supplied instrumental into a short film (roughly 15–90 s) with titles, HUD tags and data graphics.
- Building or changing a **B&W FX cut** with a filmic monochrome grade, grain, halation, weave and a letterbox band.
- Producing **look swaps** from one cut: all typography in an accent ink; full broadcast colour; colour footage in one block of a B&W film.
- Diagnosing **timeline drift / stale renders** ("the ending of that section is still B&W", "the later clips look wrong", audio lagging picture).
- Rendering **previews** for look approval and **masters** for delivery, then verifying them from the decoded file.
- Adding **background archive commentary** over an untouched song without ducking or echo.

Not for: sourcing footage from scratch (use the `source-anything` skill for discovery, download and credits), UI
motion work, or generic code review. `review.py` / `tempo.py` mentioned in the references come from the Cinetic
Studio skill (`~/.agents/skills/cinetic-studio/scripts/`); if it is not installed, `verify_master.py` and the
ffprobe/ffmpeg checks here cover the hard technical gates.

---

## First principles

1. **The cut is the product; the look is a parameter.** A film is one integer-frame timeline
   (`f = 0 … TOTAL-1`). B&W, accent-ink type, colour, a colour block — all are transforms of that same timeline.
   Any variant must match the reference frame for frame everywhere the swap does not reach. One frame out of
   place is a bug, not a style choice.
2. **Real footage only; draw typography, never imagery.** Every picture is a real archive clip from a credited
   source. Graphics are type, rules, ticks, particles, light streaks, grain — never generated people, cars,
   stadiums or logos.
3. **Frame-exact or it didn't happen.** Sync, cut points, block lengths and alignment are arithmetic. Verify them
   against the decoded file. Eyeballing misses sub-second blocks, short interludes and small shifts.
4. **The current engine is the source of truth; files on disk are cache.** Old chunks, old concatenations and
   old previews lie silently when the timeline changes. Never splice fresh frames into a stale chunk. Prefer a
   single first-generation render for masters.
5. **The song is untouched.** Original speed, original pitch, full level, never ducked. Any voice is an archive
   commentary drop placed *behind* the music, band-passed, faded in and out.
6. **A preview is small; a master is rendered once.** Previews are for look approval at the reviewer's requested
   size. Once approved, render the master from the engine in one pass at delivery quality, mux the audio, verify.
7. **Compute, then look.** Measure alignment, chroma, loudness and cadence; then open full-resolution frames and
   strips at native cadence. Numbers catch what eyes miss; eyes catch what numbers cannot name.
8. **The reviewer's perception is data.** A note like "the ending of that section is still black and white" is a
   bug report, not a taste opinion. Reproduce the exact region, find the cause, fix it, show the proof.
9. **One new thing per pass, then lock it.** Each pass answers one note, records what changed and what was
   checked, and leaves approved masters untouched.
10. **Restraint.** No technical self-labels on screen, no song-title words, no duplicate sections, no effect
    without a beat to serve. The subject is the reason for the edit; the edit exists to make the footage land.

---

## The pipeline at a glance

```
[0] BRIEF          what the film is: subject, one thesis, duration, supplied song, constraints, preview policy
[1] FOOTAGE BANK   credited sources -> named clips at project resolution and fps -> verify frame counts
[2] TIMELINE       beat grid -> section plan -> block table (f0, n, purpose) -> assert contiguous & sums
[3] ENGINE         block registry, clip bank + grade, FX primitives, type canvas, film finish
[4] AUDIO          untouched instrumental + procedural SFX layer (+ optional background commentary drops)
[5] LOOK           B&W master first; then swap variants (accent-ink type, colour, colour-in-one-block)
[6] PREVIEW        reviewer's preview size -> strip + numbers -> approve or note -> back to [2]-[5]
[7] MASTER         first-generation single pass from the engine -> delivery encode -> AAC mux -> out/
[8] VERIFY         stat + full decode + review + swap/chroma audit + native-cadence strips -> PASS
[9] PACKAGE        poster, contact sheet, README row/section/rebuild commands, credits; keep old files
```

Details per step are in the references; the rest of this file is the essential contract.

---

## Timeline model (what every variant shares)

- **Time is integer frames at the project fps.** `f` plays at `f / FPS` s and covers `[f/FPS, (f+1)/FPS)`. Pick the
  fps before editing (30 fps is the default for internet/broadcast archive) and never mix rates inside the timeline.
- **Blocks are a contiguous partition.** Each block is `(f0, n)`; `BLOCKS[i+1].f0 == BLOCKS[i].f0 + BLOCKS[i].n`;
  the sum of `n` equals `TOTAL` (≈ duration × fps). Local frame `l = f - f0` drives every animation in a block.
- **House geometry (default, not law):** 1920×1080 canvas at 30 fps; `BAR = 138` top and bottom → active band
  804 px high (≈ 2.39:1) for footage; bars are `BLACK = 4.0` (not 0) on footage blocks and pure black on
  full-frame cards. Other aspects work the same way: one active band + HUD in the bars + optional full-frame cards.
- **Beat grid:** for a track at `BPM` with beat origin `t0`, beat `n` sits at `t0 + n·60/BPM` s. Derive `t0` from
  the decoded song (first real downbeat/onset), not from `t = 0`. A bar is four beats. On-beat cuts should land
  within ±2 frames; mid-beat cuts are deliberate accents.
- **Worked example (SEVEN.):** 103 BPM, `t0 = 0.048 s` → beat `0.048 + n·0.5821 s`, bar = 70 frames (2.333 s);
  13 bars + a 116-frame finale = 1026 frames = 34.2 s; 42 blocks.

**Changing the timeline:** edit the block table, recompute every downstream `f0`, then re-render every affected
range and **prove** with a frame-by-frame comparison that untouched ranges are still aligned. One changed block
length ripples through all later blocks, their audio cues and any cached chunks.

---

## Engine components (mental model)

| Component | Role | Key detail |
|---|---|---|
| **Block registry** | ordered list `{f0, n, fn, full, chapter, dim, fade_out, grain, bloom}` via a `@block(...)` decorator | `fn(f, l, n)` returns `(image, tags_fn)`; sorted by `f0`; `block_for(f)` finds the block; assert invariants every run |
| **Clip bank** | named clips in one or more clip directories | keep only a few decoded clips in RAM (LRU); `active(name, idx, zoom, dx, dy)` → graded active band; `full_look(...)` → graded full frame |
| **B&W grade** | contrast curve with clarity and highlight shoulder | luma mix, black/white points, gamma, smoothstep contrast, unsharp clarity, shoulder; see `engine-components.md` for a working formula |
| **Colour grade** | hue-preserving filmic look for colour variants and colour blocks | luminance S-curve, saturation lift around luma, warm-highlight / cool-shadow split tone, per-channel halation, shared mono grain |
| **FX primitives** | echo, zoom/motion blur, lens streak, light sweep, glitch, VHS tear, flash, particles, scrims, dims | pure functions of the image (and `f` where seeded); additive, clipped 0–255 |
| **Type canvas** | all type and line graphics | draw everything in white alpha on a transparent full-frame surface; snapshot RGBA; add a soft drop shadow; composite over the plate in white or accent ink |
| **Film finish** | the pass that makes it one film stock | highlight bloom, vignette, gate weave, flicker, two-layer grain, rare dust/scratch, optional fade — shared by footage and cards |
| **Encode / mux** | frames → video, audio → AAC | pipe raw frames into ffmpeg; delivery encode; mux copies the video stream and encodes the audio |
| **Audio builder** | instrumental + SFX + optional commentary layers | mix without ducking, loudness-normalise, write PCM, mux AAC |

Full signatures, working formulas and code patterns: [references/engine-components.md](references/engine-components.md).

---

## Variant swaps — the four recipes

All four preserve the timeline. Render them from the current engine (or read frames from the approved master for
a preview), never from stale intermediates.

### A. White type → accent-ink type

- Keep the B&W plate, FX and finish identical. Replace only the ink colour at composite time: instead of
  `out·(1−a) + white·a`, composite `out·(1−a) + ink·a` in RGB, then run the RGB finish (same bloom, vignette,
  weave, flicker, grain, dust, fade as the mono finish, but per-channel halation and luminance-driven shared
  grain).
- Pick an exact ink value and stick to it (e.g. Rosso Corsa `#FF2800` = `(255, 40, 0)`), never pure `#FF0000`.
  Verify decoded glyph pixels are close to the ink and footage pixels stay neutral (no chroma in the plate).
- Expect a larger file and bitrate than the B&W master (colour type costs chroma bits).

### B. B&W → full colour

- A parallel engine with the **same block table, edges, tags, FX and audio**; only clip handling, grading and
  finishing change: RGB frames, colour grade, per-channel bloom, warm-white streaks, monochrome grain shared
  across channels.
- Keep the two engines in sync by convention: identical block `f0/n`, identical tag functions, identical copy and
  timings. Verify block edges match and the audio MD5 matches the other masters.
- Colour is an alternate, not automatically better. Offer a reasoned view: B&W usually unifies mixed eras and lets
  type own the frame; colour wins where the colour *is* the story (a team's red era, overtakes between liveries).

### C. Colour inside one block of a B&W film

- Re-render **only** the swapped block in colour; everything else comes from the approved reference master (for a
  preview) or the current engine (for a master).
- Composite order for the block: zeroed RGB plate (**letterbox bars stay black**) → colour band inside the active
  area → scrim → type/graphics in the variant's ink on top → RGB finish.
- **Pick clips that read colour.** A clip can be "in colour" and still look monochrome (black clothing, grey
  architecture, white suit). Measure picture chroma per candidate and swap near-grey clips for saturated clips
  that carry the same meaning; add a modest saturation lift if needed.
- Verify: non-swapped frames must be shift-0 identical to the reference; swapped frames must show chroma far above
  the B&W neighbours; bars must stay neutral; and the block *after* the swap must be the correct next block (not a
  replay of the swapped block).
- Keep the tooling general: pass the block's frame range, band geometry and clips as parameters.

### D. A variant of a variant (e.g. accent-ink type + colour block)

Build it like C with the ink-type renderer as the base for every non-swapped frame. One render loop, one encode,
one mux. A single first-generation pass is cleaner and faster than splicing.

**The stale-cache rule (learned the hard way):** a variant spliced into a chunk file rendered before a timeline
edit ended up one block behind: the swapped block played, then the *same block replayed in B&W* with the wrong
blocks after it. That was the reviewer's "the ending of that section is still black and white". Detection method
(shift search over every frame) is in [references/timeline-and-sync.md](references/timeline-and-sync.md); the
post-mortem is in [references/case-study-seven.md](references/case-study-seven.md).

---

## Audio contract

- **Instrumental:** the supplied musical edit, original speed and pitch, full level throughout; no re-timing, no
  pitch tricks, no ducking under any voice or SFX.
- **SFX layer:** sparse procedural accents that mark structure (title, scene launches, chapter landings, lockup
  hits), quiet, built in code. No per-cut whooshes, no ticking, no dedicated sound effect for a spinning list if
  the music already carries it. Verify the active-region count and timings on the rendered layer.
- **Commentary drops (optional):** dry pick → gentle high-pass → cosine edge fades → **room band-pass** (defaults:
  high-pass 280 Hz 12 dB/oct + low-pass 3.2 kHz 24 dB/oct, **no echo, no reverb**) → RMS level with a soft tanh
  ceiling on the layer only → placed as a background layer with long cosine fade-in / fade-out envelopes. Align
  key words to the action or to the hit they comment on.
- **Mix:** `instrumental + sfx_gain·sfx + commentary_layers`, fx gain ≈ 0.8 in the worked example. Never
  side-chain or automate the song.
- **Mastering:** target integrated loudness (default −14.0 LUFS for web), loudness range ≈ 5–6 LU, true peak
  ≤ −1.0 dBTP after AAC. Compute gain from the raw mix's measured LUFS; apply straight gain if the resulting true
  peak is safe, otherwise use a transparent limiter and record it.
- **Audio-only passes do not touch picture:** rebuild the mix, remux with `-c:v copy` into every master. All
  masters then share one decoded-audio MD5 (`ffmpeg -i f -map 0:a -f md5 -`).

Details and the worked example's measured levels: [references/audio-craft.md](references/audio-craft.md).

---

## Rendering contract

- **Preview = reviewer's preview size only.** When the reviewer asks for 720p previews, deliver 1280×720 (e.g.
  CRF 18 slow via raw RGB pipe, same audio mix AAC). Never hand over a full-resolution "preview". Previews are for
  look approval; they may be read from the approved reference master with only the swapped range re-rendered.
- **Master = full resolution, first generation, single pass from the engine.** Raw RGB24 → ffmpeg `libx264
  -preset slow -crf <delivery crf>` with `-r FPS -fps_mode cfr`, a 2 s GOP, bt709/tv tags and `+faststart`; then
  mux audio with `-c:v copy -c:a aac -b:a 320k -ar 48000 -ac 2 -shortest -movflags +faststart`. Target size and
  bitrate follow from resolution, grain and content — do not promise a specific MB.
- **Chunks are a resumable cache, not a delivery format.** Fixed frame ranges rendered at higher quality, then
  concatenated and re-encoded, are acceptable only while every chunk comes from the *same* engine state. On any
  timeline edit, re-render every affected chunk. If in doubt, render once.
- **Detach long renders** (`setsid nohup … > log 2>&1 &`, echo an exit marker to the log) so a tool timeout cannot
  kill them; watch the log for progress/ETA instead of tight polling.
- **Playback:** deliver standard encode settings (e.g. H.264 High + AAC-LC in MP4 with faststart) — it plays in
  browsers, app viewers, phones and any working player. If one local player refuses, verify the file first; a
  missing codec plugin in the player is not a reason to change the file.
- **Checks that must pass on the delivered file:** expected frame count and duration, constant frame rate, full
  decode clean, loudness targets, decoded-audio MD5 as expected, A/V offset 0.0 ms, variant swap audit clean.
  Thresholds and worked-example values are in [references/rendering-and-delivery.md](references/rendering-and-delivery.md).

---

## Verification gates

| Gate | How | Pass condition | Worked example |
|---|---|---|---|
| Container / atoms | `verify_master.py` | index atom before media data (faststart); atoms tile the file | moov at 32, mdat to EOF |
| Streams | ffprobe | expected codec/profile/pixel format/colour tags, CFR fps, resolution, audio params | H.264 High@L5.0, yuv420p, bt709/tv, 30/1, 1920×1080, AAC-LC 48k stereo |
| Full decode | `ffmpeg -v error -xerror -i f -f null -` | exit 0, no output | clean |
| Cadence | PTS deltas of video packets | every delta = 1/fps (within 5 ms) | 1026 packets, worst 0.001 ms |
| Loudness | `ebur128=peak=true` on the delivered file | target ±0.2 LUFS, LRA in expected band, TP ≤ −1.0 dBTP | −14.0 / 5.6 / −1.8 |
| Audio identity | decoded-audio MD5 | same MD5 in every master sharing the mix | one MD5 across all five files |
| A/V sync | `review.py` (or container start + correlation) | offset 0.0 ms, both streams start 0 | 0.0 ms |
| Motion | review inspect / tempo | no irregular timestamps, no doubled frames, no low-motion runs; only intended near-solid fade | near-solid fade only |
| Alignment | `audit_swap.py` vs reference master | shift 0 on every unchanged frame; mean diff ≈ 1/255 | mean 1.20, max 1.48 |
| Colour scope | `audit_swap.py --chroma` | swapped frames clearly coloured; neighbours B&W; bars neutral | 27–108 vs 0.5–3.7; bars ≤ 1.3 |
| Look | full-res stills + native-cadence strips | every transition, card and swapped block correct at f±1 | strips around every cut |

Run `scripts/verify_master.py` and `scripts/audit_swap.py` first; then `review.py`; then look at strips.

---

## Dos and Don'ts (the short list)

**Do**
- Do make the timeline a contiguous integer-frame table and assert it sums to `TOTAL` on every run.
- Do render masters from the current engine in one first-generation pass; keep previews at the requested size.
- Do compare every variant to its reference with a per-frame shift-0 diff and a shift search on outliers.
- Do measure picture chroma per clip before trusting a colour swap; swap near-grey clips.
- Do keep letterbox bars neutral black with the type drawn over them; verify bar neutrality numerically.
- Do keep the instrumental at original speed/pitch at full level, never ducked.
- Do place commentary as band-passed background layers with long cosine fades; align key words to picture/hits.
- Do verify from the decoded master (ffprobe, ebur128, MD5, review, strips) before saying a file is done.
- Do label and quarantine broken/stale outputs (descriptive suffix in an `old/` folder) so nobody reopens them.
- Do record every pass in the docs: file, size, codec, loudness, audio MD5, what changed, what was checked.

**Don't**
- Don't splice fresh frames into old chunks or reuse a chunk after the timeline changed.
- Don't rely on module-level globals that can be reassigned (e.g. a film length overwritten by a list length).
- Don't deliver full-resolution previews when the reviewer asked for a smaller preview.
- Don't claim frames are colour/identical without checking the whole relevant range against the reference.
- Don't put a voice in front of the song, duck the song, or add echo/reverb to a "room" drop.
- Don't add technical self-labels, song-title words, duplicate sections, or type that competes with the subject.
- Don't change codec/profile to satisfy one broken local player; verify the file independently.
- Don't overwrite or re-encode an approved master to make a variant — build the variant separately.
- Don't leave the reviewer guessing: give the file link, a strip that shows the fix, and the numbers.

The exhaustive list is in [references/dos-and-donts.md](references/dos-and-donts.md).

---

## Pitfalls that actually bit (read before touching a variant)

1. **Stale chunks = silent timeline shift.** A variant spliced into a chunk rendered before a timeline edit was
   one block (~17 frames) behind after the swap; the swapped block replayed in B&W and the wrong cards followed.
   Only a per-frame comparison against the master exposed it. Build previews from the approved master; build
   masters from the engine.
2. **A module global that meant two things.** A film-length global was reassigned later in the module to a list
   length (34), so an external render script produced a 1.1 s "master" and succeeded. Always pass the frame count
   explicitly and assert it before muxing.
3. **A "colour" clip that reads monochrome.** Near-grey footage (dark clothing, grey buildings) has picture chroma
   close to B&W. Measure candidate clips; replace with saturated clips from the same era; lift saturation slightly.
4. **The first diagnosis was too narrow.** Measuring only the intended block "proved" it was colour while the
   frames right after it replayed the block in B&W. Audit the block, its neighbours and the following blocks.
5. **Full-resolution previews frustrated the reviewer**, who wanted previews at one size so the final master stays
   special. Honour the preview format.
6. **Bars must stay black with type over them.** Compose the swapped block on a zeroed RGB plate with the colour
   only inside the active band; check bar spread.
7. **A local player said "codec not supported".** The player was missing its FFmpeg/codec plugin and failed on
   every H.264 file, including approved masters. Fix the player, not the file.
8. **Commentary leading picture.** A call started ~0.35 s before the action it described; moving the audio layer
   (picture untouched) fixed it.
9. **Echo and in-front voice were rejected**, as was ducking the song. A room is a band-pass plus level plus long
   fades — not a delay.
10. **`TypeError` on a tag call** (passing an alpha kwarg to a drawing helper whose signature didn't have it) —
    read the signature before calling shared drawing helpers from a variant renderer.

---

## Working with the reviewer

- Treat their words as the spec. Each note ("make it feel like part of a room", "add back what was after X",
  "put that line on top and bigger", "go back to the accent ink") maps to one concrete change.
- Reply with: what changed, the file link, a visual proof strip, the numbers (size, codec, loudness, audio MD5,
  checks), and what stayed untouched. Flag anything you did not verify.
- When asked "which is better?", give a reasoned opinion tied to the work, then follow their decision.
- When asked to "go through it and check properly", reproduce first, find the root cause, fix it, and show
  before/after evidence — never argue from an earlier partial check.

---

## Related skills and tools

- `source-anything` (separate repo `spaxe-dev/source-anything`) — find, verify, download and credit real footage.
- `cinetic-studio` (`~/.agents/skills/cinetic-studio`) — `review.py` (container/decode/CFR/audio/A-V offset/flash
  candidates/sheets), `tempo.py` (changed-area pace), plus script-first design discipline.
- `verification-before-completion` — the general gate habit this skill applies to film masters.
- The scripts in `scripts/` are standalone (see each file's header for usage); the repo's `scripts/verify.ps1`
  validates skill structure and links, never runs them.
