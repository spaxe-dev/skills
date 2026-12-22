# Timeline and sync — frame math, block edits, A/V alignment

A 34-second film has ~1,000 opportunities to be one frame late. This file is the arithmetic and the audit
methods that make "in sync" a provable statement.

---

## 1. Time is integer frames at 30 fps

```
frame f  ->  t = f / 30 s          frame f covers [f/30, (f+1)/30)
time t   ->  f = round(t * 30)     (use int(round(...)) consistently; never mix floor and round)
```

Worked conversions used constantly in SEVEN.:

| time (s) | frame | time (s) | frame | time (s) | frame |
|---|---|---|---|---|---|
| 0.000 | 0 | 11.633 | 349 | 21.067 | 632 |
| 0.567 | 17 | 12.800 | 384 | 22.733 | 682 |
| 2.333 | 70 | 13.967 | 419 | 23.867 | 716 |
| 7.000 | 210 | 14.667 | 440 | 24.367 | 731 |
| 11.633 | 349 | 17.500 | 525 | 27.967 | 839 |
| | | 18.067 | 542 | 30.333 | 910 |
| | | 18.633 | 559 | 34.200 | 1026 (end) |

A block `(f0, n)` occupies `[f0, f0+n-1]` inclusive; time range is `[f0/30, (f0+n)/30)`. The end frame `f0+n`
belongs to the next block. The film's last frame is `TOTAL-1 = 1025`.

---

## 2. The beat grid

For the supplied instrumental (103 BPM, beat origin offset ≈ 0.048 s):

```
beat(n) = 0.048 + n * 0.5821 s        (60/103 = 0.58252 s per beat)
bar(k)  = beat(4k)                    one bar = 2.330 s = 69.9 frames -> 70 frames on the edit grid
```

- 13 bars × 70 f = 910 f = 30.333 s, then a 116-frame finale (30.333–34.200 s).
- "On-beat" cuts should sit within **±2 frames** of a beat (≈ ±67 ms; perceptually tight when the visual event is
  the cut itself). ±1 frame is better for hard hits (claps, kicks, the drop).
- Mid-beat cuts (e.g. 15.367, 16.233, 17.033, 24.367, 25.833, 26.400 s) are deliberate accents — half-beat or
  two-thirds positions that push the montage. They stay unchanged unless the section is re-cut.
- Measure the grid from the audio (onset/energy peaks, or a tap tempo), don't assume BPM = round number:
  the README's `0.048 + n·0.5821` came from the decoded song and matched the claps.

SEVEN. cut-to-beat audit (final pass, beat = 0.048 + n·0.5821 s):

| event | cut time | beat | delta | verdict |
|---|---|---|---|---|
| orbit start | 17.500 s | 17.512 | −12 ms | on-beat |
| CROWN 07 (first clap) | 18.067 s | 18.078 | −11 ms | on-beat |
| RED CHAPTER card | 18.633 s | 18.677 | −44 ms | on the drop/fade (≈ 1.3 f early, accepted) |
| champagne spray | 12.800 s | 12.788 | +12 ms | on-beat |
| aerial | 22.733 s | 22.752 | −19 ms | on-beat |
| final lockup | 30.333 s | 30.320 | +13 ms | on-beat |
| `SEVEN.` hit | 31.533 s | 31.484 | +49 ms | slightly late so the word lands *after* the transient |

If a cut is more than ±2 frames off a beat, either move the cut or record why it is deliberately off.

---

## 3. Block table = single source of truth

Invariants (assert them in a script, e.g. in the render entrypoint):

```
BLOCKS[0].f0 == 0
BLOCKS[i+1].f0 == BLOCKS[i].f0 + BLOCKS[i].n     for all i
BLOCKS[-1].f0 + BLOCKS[-1].n == 1026
no overlaps, no gaps, n >= 1
```

Every animation inside a block reads the **local frame** `l = f - f0` (0…n-1), so moving a block means changing
(f0, n) only — content follows. In block functions, `f` is used only for global randomness (glitch seeds, finish
grain indexing, dust), never for timing.

### Moving / resizing a block: the ripple procedure

1. Change `(f0, n)` of the block(s) in the engine; re-sort `BLOCKS` by `f0`.
2. Recompute `f0` of every later block so the table stays contiguous and sums to `TOTAL` — or add/remove frames at
   the end if the total duration must not change (in SEVEN. the total stayed 1026; sections were re-cut inside).
3. Assert the table. Print the 42 `(f0, n, fn.__name__)` rows and diff against the previous table by hand.
4. Re-render the affected chunk range(s) — and only those — if you are chunk-rendering; otherwise re-render the whole
   master in one pass.
