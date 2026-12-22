# Timeline and sync — frame math, block edits, A/V alignment

A short film has hundreds of opportunities to be one frame late. This file is the arithmetic and the audit methods
that make "in sync" a provable statement. Worked-example numbers live in
[case-study-seven.md](case-study-seven.md); values here are formulas and defaults.

---

## 1. Time is integer frames

```
frame f  ->  t = f / FPS          frame f covers [f/FPS, (f+1)/FPS)
time t   ->  f = round(t * FPS)   (use round consistently; never mix floor and round)
```

At 30 fps one frame is 33.333 ms. Worked-example conversions (30 fps, 34.2 s, 1026 frames):

| time (s) | frame | time (s) | frame | time (s) | frame |
|---|---|---|---|---|---|
| 0.000 | 0 | 11.633 | 349 | 21.067 | 632 |
| 0.567 | 17 | 12.800 | 384 | 22.733 | 682 |
| 2.333 | 70 | 13.967 | 419 | 23.867 | 716 |
| 7.000 | 210 | 14.667 | 440 | 24.367 | 731 |
| 17.500 | 525 | 18.067 | 542 | 30.333 | 910 |
| 18.633 | 559 | 27.967 | 839 | 34.200 | 1026 (end) |

A block `(f0, n)` occupies `[f0, f0+n-1]` inclusive; its time range is `[f0/FPS, (f0+n)/FPS)`. The end frame
`f0+n` belongs to the next block. The film's last frame is `TOTAL-1`.

---

## 2. The beat grid

For a track at `BPM` and beat origin `t0` (seconds):

```
beat(n) = t0 + n * 60 / BPM
bar(k)  = beat(4k)
frames per bar = 4 * 60 / BPM * FPS      (round to an integer bar length, or keep exact beats)
```

- **Find `t0` empirically** from the decoded song: first clear downbeat/onset, or the phase that makes the main
  hits line up. Do not assume `t0 = 0`. A quick check: cross-correlate an onset-strength envelope with a constant
  tempo comb of period `60/BPM` and pick the offset with the strongest response.
- **Cut on the grid.** On-beat cuts should land within **±2 frames** (at 30 fps ≈ ±67 ms; ±1 frame is better for
  hard hits: clap, kick, drop). Mid-beat cuts are deliberate accents (half-bar, two-thirds) — record why.
- **Fit the timeline length to the song** (or the song edit to the timeline): bars × frames-per-bar + finale =
  `TOTAL`. Worked example: 103 BPM, `t0 = 0.048 s` → beat `0.048 + n·0.5821 s`, bar = 70 frames (2.333 s); 13 bars
  (910 f) + 116-frame finale = 1026 f = 34.2 s.

Cut-to-beat audit table (worked example):

| event | cut time | nearest beat | delta | verdict |
|---|---|---|---|---|
| list start | 17.500 s | 17.512 | −12 ms | on-beat |
| crown-07 cut | 18.067 s | 18.078 | −11 ms | on-beat (first clap) |
| chapter card | 18.633 s | 18.677 | −44 ms | on the drop, ~1.3 f early — accepted, not an on-beat cut |
| champagne shot | 12.800 s | 12.788 | +12 ms | on-beat |
| aerial | 22.733 s | 22.752 | −19 ms | on-beat |
| final lockup | 30.333 s | 30.320 | +13 ms | on-beat |
| giant title hit | 31.533 s | 31.484 | +49 ms | slightly late so the word lands *after* the transient |

If a cut is more than ±2 frames off a beat, either move it or document why.

---

## 3. Block table = single source of truth

Invariants (assert them on every run):

```
BLOCKS[0].f0 == 0
BLOCKS[i+1].f0 == BLOCKS[i].f0 + BLOCKS[i].n     for all i
BLOCKS[-1].f0 + BLOCKS[-1].n == TOTAL
n >= 1, no overlaps, no gaps
```

Every animation inside a block reads the **local frame** `l = f - f0` (`0…n-1`), so moving a block means changing
`(f0, n)` only — content follows. Block functions may use global `f` for global randomness (FX seeds, grain
indexing, dust), never for timing.

