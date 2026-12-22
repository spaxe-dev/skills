# Audio craft — untouched song, sparse SFX, background commentary

Audio is half of an edit. The rules are short, strict and cheap to verify. Values below are default recipes and
worked-example measurements; apply them to whatever song and sources your brief provides.

---

## 1. Non-negotiables

1. **The instrumental is the supplied track at its original speed and pitch.** No time-stretch or pitch-shift on
   the song (a pitched-up alternate cut is a different brief). Keep a clean master copy (48 kHz stereo PCM, e.g.
   `out/<song>_clean.wav`, length = film duration).
2. **The song is never ducked.** No side-chain compression, no volume automation under voice or SFX. Full level
   from start to fade.
3. **Any voice is a background archive commentary drop**: an excerpt from real broadcast commentary, mixed *under*
   the song, band-passed to sound like it is in a room, faded in and out. No narration, no TTS, no voice in front.
4. **No echo, no reverb** on commentary. "In the room" is a band-pass filter, not a delay.
5. **SFX are sparse, procedural, quiet, optional.** If a sound does not mark a structural event, it isn't there. A
   montage that the music already carries usually needs no dedicated SFX.
6. **One audio mix for all picture variants.** Every master (B&W, ink type, colour, ink + colour block) muxes the
   same `audio_mix.wav`; the decoded-audio MD5 must be identical across masters.