5. Check the audio cues: any commentary drop, SFX region or fade tied to a time that moved must follow the picture.
6. **Prove alignment:** compare the new render to the previous one frame-by-frame. Before the first edited block:
   shift 0, tiny diff (encoding noise). Inside the edited range: big diff (expected). After the edit: either
   shift 0 again (if you re-cut in place without net length change) or a constant shift equal to the net frame
   change. Any *other* shift is a bug.

Example: `SIX TITLES. ONE TEAM.` was moved from bar 6 (11.63–13.97 s, 70 f) to be the bar-6 card at 2× speed
(35 f) and the freed 35 frames became the Silverstone champagne beat (384–418), pushing everything back into bar
6; the orbit was moved to 17.50 s and cut at 17 f. After that pass every block edge from f440 was identical to
the earlier approved cut except the intended new blocks (champagne f384, orbit f525, CROWN 07 f542, TGH f632).

### Cutting a long montage short (the orbit)

The Record Book's full lap is 70 frames / 34 records (`TRANS_W = [5,4,4]+[3]×8+[2]×10+[1]×13`), designed for an
earlier 2.3 s slot. The final cut plays only its first **17 frames (records 1–5)** and cuts to the next block at
17.07 → 18.07 s on the clap. Because the schedule is computed from `l` and not stored per frame, cutting it is a
one-line block change: `@block(525, 17, ...)` instead of `@block(..., 70, ...)`. Keep the schedule untouched so the
longer version can come back.

### Frame level of architecture: what happens when you add 1 frame

Adding 1 frame to block k shifts every later block by +1; the whole film becomes 1027 frames unless you remove a
frame later. If the film must stay 34.2 s, compensate inside the same section and re-verify all cuts against the
beat grid.

---

## 4. Clips and source timing

- Clips are extracted at **1920×1080, 30 fps, CFR**, as `.mp4` (libx264 `veryfast` CRF 11, yuv420p) into
  `work/bwfx/clips/` or `work/remake/clips/`. The engine reads clip frames at 30 fps and treats `idx` as clip
  frame number.
- `tools/ext_clips.py` spec: `(name, src_id, source_seconds, n_out_frames, speed, zoom, cx, cy)`.
  - `setpts=(PTS-STARTPTS)/speed` for slow motion (0.5–0.78 typical; 1.0 for real-time);
  - source fps map (`SRC_FPS`: 50 fps F1 uploads, one 25 fps, one 30 fps) → `fps=30` normally;
    `minterpolate=fps=30` only when `src_fps × speed < 27.5` (needs motion interpolation);
  - crop: `cw = round(1280/zoom/2)*2`, `ch = cw*9/16`, `x0 = round(cx*1280 - cw/2)` clamped to source — crop from the
    1280×720 proxy and scale with lanczos to 1920×1080 (so `zoom` is relative to a 1280×720 frame);
  - output `-frames:v n`, `-r 30`; the script checks `got >= n` afterwards.
- 21 longer/re-timed clips were extracted for celebrations and endings; ten source videos total.
- Clip index budget: e.g. `x24_spray` 35 f, `x22_tgh` 50 f, `x20_raise` 28 f, `x20_hold` 40 f, `x25_fists` 36 f,
  `x26_wall` 116 f. A block that plays `l = 0..n-1` maps to clip frame `idx0 + l` (often clamped).

---

## 5. A/V sync: three independent checks

1. **Container-level.** `ffprobe`: both streams start at 0.000 s; `format.start_time == 0`; `review.py` reports
   `audio.offset_ms == 0.0`. AAC encoder priming is handled by the container edit list; no manual trim needed.
2. **Decoded-audio identity.** All masters mux the same `work/bwfx/audio_mix.wav` with the same AAC command, so
   `ffmpeg -v error -i master.mp4 -map 0:a:0 -f md5 -` returns the same MD5
   (`95b45d7c3cad5d0b87094502f8d89792` for SEVEN.). Any mismatch means a different mix or a different encode —
   find out which before delivery.
3. **Signal-level lag.** Decode the delivered AAC to PCM, cross-correlate against the source WAV in 3 s windows at
   several points (5 s, 17 s, 26 s); the peak lag must be **0 samples** (AAC + MP4 can otherwise introduce
  1024/2048-sample priming offsets). In SEVEN. the decoded audio lagged the mix by 0 samples at all three windows.

```python
# sketch — requires soundfile/scipy; decode with: ffmpeg -i master.mp4 -map 0:a -ac 1 -ar 48000 -f f32le - | ...
# a = decoded mono, b = mix mono; window at t0..t0+3 s; lag = argmax cross-correlation - len(window)+1
# lag == 0 means sample-exact; a lag of ~1024/2048 means an unhandled AAC priming offset.
```