### Moving / resizing a block: the ripple procedure

1. Change `(f0, n)` of the block(s) in the engine; re-sort `BLOCKS` by `f0`.
2. Recompute `f0` of every later block so the table stays contiguous and sums to `TOTAL` — or add/remove frames at
   the end if the total duration must change (prefer compensating inside the section so duration stays fixed).
3. Assert the table. Print all `(f0, n, fn.__name__)` rows and diff against the previous table by hand.
4. Re-render every affected chunk range — or re-render the whole master in one pass.
5. Check audio cues: any commentary drop, SFX region or fade tied to a time that moved must follow the picture.
6. **Prove alignment:** compare the new render to the previous one frame-by-frame. Before the first edited block:
   shift 0, tiny diff (encoding noise). Inside the edited range: big diff (expected). After the edit: either shift 0
   again (in-place re-cut, no net length change) or a constant shift equal to the net frame change. Any *other*
   shift is a bug.

Worked example: a card was sped to 2× at the start of its bar (70 f slot → 35 f card + 35 f new footage beat);
everything later in that section kept its slots; a moved interlude was cut at 17 of its 70 frames by the next clap.
After the pass every block edge from the first re-cut bar was identical to the earlier approved cut except the
intended new blocks.

### Cutting a long montage short (an accelerating list)

A list can be generated with a full schedule of windows over a full lap (e.g. 34 items in 70 frames: windows
`[5,4,4] + [3]×8 + [2]×10 + [1]×13`) designed for a longer slot. The final cut plays only its first `K` frames
(e.g. 17 → first five items) and cuts to the next block on a musical event. Because position is computed from `l`
and not stored per frame, truncation is a one-line block change: `@block(525, 17, ...)` instead of the full
length. Keep the schedule so the longer version can return.

### Adding 1 frame

Adding one frame to a block shifts every later block by +1; the film becomes `TOTAL+1` unless you remove a frame
later. If duration must stay fixed, compensate in the same section and re-verify every cut against the grid.

---

## 4. Clips and source timing

- **Extract clips to project spec:** fps (default 30) CFR, resolution (default 1920×1080), yuv420p, verified frame
  count, into a clip directory the engine searches.
- **Extraction spec fields:** `(name, source_id, source_seconds, n_out_frames, speed, zoom, cx, cy)`.
  - speed < 1 for slow motion via `setpts=(PTS-STARTPTS)/speed`; speed = 1 real time;
  - source fps differences: resample to project fps (`fps=30`); motion interpolation (`minterpolate`) only when
    `source_fps × speed < ~27.5` (otherwise it ghosts);
  - crop from a proxy/resized frame centred at `(cx, cy)` with even dimensions `cw = round(srcW/zoom/2)*2`,
    `ch = cw*9/16`, clamped to bounds; scale to full resolution with a good filter (lanczos);
  - request exactly `n_out_frames` (`-frames:v n`), then verify decoded count ≥ requested.
- **Longer windows for gestures:** extract more source seconds than the block uses so the gesture completes; the
  engine picks the clip index `idx0 + l` and clamps at the clip end.
- **Index budget:** know each clip's frame count and which blocks use which range (`idx0 + l`); a short clip repeats
  its last frame if you overrun it.
- **Never rename a clip without updating blocks**; block code refers to clips by name only.

---

## 5. A/V sync: three independent checks

1. **Container-level.** Both streams start at 0.000 s; `format.start_time == 0`; `review.py` reports
   `audio.offset_ms == 0.0`. AAC encoder priming is handled by the container edit list; no manual trim needed.
2. **Decoded-audio identity.** Every master that shares the mix muxes the same PCM with the same AAC settings, so
   `ffmpeg -v error -i master.mp4 -map 0:a:0 -f md5 -` returns one MD5 across all of them. A mismatch means a
   different mix or different encode settings — find out which before delivering.
3. **Signal-level lag.** Decode the delivered AAC to PCM and cross-correlate against the source mix WAV in several
   3 s windows across the film; the peak lag must be **0 samples**. (AAC/MP4 otherwise can introduce 1024/2048
   sample priming offsets, or a bad mux can shift audio.) The worked example: 0 samples lag at 5/17/26 s.

