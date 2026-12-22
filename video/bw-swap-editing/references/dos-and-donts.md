# Dos and Don'ts — the complete catalogue

Every rule here is either a principle that shaped the SEVEN. edit or a mistake that cost a pass. Grouped by
phase; scan the phase you are in before you start.

---

## A. Brief, scope and working style

**Do**
1. Write down the brief as a one-line thesis and a target duration before touching footage.
2. Treat the supplied instrumental (or other supplied asset) as a fixed input — never remix, re-time or re-pitch it.
3. Keep a running list of the reviewer's notes verbatim; translate each note into one concrete change.
4. Make one kind of change per pass (look, or timeline, or audio) so cause and effect stay readable.
5. Preview cheap, approve, then master once. Say explicitly which file is the preview and which is the master.
6. Tell the reviewer what you verified and what you did not; numbers over adjectives.
7. Offer an opinion when asked ("B&W or colour?") — tie it to the work (coherence, type legibility, where colour
   wins) — then follow their decision.
8. Keep old masters, old experiments and old chunks labelled; never delete an approved deliverable.
9. Work in the same naming convention as the project (`seven_<variant>.mp4`, `*_poster.jpg`, `*_contact_sheet.jpg`).

**Don't**
10. Don't start rendering a master before the look/timeline is approved.
11. Don't deliver 1080p files as "previews" when the reviewer asked for 720p only.
12. Don't touch other agents' sections of a shared README/credits; make targeted edits after re-reading.
13. Don't argue from an earlier partial check when a reviewer says something still looks wrong — re-test the whole
    claim (their eyes have caught real bugs).
14. Don't batch three guesses into one preview when one targeted change answers the note.
15. Don't silently change existing approved sections or masters to make a new variant work.

---

## B. Footage sourcing and clip extraction

**Do**
16. Use real archive footage with a credited source; record URL, channel, licence/rights note in a credits file.
17. Extract at 1080p30 CFR (resample 50 fps sources with `fps=30`; `minterpolate` only when `src_fps × speed < 27.5`).
18. Pick source windows that let the gesture finish (arms complete, fist reaches top, pass completes).
19. Slow motion via `setpts=(PTS-STARTPTS)/speed` with speeds like 0.5–0.78 on 50 fps sources; never below the point
    where motion breaks.
20. Zoom-crop centred on the subject on even pixel dimensions; scale with lanczos to 1920×1080.
21. Name clips mnemonically (`x24_spray`, `x22_tgh`, `0350_20_helmet_dusk`); reference clips by name only.
22. Verify the decoded frame count of each extracted clip against the requested count (`got >= want`).
23. Keep base archive clips in `work/remake/clips/` and longer/re-timed clips in `work/bwfx/clips/`; `CLIP_DIRS`
    searches both in that order.
24. Choose the picture per record for meaning or era; use the exact day for real milestones, a related moment for
    abstract records, and say so in the notes.
25. Make sure every picture in a colour block actually reads in colour (see D).

**Don't**
26. Don't generate, synthesise or composite fake photographic imagery or logos — draw typography only.
27. Don't use a clip without a traceable source; don't strip credits.
28. Don't reuse one gesture endlessly without transformation; return to it with a new treatment instead.
29. Don't crop off the subject's face or the ball/car mid-action to fit a layout.
30. Don't name clips after their source index in a way that breaks if you re-extract (`x20_hold`, not `clip_14`).

---

## C. Timeline, cut and sync

**Do**
31. Store the timeline as contiguous `(f0, n)` blocks; assert first `f0 == 0`, adjacency, and sum == `1026`.
32. Keep the local frame `l = f - f0` as the only clock inside a block; derive every animation from `l`/`n`.
33. Put cuts on the beat grid (103 BPM: `0.048 + n·0.5821 s`) within ±2 frames; know why any cut is further off.
34. Make total film length a hard invariant when the song is fixed (1026 frames = 34.2 s); compensate inside the
    section if you add frames.
