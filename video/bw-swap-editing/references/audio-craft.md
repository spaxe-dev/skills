# Audio craft — untouched song, sparse SFX, background commentary

Audio is half of an edit. The rules here are short, strict and cheap to verify.

---

## 1. Non-negotiables

1. **The instrumental is the supplied track at its original speed and pitch.** No `atempo`, no `asetrate`, no
   pitch shift on the song. (An earlier alternative cut pitched it up 1.2× to 123.6 BPM — rejected; the official
   cut is the 103 BPM audio as delivered, `out/archive_cut_audio_clean.wav`, 34.2 s, 48 kHz stereo PCM.)
2. **The song is never ducked.** No side-chain compression, no volume automation under voice or SFX. The song runs
   at full level from 0.00 s to the fade.
3. **Any voice is a background archive commentary drop**: an excerpt from the real broadcast commentary, mixed
   *under* the song, filtered to sound like it is in a room, faded in and out. No narration, no TTS, no voice in
   front of the music.
4. **No echo, no reverb** on commentary. "In the room" is a band-pass filter, not a delay.
5. **SFX are sparse, procedural, quiet and optional.** If a sound does not mark a structural event, it is not there.
6. **One audio mix for all picture variants.** Every master (B&W, red type, colour, red+colour orbit) muxes the
   same `work/bwfx/audio_mix.wav`; decoded-audio MD5 must be identical across masters.
7. **Target loudness −14.0 LUFS integrated**, loudness range ≈ 5–6 LU, true peak ≤ −1.0 dBTP after AAC
   (SEVEN.: −14.0 LUFS, LRA 5.6, −1.8 dBTP).

---

## 2. The mix equation

From `bw_fx.build_audio()` (final state: `USE_VOICE = False`, so the old in-front voice and duck curve are off):

```
mix = instrumental[0:N]                     # full level, untouched
    + 0.80 * sfx_layer[0:N]                 # sparse procedural SFX
    + commentary_layer_tgh + commentary_layer_seven    # room-filtered, cosine-faded, background
```

- `instrumental` = `out/archive_cut_audio_clean.wav`, first `N = 34.2 × 48000` samples (pad with zeros if short).
- `sfx_layer` = `build_sfx_layer()` — deterministic synth in numpy/scipy, written to `audio/bwfx_sfx.wav`.
- `commentary_layer` = `build_commentary(n)` — reads `audio/voice/tgh_room.wav`, `audio/voice/seven_room.wav`,
  places each at its start sample and multiplies by a cosine envelope:
  - fade-in `u = (t − t0)/(fi − t0)` → `0.5 − 0.5·cos(πu)`;
  - fade-out `u = (t − fo)/(fe − fo)` → `1 − (0.5 − 0.5·cos(πu))`;
  - unity between `fi` and `fo`.
- (Legacy, disabled: `USE_VOICE`/`VOICE_PATH`/`DUCK_DB = −12.5` build a pre-song voice and duck the bed; with
  `USE_VOICE = False` the duck curve is zero and none of it enters the mix. Do not enable it for this style.)

**Mastering** (no limiter in the final pass):

```
raw_i, raw_tp = lufs_tp(mix_raw.wav)         # ffmpeg ebur128=peak=true: -13.6 LUFS, -1.6 dBTP
gain = -14.0 - raw_i                         # -0.4 dB
if raw_tp + gain <= -1.0:                    # true here: -2.0 dBTP
    final = mix * 10^(gain/20)               # PCM_24  -> final_i -14.0, final_tp -2.0
else:
    ... alimiter=limit=0.85:attack=4:release=60:level=disabled ...   # only if needed
```

After AAC 320 kb/s the delivered file measures **−14.0 LUFS / LRA 5.6 / −1.8 dBTP** (true peak rises ~0.2 dB in
AAC). `work/bwfx/audio_info.json` records raw/final numbers, the gain, the commentary table and peak info.

---

## 3. SFX layer — sparse, structural

`build_sfx_layer()` in `bw_fx.py` synthesises the layer; `audio/bwfx_sfx.wav` is 34.2 s, stereo, 48 kHz. In the
final SEVEN. mix there are **8 active regions** (measured on `audio/bwfx_sfx.wav`, 50 ms hop):

| time (s) | event | recipe family |
|---|---|---|
| 0.0–~0.9 | title slam: soft sub impact + air | low sine drop + filtered noise tail |
| ~0.6–1.2, ~2.3–2.9 | two gentle whooshes into the first shots | band-passed noise swell |
| 6.75–7.05 | reverse swell into `SILVER ERA` + soft impact at 7.02 s + air | rising noise + low thump |
| 16.75–18.61 | **one long build** through the crowns and the spinning record book; impact **18.655 s** lands on `THE RED CHAPTER`; + air | long noise/sine riser |
| 27.99 | swell + soft boom into `STILL CHASING.` | riser + low hit |
| 30.40, 31.53, 32.67 | three low accents of different weight on the final lockup (name, `SEVEN.`, rule/stats) | low sine thumps |

Rules learned:

- **No per-cut whooshes, no ticking, no glitch bursts.** Earlier passes had cut whooshes and a detent tick; both
  were removed. The record-book interlude (17.50–18.07 s) carries **no dedicated sound effect** — the existing
  build swell rises under it and the 18.655 s impact lands on the card that cuts in at frame 559 (18.63 s).
- Levels are low: the layer peaks well under the song (see the region printout in QA); the mix keeps the
  instrumental as the lead.
- Effects are seeded/deterministic; re-running `build_audio` reproduces the identical WAV (same `audio_mix.wav`,
  same MD5 once muxed).

QA one-liner for the layer (prints regions):

```python
import soundfile as sf, numpy as np
x, sr = sf.read("audio/bwfx_sfx.wav", dtype="float32"); m = np.abs(x).max(1); hop = int(0.05 * sr)
e = np.array([m[i:i + hop].max() for i in range(0, len(m) - hop, hop)]); t = np.arange(len(e)) * 0.05
# merge active runs > 0.012 within 0.25 s -> print count, spans, peaks
```

---

## 4. Commentary drops — recipe and numbers

### 4.1 The requirement (verbatim intent from the reviewer)

> "During through goes Hamilton you need to add 'through goes Hamilton' there … when 7 hits, put in the audio:
> 'Lewis Hamilton becomes 7-time champion of the world' … in the background, not in the front … remove the echo …
> make it feel like it's part of a room, the low-pass / high-pass thing … fade in and fade out."

### 4.2 Dry picks (`work/bwfx/make_commentary.py` → `audio/voice/*_line.wav`)

| layer | source | pick | edit | peak |
|---|---|---|---|---|
| `tgh_line.wav` | 2022 British GP highlights, source 295.34–297.25 s | 1.91 s | 35 ms fade-in, 30 ms pre-roll untouched, **+0.30 s tail** so "Hamilton!" rings out with a **150 ms fade-out**; 100 Hz high-pass | 0.63 |
| `seven_line.wav` | 2020 Turkish GP highlights: 16.92–17.94 s ("Lewis Hamilton") + **60 ms gap** + 20.75–23.71 s ("seven-time champion of the world") | ≈ 4.04 s | concat, `atempo=1.13` pitch-preserved → ≈ 3.58 s; 15/35 ms edge fades on parts; 100 Hz high-pass | 0.76 |

Details: `cut()` slices the prepared source WAVs (`work/bwfx/voice/src2022_cut.wav`, `src2020_cut.wav`) with
cosine edge fades; `norm_peak` scales to 0.63 / 0.76. The `seven` line's "seven-time" word starts at
`(len(part A)/SR + 0.06) / 1.13` after the start of the dry pick (≈ 0.5 s) — this offset is what gets aligned to
the `SEVEN.` hit.

### 4.3 Room filter (`*_line.wav` → `*_room.wav`)

```python
SOS_HP = butter(2, 280 / (SR/2), "highpass", output="sos")   # 12 dB/oct below 280 Hz
SOS_LP = butter(4, 3200 / (SR/2), "lowpass", output="sos")   # 24 dB/oct above 3.2 kHz
fx = sosfilt(SOS_LP, sosfilt(SOS_HP, dry, axis=0), axis=0)    # band-pass, NO echo / reverb
fx = norm_rms(fx, rms_target)                                # layer RMS target
for _ in range(3):                                           # soft ceiling on the voice layer only
    fx = norm_rms(ceil * np.tanh(fx / ceil), rms_target)
```

| layer | RMS target (linear) | tanh ceiling | resulting length | layer peak |
|---|---|---|---|---|
| `tgh_room.wav` | 0.120 (≈ −18.4 dBFS) | 0.52 | 1.91 s | ≤ 0.52 |
| `seven_room.wav` | 0.132 (≈ −17.6 dBFS) | 0.55 | ≈ 3.58 s | ≤ 0.55 |

Why tanh on the voice layer: it rounds the rare coincident peaks so the **mix** needs no limiter and the song
keeps full dynamics. It is not a limiter on the mix. The `for _ in range(3)` loop re-normalises RMS after the
ceiling so the level target holds. Spectrum proof on the voice layer: 40–180 Hz **−52.8 dBFS**, 280–3000 Hz
**−19.5 dBFS**, 5–12 kHz **−52.6 dBFS** → the band-pass is doing its job; no echo/reverb tail.

### 4.4 Placement (`bw_fx.COMMENTARY`)

```python
COMMENTARY = [
    ("tgh_room.wav",   21.35, 21.80, 22.93, 24.05),   # (file, start, fade-in end, fade-out start, fade-out end)
    ("seven_room.wav", 30.574, 31.08, 33.25, 34.20),
]
```

- **`tgh_room.wav` at 21.35 s** (final, after the sync pass moved it +0.35 s from 21.00 s):
  fade-in 21.35–21.80 ("Through" emerges at ≈ 21.51), "goes" ≈ 21.8–22.3 as the Mercedes arrives and goes
  three-wide, "Hamilton!" ≈ 22.3–23.0 as he completes the pass, fading out 22.93–24.05 across the cut to the
  aerial at 22.73 s.