**CFR cadence check:** `ffprobe -select_streams v:0 -show_entries packet=pts_time -of csv=p=0 master.mp4` → sort →
every delta must equal `1/FPS` within a few microseconds (`verify_master.py` uses 5 ms). `review.py` additionally
flags irregular timestamps and possible doubled frames after decoding.

---

## 6. Commentary / voice sync

Voice layers are placed by time and verified against picture by **word onset**, not by feel.

1. **Get word timings** inside the dry pick: transcribe with word timestamps, or inspect the envelope/spectrogram.
2. **Pick the target frame** in picture or music for the key word (the action: "passes", the hit: a title slam).
3. **Compute** `layer_start = target_time − word_offset_in_pick` (add a small lead-in if the pick begins with
   breath/silence).
4. **Trim** the dry pick to start where the layer should start; or keep silence and set the start earlier.
5. **Verify** in the mix: measure the word's energy onset in the final mix (or a solo render of the layer) against
   the target frame; check the layer RMS vs the song and in the speech band; check the song's RMS windows across
   the spot (no ducking, no dips).

Worked example: one call started 0.35 s too early ("through goes" ≈ 0.8 s before the car entered frame); moving the
layer +0.35 s fixed it (audio only). For the other drop, the word "seven-time" was aligned to the giant title slam
at 31.53 s by placing the layer at 30.574 s (fade-in 30.574–31.08, fade-out 33.25–34.20).

**Method for aligning a new drop:** transcribe the dry pick for word onsets; decide the target picture frame for
the key word; compute the start; trim; verify from the mix. ASR on the **delivered** file will usually *not*
transcribe background words under a full-level song — that is expected; verify from the dry pick and layer levels.

**Level checks (worked-example targets):** voice layer ≈ 6–7 dB below the song in total RMS and ≈ +6 to +9 dB over
the music in the 600–3500 Hz speech band; song 0.25 s RMS windows across the drop stay within normal variation.

---

## 7. Variant alignment audit (the shift search)

This is the audit that catches stale-cache / timeline bugs. `scripts/audit_swap.py` automates it.

**Inputs:** variant (master or preview) and the reference master it derives from.

**Method:**
1. Decode both files sequentially; resize every frame to a fixed thumbnail (e.g. 320×180, `cv2.INTER_AREA`).
2. For every frame `n`, compute `diff[n] = mean(|ref[n] − var[n]|)` on a 0–255 scale. Independent encodes of the
   same frames differ by ~1; a re-framed preview (720p vs 1080p) by ~0.9.
3. **Unchanged frames must have `diff ≤ 2–4`.** Anything above the threshold outside the declared swap range is a
   failure.
4. For every unchanged frame that fails, search `m` in `n ± 25`: if the best match is `m ≠ n`, the frame is
   **shifted** → timeline bug. Record `(n, shift, best_diff, own_diff)`.
5. For changed frames, verify they are in the declared range, and for colour swaps run the chroma audit (§8).

**Expected values (worked example):**
- ink + colour-block master vs ink-type master: 1009 unchanged frames mean diff 1.20, max 1.48, none > 4; swapped
  frames 5.4–36.6 diff (smaller where only the grade changed, larger where the clip was swapped).
- 720p preview vs 1080p master: unchanged mean 0.87, max 1.19.
- **A real stale-cache bug** in an earlier experiment: frames 542–593 best-matched `ref[n − 17]` with diff ≈ 0.7–0.9
  — a clean 17-frame shift. Content: the swapped block replayed in B&W at 542–558, then the wrong cards followed,
  and the file snapped back into sync at 594. A second earlier experiment had the same shift (different content).
  Root cause: a chunk file rendered before a timeline edit, then partially overwritten with new frames.

**Legitimate diff profile of a colour-block swap:** frames where only the grade changed differ modestly; a frame
where the clip itself was swapped differs strongly. If a frame you expect to change has diff < 1, the swap did not
reach it. Exclude identical final-fade frames from strict shift thresholds (several frames are indistinguishable).