35. When moving/resizing a block, recompute all downstream `f0` values, re-render affected ranges, and compare the
    new render frame-by-frame to the old one (shift 0 before the edit; expected constant shift after).
36. Keep a long montage's generator intact when cutting it short (orbit: full 70-frame schedule, block plays 17 f).
37. Cut a runaway list/spinner *mid-motion* on a musical event (clap) rather than letting it decelerate or land.
38. Keep one occurrence of each section; if a section must move, move it (don't add a second copy).
39. Seed all randomness from the frame index (and a fixed seed) so frame `f` is reproducible in isolation.
40. Verify container sync: both streams start 0.000, decoded-audio lag 0 samples, offset 0.0 ms in `review.py`.
41. Align commentary to word onsets against picture frames (compute `start = target_time − word_offset`).
42. Re-time only the audio layer when the picture is right (TGH moved +0.35 s; picture untouched).
43. Check that a block's first and last frames are in the right blocks after every edit (f524 CROWN 06, f525 orbit,
    f541 last orbit frame, f542 CROWN 07, f558 last CROWN 07 frame, f559 RED CHAPTER, …).

**Don't**
44. Don't let `f` be used for timing inside a block (only for global randomness).
45. Don't use wall-clock time, global `random`, or process state in rendering.
46. Don't let a voice call lead the action it describes, or trail it past the cut (`through goes` was 0.8 s early;
    moved +0.35 s).
47. Don't add a second record-book section, a duplicate orbit, or a "bonus" repeat of a block to fill time.
48. Don't hold a spinner on its final record; no deceleration, no landing.
49. Don't add a cut whoosh for every cut or a tick for every row.
50. Don't shift a block by a frame or two "to see"; land it exactly where the grid says.
51. Don't trust a shift you didn't map and check (a stale chunk once produced a 17-frame shift for frames 542–593).

---

## D. Look, colour and swaps

**Do**
52. Grade B&W as silver gelatin: red-weighted luma, black/white points, contrast curve, clarity, highlight shoulder,
    grain, halation, weave, flicker, vignette, dust.
53. Use the film finish (bloom, weave, grain, flicker, dust, vignette, fade) on every frame; cards and footage share
    one film stock.
54. Treat bars as film: `BLACK = 4.0` on footage blocks; active band 138…942 px (2.39:1); bars carry only HUD chrome
    + registration marks + red/white type.
55. Keep hue-preserving colour grade (S-curve on luma, saturation ×1.24, warm highlights/cool shadows, clarity,
    shoulder, per-channel halation, warm-white streaks, shared monochrome grain).
56. Build variants as render paths over the same timeline (`render_frame_red`, `color_fx.render_frame`, a custom
    per-frame loop for one block) — never as a second edit.
57. For red type: composite `(255,40,0)` over the RGB plate after shadow, then `finish_rgb`; verify glyph pixels
    ≈ (250,39,4) and footage pixels neutral.
58. For colour-in-one-block: zeroed RGB plate, colour band at `[BAR:H-BAR]`, scrim, type on top, `finish_rgb`.
    Measure chroma ≥ ~25 on every swapped frame and ≤ ~4 on its B&W neighbours.
59. Swap a near-grey clip for a saturated clip from the same era (2020 arms-out → 2020 PETRONAS helmet visor) and
    lift saturation 1.2× around luma if needed.
60. Audit every variant against the reference master with `audit_swap.py`: shift 0 on all non-swapped frames,
    changed frames in the declared range only, bars neutral, chroma as expected.
61. Check the strip: B&W frames before → every swapped frame → first frames after → the following blocks.
62. Prefer a single first-generation render for the master; reading frames from an approved master is only for
    previews.