7. **Target loudness** for web delivery: integrated **−14.0 LUFS** (or the brief's target), loudness range ≈ 5–6 LU,
   true peak **≤ −1.0 dBTP** after AAC.

---

## 2. The mix equation

```
mix = instrumental[0:N]                       # full level, untouched
    + sfx_gain * sfx_layer[0:N]               # sparse procedural SFX (default sfx_gain = 0.80)
    + sum(commentary_layer_i)                 # band-passed, RMS-levelled, cosine-enveloped, background
```

- `N = round(duration × 48000)`; pad the song with zeros if short.
- `sfx_layer` = deterministic synthesis in numpy/scipy → `audio/bwfx_sfx.wav`.
- Each commentary layer is a stereo 48 kHz WAV (`audio/voice/<name>_room.wav`) placed at a start time and
  multiplied by a cosine envelope:
  - fade-in `u = (t − t0)/(fi − t0)` → `0.5 − 0.5·cos(πu)`;
  - fade-out `u = (t − fo)/(fe − fo)` → `1 − (0.5 − 0.5·cos(πu))`;
  - unity between `fi` and `fo`.
- If an optional "in-front voice + duck" code path exists (legacy experiments), keep it disabled
  (`USE_VOICE = False`); do not enable it for this style.

**Mastering**

```python
raw_i, raw_tp = lufs_tp(mix_raw_wav)          # ffmpeg ebur128=peak=true parser
gain = TARGET_LUFS - raw_i                    # e.g. -14.0 - raw_i
if raw_tp + gain <= -1.0:                     # safe without limiting
    final = mix * 10 ** (gain / 20.0)         # write PCM_24
else:                                         # gain to target then a transparent limiter; record it
    ...
```

- Write the raw mix, measure it, apply straight gain when the resulting true peak is ≤ −1.0 dBTP; otherwise use a
  transparent limiter and record that in `audio_info.json`.
- Measure the **delivered AAC**, not the WAV: AAC can raise true peak by ≈ 0.2 dB. Worked example: raw −13.6 LUFS
  / −1.6 dBTP → gain −0.4 dB → PCM −14.0 LUFS / −2.0 dBTP → delivered AAC −14.0 LUFS, LRA 5.6, −1.8 dBTP.
- Save `audio_info.json` with raw/final LUFS and true peak, gain, the commentary table, layer peaks and any limiter
  use.

---

## 3. SFX layer — sparse, structural

Build the layer procedurally; keep the region count small (worked example: **8 active regions** in 34.2 s).

| event | recipe family |
|---|---|
| title slam | soft sub impact + filtered-noise air (low sine drop + decaying noise) |
| scene launch | gentle band-passed noise whoosh (not on every cut — a couple per film) |
| chapter card entry | reverse-noise swell into the card + soft low impact + short air |
| long montage build | one riser carried by the music/energy swell, impact on the landing card |
| final lockup hits | 2–3 low accents of different weight on name / title / stats lines |

Rules:

- **No per-cut whooshes, no ticking, no glitch bursts, no dedicated effect for a spinner/list** when the existing
  musical build already rises under it. Earlier passes with cut whooshes and a detent tick were stripped.
- Levels stay low: the song is the lead. Region detection for QA: read the SFX WAV, take the per-hop peak envelope
  (e.g. 50 ms hops, threshold ≈ 0.012), merge runs closer than 0.25 s, print count + spans + peaks.
- Effects are deterministic; rebuilding the audio reproduces identical WAV output.

```python
import soundfile as sf, numpy as np
x, sr = sf.read("audio/bwfx_sfx.wav", dtype="float32"); m = np.abs(x).max(1); hop = int(0.05 * sr)
e = np.array([m[i:i + hop].max() for i in range(0, len(m) - hop, hop)]); t = np.arange(len(e)) * 0.05
# active runs: e > 0.012; merge gaps < 0.25 s -> print starts, ends, peaks
```

---

## 4. Commentary drops — recipe and defaults

### 4.1 Requirement (typical reviewer notes)

> "During <shot> you need to add '<call>' there … when <hit> hits, put in the audio: '<line>' … in the background,
> not in the front … remove the echo … make it feel like it's part of a room, the low-pass / high-pass thing …
> fade in and fade out."

### 4.2 Dry picks (per drop)

- Cut an excerpt from the commentary source timeline; keep the words you need and a short lead-in.
- Gentle high-pass at ≈ 100 Hz to remove rumble; short cosine edge fades (≈ 12–40 ms in, 30–150 ms out).
- Normalise peak to a sensible dry level (worked example: 0.63 and 0.76).
- If a phrase needs tightening, use pitch-preserved tempo (`atempo=1.1–1.2`) or concatenate parts with a short gap
  (worked example: "Lewis Hamilton" + 60 ms gap + "seven-time champion of the world", `atempo=1.13`).
- Extend the tail by ≈ 0.3 s with a longer fade if the final word rings out across a cut.
- Measure the key word's offset inside the pick — you need it to place the drop.

### 4.3 Room filter (`*_line.wav` → `*_room.wav`)

House tuning (start here, adjust to taste):

```python
SOS_HP = butter(2, 280 / (SR / 2), "highpass", output="sos")   # 12 dB/oct below 280 Hz
SOS_LP = butter(4, 3200 / (SR / 2), "lowpass", output="sos")   # 24 dB/oct above 3.2 kHz
fx = sosfilt(SOS_LP, sosfilt(SOS_HP, dry, axis=0), axis=0)     # band-pass ONLY: no echo, no reverb
fx = norm_rms(fx, rms_target)                                  # linear RMS target, e.g. ~0.12
for _ in range(3):
    fx = norm_rms(ceil * np.tanh(fx / ceil), rms_target)       # soft peak rounding on the layer only
```

- `rms_target` ≈ −18 dBFS linear (0.120–0.132 in the worked example); `ceil` ≈ 0.52–0.55. The tanh rounds rare
  coincident peaks so the **mix** needs no limiter.
- No echo, no reverb, no chorus. Spectrum proof on the layer in the worked example: 40–180 Hz −52.8 dBFS;
  280–3000 Hz −19.5 dBFS; 5–12 kHz −52.6 dBFS.

### 4.4 Placement

```python
COMMENTARY = [
    ("drop1_room.wav", start, fade_in_end, fade_out_start, fade_out_end),     # seconds
    ("drop2_room.wav", start, fade_in_end, fade_out_start, fade_out_end),
]
```

- Use **long cosine fades** (≈ 0.3–1.1 s) — the drop breathes in and out.
- **Align key words to picture or to a musical hit** (see [timeline-and-sync.md](timeline-and-sync.md) §6).
- Worked example: drop 1 placed from 21.35 s (fade-in to 21.80, out 22.93–24.05) so "Through goes Hamilton!" follows
  the overtake; drop 2 placed from 30.574 s (fade-in to 31.08, out 33.25–34.20) with "seven-time" on the giant
  title slam at 31.53 s.
- Levels achieved in the worked example: each voice layer ≈ **6–7 dB below the song** in overall RMS and **≈ +6 to
  +9 dB above the music** in the speech band (600–3500 Hz). The song's RMS windows across each drop stay
  continuous (no dips).

### 4.5 What gets rejected

| tried | why rejected | rule |
|---|---|---|
| voice in front of the music with ducking (−12.5 dB) | pumps, steals the lead | never duck; background only |
| echo/reverb for "space" | sounds like an effect | band-pass + level + long fades only |
| dry placement before checking action timing | words led the picture | align by word onset to picture |
| raising the voice until ASR transcribes it over the song | makes it foreground | if ASR on the delivered file cannot hear it under the full-level song, that is expected |
| speeding/pitching the album track | changes the supplied music | original speed/pitch only |

---

## 5. Audio-only pass workflow (no picture re-render)

When the change is audio-only (commentary, SFX, loudness):

```bash
# 1. rebuild dry picks + room layers (if picks/filters changed)
python work/.../make_commentary.py
# 2. rebuild audio_mix.wav (and audio_info.json)
python -c "import edit_bw; print(edit_bw.build_audio(edit_bw.WORK / 'audio_mix.wav'))"
# 3. remux EVERY master with the video stream copied (no re-encode)
for f in work/.../final_only.mp4 work/.../final_colour.mp4 work/.../final_ink.mp4; do
  ffmpeg -y -i "$f" -i work/.../audio_mix.wav -map 0:v:0 -map 1:a:0 -c:v copy \
    -c:a aac -b:a 320k -ar 48000 -ac 2 -movflags +faststart -shortest "out/$(basename "$f" .mp4).mp4"
done
```

Map each `final_only.mp4` to its delivered `out/` name explicitly. Verify on each delivered file: decoded-audio
MD5 equal across all (`ffmpeg -i f -map 0:a -f md5 -`), `ebur128` target, `review.py` offset 0.0 ms. An audio-only
pass must not change the video stream: sizes change only by the audio payload.

---

## 6. Audio QA checklist

- [ ] Instrumental file is the untouched supplied edit (duration, sample rate, source loudness recorded).
- [ ] No ducking: song RMS windows across every voice/SFX spot stay continuous.
- [ ] SFX layer: few, structural active regions; none on a montage that the music carries.
- [ ] Room layers: band-pass (default 280 Hz HP / 3.2 kHz LP), no echo tail; peaks below ceiling; RMS targets met.
- [ ] Placement: word onsets land on the intended picture frames / hits.
- [ ] Envelopes: long cosine fades, no clicks (largest sample-to-sample step and sample peak logged).
- [ ] `audio_mix.wav`: raw LUFS/true peak logged; gain to target keeps TP ≤ −1.0 dBTP (else limiter logged).
- [ ] Delivered AAC: integrated −14.0 ± 0.2 LUFS (or brief target), LRA in band, TP ≤ −1.0 dBTP.
- [ ] Decoded-audio MD5 identical across every master sharing the mix.
- [ ] Container: audio starts at 0.000, duration = film, `review.py` A/V offset 0.0 ms.
- [ ] Audio-only passes changed no picture: previous master checks (codec/frames/alignment) still hold.