- **`seven_room.wav` at 30.574 s**: fade-in 30.574–31.08 over "Lewis Hamilton"; the dry pick is positioned so
  **"seven-time" lands on the big `SEVEN.` slam at 31.53 s (frame 946)**; envelope fade-out 33.25–34.20 follows
  the 21-frame picture fade.

### 4.5 Measured result in the delivered mix (final master)

| property | TGH layer | seven layer |
|---|---|---|
| layer level vs song (RMS, body) | ≈ −6.5 dB below the song | ≈ −7.0 dB below the song |
| in-band (600–3500 Hz) vs music | +5.8 dB above the music | +9.1 dB above the music |
| song level through the spot | unchanged — no ducking | unchanged |

Song continuity (0.25 s RMS windows, dBFS): 20.50–23.75 s: −12.9, −14.6, −11.3, −13.4, −11.1, −13.1, −10.7,
−12.4, −13.1, −12.1, −14.7, −11.7, −16.1, −14.1; 30.30–33.80 s: −10.5 → −9.5 → −11.2 → −10.3 → −14.2 → −13.6 →
−19.2 → −24.7 into the ending fade. No dips at the drop times.

Sanity: ASR (whisper) on the **delivered AAC** does not transcribe the background calls over the full-level song
(they are texture, not foreground) — the dry picks transcribe cleanly. That is the expected outcome; do not
"fix" it by raising the voice.

---

## 5. What was rejected in audio (and the principle)

| pass | what was tried | why rejected | final rule |
|---|---|---|---|
| early commentary | voice placed in front of the music with ducking (`DUCK_DB = −12.5`) | song lost its drive; pumping | never duck; background layer |
| echo pass | echo/reverb on the commentary for space | sounds like an effect; reviewer: "remove the echo" | room = band-pass (280 Hz–3.2 kHz) + level + long fades |
| first background pass | dry pick placed at 21.00 s | "through goes" led the picture by ~0.8 s | audio follows picture: +0.35 s → 21.35 s |
| optional narration path (`USE_VOICE`) | test spoken line at 27.86 s with ducking | not wanted in the music-led film; disabled | `USE_VOICE = False` stays |
| 1.2× pitched song (older cut) | 103 → 123.6 BPM | changes the supplied track | original speed/pitch only |

---

## 6. Audio-only pass workflow (no picture re-render)

When the change is audio-only (commentary, SFX level, loudness):

```bash
# 1. rebuild dry picks + room layers (if picks/filters changed)
.venv/bin/python work/bwfx/make_commentary.py
# 2. rebuild audio_mix.wav (also writes audio_info.json, commentary_solo.wav, mix_raw.wav)
.venv/bin/python -c "import bw_fx; print(bw_fx.build_audio(bw_fx.WORK / 'audio_mix.wav'))"
# 3. remux every master with the video stream COPIED (no re-encode)
ffmpeg -y -i work/bwfx/final_only.mp4   -i work/bwfx/audio_mix.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 320k -ar 48000 -ac 2 -movflags +faststart -shortest out/seven_bw_fx_cut.mp4
ffmpeg -y -i work/redfx/final_only.mp4  -i work/bwfx/audio_mix.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 320k -ar 48000 -ac 2 -movflags +faststart -shortest out/seven_bw_fx_red_fonts.mp4
# ... same for every other master / variant that must share the mix
```

Then verify on each delivered file: decoded-audio MD5 equals across all (`ffmpeg -i f -map 0:a -f md5 -`),
`ebur128` −14.0 / 5.6 / −1.8, `review.py` offset 0.0 ms. Audio-only passes must not change the video stream bytes
(or the file's picture checks): the masters' sizes change only by the audio bitrate.

---

## 7. Audio QA checklist

- [ ] Instrumental file is the untouched supplied mix (compare duration, sample rate, −14.x LUFS source).
- [ ] No ducking: song RMS windows across every voice/SFX spot stay continuous; `USE_VOICE = False`.
- [ ] `audio/bwfx_sfx.wav` has few, structural active regions; none at the orbit (17.50–18.07 s).
- [ ] Room layers: 280 Hz HP / 3.2 kHz LP, no echo tail; peaks stay below ceiling; RMS targets met.
- [ ] Placement: word onsets land on the intended picture frames (TGH at 21.35 s; "seven-time" at 31.53 s).
- [ ] Envelopes: long cosine fades in/out, no clicks (largest sample-to-sample step 0.24, sample peak 0.81 in
      SEVEN. mix).
- [ ] `audio_mix.wav`: raw LUFS / true peak logged; gain to −14.0 LUFS keeps TP ≤ −1.0 dBTP (else limiter logged).
- [ ] Delivered AAC: ebur128 −14.0 ± 0.2 LUFS, LRA 5–6, TP ≤ −1.0 dBTP; decoded MD5 identical across masters.
- [ ] Container: audio start 0.000, duration 34.200, `review.py` A/V offset 0.0 ms, no A/V drift after mux.
- [ ] Nothing about the picture changed in an audio-only pass (file mtime new, video stream copy).