**Don't**
63. Don't put colour into the letterbox bars (bars stay neutral black; red type may add chroma only in type rows).
64. Don't tint the whole plate red for red type; only glyphs/rules/marks are red.
65. Don't use pure `#FF0000`; Rosso Corsa `#FF2800` = (255,40,0).
66. Don't use per-channel RGB grain (it reads as video noise); share one mono grain scalar across channels.
67. Don't saturate the colour grade beyond what the sources can carry (halation in highlights already adds glow).
68. Don't assume a clip is colourful because it is "in colour": measure mean/max−min chroma; watch for black polos,
    grey buildings, white suits, night races.
69. Don't leave a colour clip looking like an accident: it should be a deliberate flash-card block that enters and
    leaves on cuts, not a gradual leak.
70. Don't splice the swap into old chunk files (the 17-frame stale replay bug).
71. Don't re-encode a master to make a variant; render the variant from the engine and keep the master byte-identical.
72. Don't compare the wrong files (e.g. exp1 white-type vs exp2 red-type) when verifying; name them precisely.

---

## E. Typography and copy

**Do**
73. Use a two-family system (Anton display; Barlow Condensed Black/SemiBold labels) and stick to it.
74. Keep three levels: display (big, rare), title/caption (one per block), labels/meta (small, tracked, softer).
75. Draw type as a white alpha mask on the Skia canvas; let the compositor colour it (white or red); add the drop
    shadow before compositing.
76. Put type where it does not cover the subject's face; use lower thirds, the left scrim, top bars and full cards.
77. Add a scrim when type sits over a bright plate; check legibility on the brightest and busiest frame of the block.
78. Make words land with ease-out presence ramps and small slides/scales; time them to the beat.
79. Verify every number, date and claim on screen against a source; note the check date in the README.
80. Keep only positive, real achievements on screen; phrase records as records.
81. Keep copy verbatim case: `7× WORLD CHAMPION`, `106 WINS · 105 POLES · 209 PODIUMS`, en dashes in ranges.
82. Make a chapter card when a section changes (SILVER ERA, SIX TITLES. ONE TEAM., THE RED CHAPTER, STILL CHASING.).
83. Keep the film title as the only title; the song does not get named on screen.
84. Scale display type to serve the subject: if the words out-shout the person, lower the type size ~55–65 % while
    keeping every word (the Lower Type pass).
85. Keep a sparse option: 25 of 42 blocks can carry no type at all; let the footage play clean.
86. Check chrome on every footage block: top-left film line, top-right chapter, bottom career line, corner plus marks.
87. Put the `ONE TEAM.` line at the top and large (128 px Anton) when the reviewer asks; check it reads first.

**Don't**
88. Don't put technical self-labels on screen (`B&W FX CUT`, `34.2 SEC`, codec, runtime, version, `ARCHIVE CUT`).
89. Don't put song-title words or old thesis words on screen.
90. Don't use more than one accent colour besides neutral; don't outline or italicise display type.
91. Don't write sentences that narrate the obvious; no paragraph copy; no arbitrary "vibe" words.
92. Don't stack two HUD titles on one block; no competing kinetic words unless they form one phrase.
93. Don't use invented or unverified stats; don't dress up non-records as records (no wins/droughts/wait counters as
    "records" on the dial).
94. Don't let copy overflow the scrim (orbit labels + meta end ≈ x 992; scrim clears by x 1280).
95. Don't reduce copy to "fix" a busy frame if the real problem is scale or placement.
96. Don't change copy between variants (same words, same sizes, same timings in B&W / red / colour / orbit).

---

## F. Audio

**Do**
97. Keep the instrumental at original speed/pitch, full level, through the entire film.
98. Mix `instrumental + 0.80·SFX + commentary layers`; never duck the song.
99. Build SFX procedurally; place only on structural events (title, scene launches, chapter landings, lockup hits).
100. Give a long montage no dedicated SFX; let the existing musical build carry it.
101. Filter commentary for "room": HP 280 Hz (12 dB/oct) + LP 3.2 kHz (24 dB/oct); no echo, no reverb.
102. Level commentary layers with RMS targets and a soft tanh ceiling on the layer only (0.52 / 0.55), so the mix
     needs no limiter.