**CFR cadence check:** `ffprobe -select_streams v:0 -show_entries packet=pts_time -of csv=p=0 master.mp4` → sort →
every delta must be 1/30 s (0.033333 ± 0.000005). `verify_master.py` does this. `review.py` also flags
`irregular_timestamps` / `possible_doubled_frames` after decoding.

---

## 6. Commentary / voice sync

The audio layers are placed by time and verified against picture by **word onset**, not by feel:

- **Through goes Hamilton!** (2022 British GP). The dry pick is 1.91 s (source 295.34–297.25 s; +0.30 s tail on a
  150 ms fade-out). In the mix it is placed from **21.35 s**: "through" ≈ 21.51, "goes" ≈ 21.8–22.3, "Hamilton!"
  ≈ 22.3–23.0. Picture: the Mercedes enters frame ≈ 21.95, three-wide 22.1–22.27, through ≈ 22.35–22.5, the pass
  completes before the cut to the aerial at 22.73 s.
  - **The failure found in the sync pass:** the call originally started 0.35 s earlier (21.00 s) so "through goes"
    arrived ≈ 0.8 s before the car entered frame. The fix was moving the layer **+0.35 s** (21.35 s) — audio only,
    picture untouched.
- **"...seven-time champion of the world."** (2020 Turkish GP): dry pick = "Lewis Hamilton" 16.92–17.94 s +
  60 ms gap + "seven-time champion of the world" 20.75–23.71 s, concatenated and sped 1.13× with pitch preserved
  (`atempo=1.13`). Placed from **30.574 s**; fade-in 30.574–31.08 covers the name; **"seven-time" lands on the
  big `SEVEN.` slam at 31.53 s (frame 946)**; fade-out 33.25–34.20 follows the picture fade.
- **Envelopes**: cosine `0.5 − 0.5·cos(πu)` fade-in/out, long (0.4–1.1 s) so the drops breathe in and out rather
  than cut; never an abrupt start.
- **Method for aligning a new drop:** transcribe (whisper or listen with timestamps) to get word onsets inside the
  dry pick; decide the target picture frame for the key word; compute `start = target_time − word_offset`; trim
  the pick so the first word starts where you want (the pick may begin with silence/breath); then verify by
  measuring the word's energy onset in the final mix or by re-transcribing the **dry** layer (a full-level song
  hides background words from ASR — that is expected and fine; verify from the dry pick and from RMS levels).
- **Level checks:** voice layer ≈ 6–7 dB below the song in total RMS, and +6 to +9 dB above the music in the
  600–3500 Hz speech band so it stays intelligible without being loud. Song RMS must stay continuous across the
  drops (no ducking): 0.25 s RMS windows in SEVEN. show no dip.

---

## 7. Variant alignment audit (the shift search)

This is the audit that caught the stale-chunk bug. `scripts/audit_swap.py` automates it.

**Inputs:** variant master/preview and the reference master (the approved cut the variant derives from).

**Method:**
1. Decode both files sequentially; resize every frame to 320×180 thumbnails (`cv2.INTER_AREA`).
2. For every frame `n`, compute `diff[n] = mean(|ref[n] − var[n]|)` (0–255 scale). On independently encoded
   masters of the same picture this is ~0.9–1.2; on a 720p preview vs 1080p master ~0.87.
3. **Unchanged frames must have `diff ≤ 2–4`.** Anything above 4 outside the declared swap range is a failure.
4. For every unchanged frame that fails, search `m` in `n ± 25`: if the best match is `m ≠ n`, the frame is
   **shifted** → timeline bug (stale chunk, wrong cache, wrong mapping). Record `(n, shift, diff, own_diff)`.
5. Compare changed frames to expected content (strip) and, for colour swaps, run the chroma audit.

**SEVEN. numbers:**
- red+colour orbit master vs red-font master: 1009 non-orbit frames mean 1.20, max 1.48, none > 4; orbit frames
  diff 5.4–36.6 (bigger where the picture clip was swapped: record 3 = 36.2–36.6).
- 720p preview vs red master: non-orbit mean 0.87, max 1.19.
- Stale-chunk exp2 vs red master: frames 542–593 all best-matched `ref[n − 17]` with diff ~0.7–0.9 — an exact
  17-frame shift. The mapping printed: exp2 f542→ref 525 … f593→ref 576. In content: f542–558 = the orbit again
  (B&W red type), f559–575 = CROWN 07, f576–593 = part of the RED CHAPTER card, then f594 snaps back to fists.
- In the stale exp1 (B&W + colour orbit, white type): frames 542–593 matched `ref[n−17]` too — the sequence went
  colour orbit → RED CHAPTER card (skipping CROWN 07) → garage → part of fists → resync at 594.