**Rule:** never build a variant by editing a block inside a chunk from a previous pass. Previews: read from the
approved master and override only the swap range. Masters: render from the current engine in one pass.

---

## 8. Chroma alignment audit (for "is it really colour?")

For each frame in the neighbourhood of the swap (block ± a few frames):

- **Picture region:** active band, right/picture side only (avoid the type/dial area). Compute per-pixel
  `max(R,G,B) − min(R,G,B)`; report the mean and the % of pixels > 25. Thresholds are scale-free.
- **Letterbox bars:** plain bar rows without type (e.g. top rows 0–55 and bottom rows 1025–1080 at 1080p; scale by
  height). Report mean luminance and mean channel spread; they must be neutral (spread ≤ ~1.5; the worked example
  measured ≈ 0.4–1.3 depending on exact sample rows). Type in the bars may add chroma only in its own rows.
- **Left/type region (optional):** the area behind the dial/type — chroma rises when accent ink is drawn there.

Worked-example values (1080p master, red type + colour block):

| frames | what | picture chroma | % > 25 |
|---|---|---|---|
| before block (B&W + red type) | crown 06 | 3.35 | 2.4 |
| 525–527 | item 1: face close-up, teal/blue | 32.2–37.4 | 45–50 |
| 528–531 | item 2: white/red suit, warm skin | 37.9–46.1 | 63–67 |
| 532–535 | item 3: PETRONAS visor, purple/gold/red | 27.2–28.5 | 34–40 |
| 536–539 | item 4: red jacket champagne smile | 36.5–40.6 | 50–52 |
| 540–541 | item 5: bright red champagne | 99.1–107.8 | 90–94 |
| 542 (next block, B&W) | crown 07 | 0.54 | 0.2 |

Rule of thumb: **every swapped frame should measure ≥ ~25 picture chroma, and its B&W neighbours ≤ ~4.** A colour
clip that measures close to its B&W neighbours is not reading as colour — replace it (worked example: a 2020
arms-out wide shot measured chroma 12–13 / colourfulness ~15 and looked B&W; it was swapped for a 2020 helmet
visor clip and given a 1.2× saturation lift).

---

## 9. Determinism and reproducibility

- Seed all per-frame randomness from `f` (and a fixed seed): e.g. `random.Random(seed*9973 + f*131)` for glitch,
  `random.Random(191985 + f*104729)` for finish, particle seeds `seed*131 + 7` with positions driven by `f`.
- Weave and grain banks are indexed by `f` — the same frame rendered alone in a fresh process is identical to the
  same frame in a full render.
- Therefore chunked renders equal single-pass renders frame-for-frame **if and only if** every chunk came from the
  same engine state (same files, same timeline).
- No wall-clock, system random, thread order or cache state in results. Concurrency changes speed only.
- Record the render command, CRF, preset and engine arguments in the rebuild docs so masters are reproducible.

---

## 10. Quick diagnostics

| Symptom | First checks |
|---|---|
| "the ending of X is still B&W / wrong" | `audit_swap.py` vs reference; print the `(f0,n)` table; inspect frames around the block's end ± 20; suspect stale cache |
| frames after an edit look shifted | shift search `ref[n+shift]`; compare the shift to the edit's net frame delta |
| variant has the right content at the wrong frame | confirm the builder read the current master/engine; compare chunk mtimes against engine mtime |
| audio feels late/early | container start times, `review.py` offset, cross-correlation lag, word onset vs picture frame |
| file "not supported" in a player | `ffmpeg -v error -xerror -i f -f null -`; `verify_master.py`; test another player; check the player's codec plugin |
| master far too short | a globals/name collision (e.g. film length overwritten by a list length); assert frame count == TOTAL |
| black frames / flashes | `review.py` `near_solid_runs` / `local_flashes_xy`; inspect strips at native cadence |
| loudness drifts | `ebur128` on the final AAC (not the WAV); AAC can raise true peak ~0.2 dB; confirm audio MD5 unchanged |