103. Fade commentary with long cosine envelopes (0.4–1.1 s) — fade in over the lead-in, out across the cut/fade.
104. Place the drop where the key words hit the action/hit: "seven-time" on the 31.53 s `SEVEN.` slam; "Through
     goes Hamilton!" from 21.35 s.
105. Master to −14.0 LUFS with LRA ≈ 5–6; keep gain such that true peak after gain ≤ −1.0 dBTP (no limiter), then
     re-measure after AAC.
106. Do audio-only passes by rebuilding `audio_mix.wav` and remuxing every master with `-c:v copy`.
107. Verify identical decoded-audio MD5 across all masters and offset 0.0 ms in `review.py`.
108. Verify the song's RMS stays continuous through every voice spot (0.25 s windows).
109. Keep `USE_VOICE = False` (the old narration path) unless explicitly asked.

**Don't**
110. Don't pitch/speed the song; don't crossfade or restart it; don't cut the song's ending.
111. Don't duck, side-chain or automate the music under commentary.
112. Don't put the voice in front of the music; don't raise it when ASR can't hear it over the song.
113. Don't add echo, reverb, chorus or delay to the "room" layer.
114. Don't start or stop a voice layer abruptly; no clicks (check largest sample step).
115. Don't add ticking, per-cut whooshes, glitch bursts or a spin sound.
116. Don't leave a stale commentary layer in one master and an updated one in another (MD5 mismatch).
117. Don't re-encode the picture for an audio-only change.
118. Don't trust the WAV's loudness for delivery: measure `ebur128` on the muxed AAC file.

---

## G. Rendering and encoding

**Do**
119. Preview at 720p (1280×720, CRF 18 slow, raw RGB pipe, AAC 320k of `audio_mix.wav`).
120. Master at 1080p, first generation, single pass: `-preset slow -crf 23 -pix_fmt yuv420p -r 30 -fps_mode cfr -g 60
     -keyint_min 1 -sc_threshold 0 -bf 2 -threads 4 -x264-params rc-lookahead=16:sync-lookahead=0` + bt709 tags +
     `-movflags +faststart`.
121. Convert RGB→YUV with the explicit filter: `scale=in_range=full:out_color_matrix=bt709:out_range=tv,
     format=yuv420p,setsar=1,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709`.
122. Mux with `-map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 320k -ar 48000 -ac 2 -movflags +faststart -shortest`.
123. Write RGB24 (not BGR) when piping colour variants; write gray only for B&W.
124. Assert the master's frame count equals 1026 and its duration 34.2 s before muxing.
125. Run long renders detached (`setsid nohup … &`, log, exit marker); poll occasionally, not in a loop.
126. Watch memory: clip caches capped at 3; renderer RSS ≈ 1–1.1 GB; don't start two heavy renders on a 16 GB box.
127. Quarantine stale chunks and broken experiments (`work/.../old/*_BROKEN*`); never leave them in `out/`.

**Don't**
128. Don't use `bw_fx.TOTAL` as the film length (it is 34 after import); use 1026 / sum of blocks.
129. Don't reuse chunk files after a timeline edit; don't mix fresh and stale chunks.
130. Don't concat chunks with `-c copy` unless codec parameters are identical; don't skip the frame-count check.
131. Don't forget `-fps_mode cfr` / `-r 30` — variable frame rate or duplicated frames fail review.
132. Don't drop colour tags (`bt709`/`tv`); don't encode into `yuv444` or 10-bit for delivery.
133. Don't re-encode the audio per-video from different settings; one mix, one AAC recipe, same MD5 everywhere.
134. Don't run a foreground long render from an agent shell without detaching where a timeout could kill it.
135. Don't re-render everything when a single block changed — unless you are doing a single-pass master anyway.

---

## H. Verification and QA