**Why it happens:** chunk files were rendered with an older engine state (`c2.mp4` from 04:56 / 05:23), then a
timeline edit moved blocks after frame ~414. Splicing the new frames only where you *think* they belong leaves the
rest of the chunk 17 frames behind. **Rule:** never build a variant by editing one block inside a chunk file from
a previous pass. Build previews by reading frames from the approved master and overriding only the swap range;
build masters from the current engine in one pass.

**Expected diff profile of a legitimate colour swap** (SEVEN. orbit, 1080p): frames where only the grade changed
(records 1, 2, 4, 5) diff 5.4–15.8; the frame where record 3's clip was swapped diff ~36. On a 720p preview the
numbers are similar (5.5–36.8). If a frame you expect to change has diff < 1, the swap did not reach it.

---

## 8. Chroma alignment audit (for "is it really colour?")

For each frame in the neighbourhood of the swap (e.g. 515–560):

- **picture region:** active band, right side only (avoid the dial/type): x 1000–1900, y 200–880 at 1080p
  (scale proportionally for 720p). Compute per-pixel `max(R,G,B) − min(R,G,B)`; report mean, `% > 25`.
- **letterbox bars:** plain bar rows without type (top rows 0–55, bottom rows 1025–1080 at 1080p); mean luminance
  and mean channel spread. They must be neutral black (spread ≤ ~1.5; SEVEN. 0.46–1.3).
- **left dial region** (optional): x 30–700, y 300–800 — chroma rises when red type is drawn there.

SEVEN. reference values (1080p master):

| frame | picture chroma | % > 25 | what |
|---|---|---|---|
| 524 (CROWN 06, B&W) | 3.35 | 2.4 | red cursor/dust only |
| 525–527 (record 1, 2020 face) | 37.4 / 32.3 / 32.2 | 45–50 | teal/blue |
| 528–531 (record 2, 2008 suit) | 46.1 / 40.3 / 39.8 / 37.9 | 63–67 | warm/red |
| 532–535 (record 3, PETRONAS visor) | 28.5 / 28.3 / 27.2 / 28.1 | 34–40 | purple/gold/red |
| 536–539 (record 4, 2014 smile) | 40.6 / 37.4 / 37.2 / 36.5 | 50–52 | red jacket |
| 540–541 (record 5, Ferrari red) | 107.8 / 99.1 | 90–94 | bright red |
| 542 (CROWN 07, B&W) | 0.54 | 0.2 | pure B&W |

Threshold used: every swapped frame must measure ≥ ~25 picture chroma and its B&W neighbours ≤ ~4. A colour
clip that measures near its B&W neighbours is not a colour clip — replace it.

---

## 9. Determinism & reproducibility

- All per-frame PRNG is seeded from `f` (and a fixed `seed`): `random.Random(seed*9973 + f*131)` in `glitch`,
  `random.Random(191985 + f*104729)` in `finish`/`finish_rgb`, particle seeds `seed*131 + 7` with positions driven
  by `f`.
- Weave/grain banks are indexed by `f` — the same frame rendered alone in a fresh process is identical to the
  same frame in a full render.
- Because of this, chunked renders equal single-pass renders frame-for-frame (same code): chunks are safe **only**
  when all come from the same engine state (same files, same timeline).
- No dependence on wall clock, system random, thread order or cache state. Concurrency (e.g. 2 renders at once)
  changes speed only.
- Record the render command, CRF, preset and engine arguments in the rebuild docs so the master can be reproduced.

---

## 10. Quick diagnostics (when something is off)

| Symptom | First checks |
|---|---|
| "the ending of X is still B&W / wrong" | `audit_swap.py` vs reference; print `(f0,n)` table; inspect frames at the block's end ± 20; suspect stale chunk |
| frames after an edit look shifted | shift search `ref[n+shift]`; compare exact shift to the edit's net frame delta |
| variant has same content at wrong frame | confirm the variant builder read the current master or engine; check any chunk timestamps/mtimes vs engine mtime |
| audio feels late/early | container start times, `review.py` offset, cross-correlation lag, word onset vs picture frame |
| file "not supported" in a player | `ffmpeg -v error -xerror -i f -f null -`; `verify_master.py`; test another player; check the player's codec plugin (VLC `vlc-plugin-ffmpeg`) |
| short master (1.13 s) | a `TOTAL`-style module global was overwritten; assert frame count == 1026 |
| black frames / flashes | `review.py` `near_solid_runs` / `local_flashes_xy`; inspect strips at native cadence |
| loudness drift | ebur128 of the final AAC (not the WAV); AAC can raise true peak ~0.2 dB; verify audio MD5 unchanged |