**Do**
136. Verify the decoded deliverable, not the source frames.
137. Run `scripts/verify_master.py`: atoms/faststart, streams, size, CFR, frames, full decode, cadence, audio MD5,
     LUFS/LRA/TP.
138. Run `review.py --fps 30 --size 1920x1080 --seconds 34.2 --web --auto --max-peak -1`; require `errors: []`.
139. Inspect every `local_flashes_xy` candidate and every `largest_changes` entry; know what caused each.
140. Check `near_solid_runs` only contains the intended fade; `low_motion_runs` / `doubled` / `irregular` empty.
141. Run `scripts/audit_swap.py` on every variant against the reference master (shift-0 diff, shift search on
     outliers, chroma/bars audit, changed-range diffs).
142. Run a chroma audit on swapped ranges: every swapped frame ≥ ~25 picture chroma, B&W neighbours ≤ ~4, bars ≤ ~1.5
     spread.
143. Compare against the full region, not only the intended frames: block before/inside/after and the next blocks.
144. Look at full-resolution stills of every block and native-cadence strips of every transition.
145. Run `tempo.py` and check pace bands; look for dead (> 1 % pairs under 1 %) or quiet runs where motion is intended.
146. Check file sizes/mtimes of previous masters before and after — approved masters must be unchanged.
147. Record the numbers in the docs (bytes, frames, bitrates, LUFS, LRA, dBTP, MD5s, diff stats, chroma).

**Don't**
148. Don't accept "looks colour" or "looks in sync" from thumbnails; open 100 % frames and measure.
149. Don't skip the shift search because the fix "only touches 17 frames" — the bug lived in the 52 frames after them.
150. Don't treat identical final-fade frames as a failed shift search (exclude the fade or accept them).
151. Don't ignore a single frame above the alignment/diff threshold without explaining it (e.g. swapped clip, fade).
152. Don't trust a player's error message over an ffmpeg full decode + a second player.
153. Don't mark work complete with a failing check — fix the encode, not the gate.

---

## I. Playback, delivery, docs

**Do**
154. Deliver H.264 High + AAC-LC MP4 with faststart; it plays everywhere.
155. If VLC refuses: check for the missing FFmpeg plugin (Arch: `vlc-plugin-ffmpeg`) before doubting the file.
156. Put deliverables in `out/` with clear names; move superseded files to `work/.../old/` with descriptive names.
157. Link files by absolute path in the reply; embed the proof strip/poster inline.
158. State the delivery format plainly: codec/profile, size, duration, fps, audio, loudness.
159. Add the contact sheet + poster for each new master (with swapped frames injected and labelled).
160. Update README (table row, section, rebuild commands) and credits; note the docs are shared — edit your section only.

**Don't**
161. Don't claim a file plays everywhere without checking at least ffmpeg + one independent player.
162. Don't change delivery codec/profile because one local player fails.
163. Don't leave deliverables only in `work/` or only in chat; copy to `out/` and document.
164. Don't leave broken experiments in `out/` that look like deliverables.
165. Don't overwrite the approved master with a variant.

---

## J. Review loop and communication

**Do**
166. Reproduce the complaint exactly ("frames 542–558 replay the orbit in B&W" was the user's "ending few parts …
     still B&W").
167. When a repeated complaint arrives, widen the audit scope (before/inside/after + following blocks) before replying.
168. Send a before/after strip (old vs new at the same frames) plus the sequence strip of the fixed region.
169. Say what stayed untouched (main masters, audio MD5, previous files) — reviewers worry about regressions.
170. Offer the next sensible options at the end (tweak a clip, promote the variant, adjust saturation) rather than
     guessing silently.
171. Keep replies structured: what changed → file link → proof → numbers → what's next.

**Don't**
172. Don't blame the reviewer's screen/player without evidence.
173. Don't answer a "go through it, check it out properly" note with a one-line "it's fine"; run the audit and show it.
174. Don't hide a failed attempt; label it, move it out of `out/`, explain the root cause briefly.
