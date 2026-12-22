# Dos and Don'ts — the complete catalogue

Every rule here is either a principle that shaped the method or a mistake that cost a pass on the worked example.
Grouped by phase; scan the phase you are in before you start. Specific numbers/names belong to your project, not to
the rule.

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
8. Keep old masters, experiments and caches labelled; never delete an approved deliverable.
9. Follow the project's naming conventions for variants, posters, contact sheets and proof strips.

**Don't**
10. Don't start rendering a master before the look/timeline is approved.
11. Don't deliver full-resolution files as "previews" when the reviewer asked for a smaller preview size.
12. Don't touch other people's/agents' sections of a shared README/credits; re-read and make targeted edits.
13. Don't argue from an earlier partial check when a reviewer says something still looks wrong — re-test the whole
    claim (their eyes have caught real bugs).
14. Don't batch three guesses into one preview when one targeted change answers the note.
15. Don't silently change existing approved sections or masters to make a new variant work.

---

## B. Footage sourcing and clip extraction

**Do**
16. Use real archive footage with a credited source; record URL, channel, licence/rights note in a credits file.
17. Extract clips at the project's fps and resolution, constant frame rate, verified frame counts.
18. Pick source windows that let the gesture finish (arms complete, fist reaches top, pass completes).
19. Slow motion via time-stretch (`setpts`) with speeds around 0.5–0.8 on high-fps sources; never below the point
    where motion breaks.
20. Use motion interpolation only when `source_fps × speed < ~27.5`; otherwise plain `fps=` resampling.
21. Zoom-crop centred on the subject on even pixel dimensions; scale with a good filter (lanczos).
22. Name clips mnemonically; reference clips by name only.
23. Verify decoded frame count of each extracted clip against the requested count (`got >= want`).
24. Keep base clips in one directory and longer/re-timed clips in another; have the engine search both in order.
25. Choose the picture per item for meaning or era; use the exact day for real milestones, a related moment for
    abstract claims, and say so in the notes.
26. Make sure every picture in a colour block actually reads in colour (see D).

**Don't**
27. Don't generate, synthesise or composite fake photographic imagery or logos — draw typography and graphics only.
28. Don't use a clip without a traceable source; don't strip credits.
29. Don't reuse one gesture endlessly without transformation; return to it with a new treatment instead.
30. Don't crop the subject's face or the key action to fit a layout.
31. Don't name clips after positions that break if you re-extract; mnemonic names stay stable.

---

## C. Timeline, cut and sync

**Do**
32. Store the timeline as contiguous `(f0, n)` blocks; assert first `f0 == 0`, adjacency, and sum == `TOTAL`.
33. Keep the local frame `l = f - f0` as the only clock inside a block; derive every animation from `l`/`n`.
34. Fit the timeline to the song: beat grid `t0 + n·60/BPM`, cuts on beats within ±2 frames; document any
    deliberate off-grid cut.
35. Make total length a hard invariant when the song is fixed; compensate inside the section if you add frames.
36. When moving/resizing a block, recompute all downstream `f0` values, re-render affected ranges, and compare the
    new render frame-by-frame to the old one (shift 0 before the edit; expected constant shift after).
37. Keep a long montage's generator intact when cutting it short (truncation is a block-length choice).
38. Cut a runaway list/spinner *mid-motion* on a musical event rather than letting it decelerate or land.
39. Keep one occurrence of each section; if a section must move, move it (don't add a second copy).
40. Seed all randomness from the frame index (and a fixed seed) so frame `f` is reproducible in isolation.
41. Verify container sync: both streams start at 0, decoded-audio lag 0 samples, offset 0.0 ms in the review tool.
42. Align commentary to word onsets against picture frames (`start = target_time − word_offset`).
43. Re-time only the audio layer when the picture is right.
44. Check that each block's first and last frames are in the right blocks after every edit.

**Don't**
45. Don't use global `f` for timing inside a block (only for global randomness).
46. Don't use wall-clock time, global `random`, or process state in rendering.
47. Don't let a voice call lead the action it describes, or trail it past the cut.
48. Don't add a second copy of a section, a duplicate list, or a "bonus" repeat of a block to fill time.
49. Don't hold a spinner on its final item; no deceleration, no landing.
50. Don't add a cut whoosh for every cut or a tick for every row.
51. Don't shift a block "by a frame or two to see"; land it where the grid says.
52. Don't trust a shift you didn't map and check (a stale-cache bug once produced a clean 17-frame shift for the
    frames after a swapped block).

---

## D. Look, colour and swaps

**Do**
53. Grade B&W as silver gelatin: red-weighted luma, black/white points, contrast curve, clarity, highlight
    shoulder, grain, halation, weave, flicker, vignette, dust.
54. Use the film finish (bloom, weave, grain, flicker, dust, vignette, fade) on every frame; cards and footage share
    one film stock.
55. Treat bars as film: near-black (e.g. 4/255) on footage blocks; active band; bars carry only HUD chrome,
    registration marks and type.
56. Keep colour hue-preserving (S-curve on luma, saturation lift, warm highlights/cool shadows, clarity, shoulder,
    per-channel halation, warm-white streaks, shared monochrome grain).
57. Build variants as render paths over the same timeline (ink renderer, colour engine, a per-frame loop for one
    block) — never as a second edit.
58. For accent-ink type: composite the ink over the RGB plate after shadow, then run the RGB finish; verify glyph
    pixels near the ink and plate pixels neutral.
59. For colour-in-one-block: zeroed RGB plate, colour band at the active area, scrim, type on top, RGB finish.
    Measure chroma ≥ ~25 on every swapped frame and ≤ ~4 on its B&W neighbours.
60. Swap a near-grey clip for a saturated clip from the same era and lift saturation slightly (e.g. 1.2× around
    luma) if needed.
61. Audit every variant against the reference master: shift 0 on all non-swapped frames, changed frames in the
    declared range only, bars neutral, chroma as expected.
62. Check the strip: B&W frames before → every swapped frame → first frames after → the following blocks.
63. Prefer a single first-generation render for the master; reading frames from an approved master is only for
    previews.

**Don't**
64. Don't put colour into the letterbox bars (bars stay neutral; ink type may add chroma only in its own rows).
65. Don't tint the whole plate for an accent-ink variant; only glyphs/rules/marks take the ink.
66. Don't use pure `#FF0000` or designer-blind colours; pick an exact ink value and verify decoded pixels.
67. Don't use per-channel RGB grain (reads as video noise); share one mono grain scalar across channels.
68. Don't over-saturate beyond what the sources carry; per-channel halation already adds glow in highlights.
69. Don't assume a clip is colourful because it is "in colour": measure mean/max−min chroma; watch for dark
    clothing, grey buildings, white suits, night races.
70. Don't leave a colour block looking accidental: it should be a deliberate flash-card block that enters and
    leaves on cuts.
71. Don't splice the swap into old chunk files (the stale replay bug).
72. Don't re-encode a master to make a variant; render the variant from the engine and keep the master unchanged.
73. Don't compare the wrong files when verifying; name variants precisely and check the reference master.

---

## E. Typography and copy

**Do**
74. Use a two-family system (condensed display + condensed grotesque in two weights) and stick to it.
75. Keep three levels: display (big, rare), title/caption (one per block), labels/meta (small, tracked, softer).
76. Draw type as a white alpha mask on the canvas; let the compositor colour it; add the drop shadow before
    compositing.
77. Put type where it does not cover the subject's face; use lower thirds, scrims, top bars and full cards.
78. Add a scrim when type sits over a bright plate; check legibility on the brightest/busiest frame of the block.
79. Make words land with ease-out presence ramps and small slides/scales; time them to the beat.
80. Verify every number, date and claim on screen against a source; note the check date in the docs.
81. Keep only positive, real achievements on screen; phrase records as records.
82. Keep copy casing/formatting consistent (e.g. `7×`, `106 WINS`, en dashes in ranges).
83. Make a chapter card when a section changes; let the card name the turn.
84. Keep the film title as the only title; the song is not named on screen.
85. Scale display type to serve the subject: if the words out-shout the person, lower the display sizes while
    keeping every word.
86. Keep a sparse option: half the blocks can carry no type at all; let the footage play clean.
87. Check chrome on every footage block: top-left film line, top-right chapter, bottom footer line, corner marks.
88. Put a key line where the reviewer asks (e.g. top and larger) and make sure it reads first.

**Don't**
89. Don't put technical self-labels on screen (cut name, runtime, codec, version, "archive cut").
90. Don't put song-title words or old thesis words on screen.
91. Don't use more than one accent colour besides neutral; don't outline or italicise display type.
92. Don't write sentences that narrate the obvious; no paragraph copy; no arbitrary "vibe" words.
93. Don't stack two HUD titles on one block; no competing kinetic words unless they form one phrase.
94. Don't use invented or unverified stats; don't dress up non-records as records.
95. Don't let copy overflow its scrim or collide with the picture region.
96. Don't cut copy to "fix" a busy frame if the real problem is scale or placement.
97. Don't change copy between variants (same words, sizes and timings in every look).

---

## F. Audio

**Do**
98. Keep the instrumental at original speed/pitch, full level, through the entire film.
99. Mix `instrumental + sfx_gain·SFX + commentary layers`; never duck the song.
100. Build SFX procedurally; place only on structural events (title, a couple of scene launches, chapter landings,
     lockup hits).
101. Give a montage no dedicated SFX when the musical build already carries it.
102. Filter commentary for "room": high-pass ~280 Hz (12 dB/oct) + low-pass ~3.2 kHz (24 dB/oct); no echo, no reverb.
103. Level commentary layers with RMS targets and a soft tanh ceiling on the layer only, so the mix needs no limiter
     when gain is safe.
104. Fade commentary with long cosine envelopes (≈ 0.3–1.1 s) — in over the lead-in, out across the cut/fade.
105. Place the drop so key words hit the action or the musical hit they comment on.
106. Master to the target loudness; keep gain such that true peak after gain ≤ −1.0 dBTP, then re-measure after AAC.
107. Do audio-only passes by rebuilding `audio_mix.wav` and remuxing every master with `-c:v copy`.
108. Verify identical decoded-audio MD5 across all masters and offset 0.0 ms in review.
109. Verify the song's RMS stays continuous through every voice spot (0.25 s windows).
110. Keep any in-front-voice/duck path disabled unless explicitly asked for.

**Don't**
111. Don't pitch/speed the song; don't crossfade or restart it; don't cut its ending.
112. Don't duck, side-chain or automate the music under commentary.
113. Don't put the voice in front of the music; don't raise it when ASR can't hear it over the song.
114. Don't add echo, reverb, chorus or delay to the "room" layer.
115. Don't start or stop a voice layer abruptly; no clicks (check the largest sample step).
116. Don't add ticking, per-cut whooshes, glitch bursts or a spin sound.
117. Don't leave a stale commentary layer in one master and an updated one in another (MD5 mismatch).
118. Don't re-encode the picture for an audio-only change.
119. Don't trust the WAV's loudness for delivery: measure `ebur128` on the muxed AAC file.

---

## G. Rendering and encoding

**Do**
120. Preview at the requested preview size (e.g. 1280×720, CRF 18 slow, raw RGB pipe, same AAC 320k mix).
121. Master at full resolution, first generation, single pass: `-preset slow -crf 23 -pix_fmt yuv420p -r FPS
     -fps_mode cfr -g 60 -keyint_min 1 -sc_threshold 0 -bf 2 -threads 4 -x264-params
     rc-lookahead=16:sync-lookahead=0` + bt709 tags + `-movflags +faststart`.
122. Convert RGB→YUV with the explicit filter: `scale=in_range=full:out_color_matrix=bt709:out_range=tv,
     format=yuv420p,setsar=1,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709`.
123. Mux with `-map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 320k -ar 48000 -ac 2 -movflags +faststart -shortest`.
124. Write RGB24 (not BGR) when piping colour variants; write gray only for B&W.
125. Assert the master's frame count == `TOTAL` and duration before muxing.
126. Run long renders detached (`setsid nohup … &`, log, exit marker); poll the log occasionally, not in a loop.
127. Watch memory: cap clip caches (≈ 3 clips); don't start two heavy renders on a 16 GB machine unless asked.
128. Quarantine stale caches and broken experiments (`work/.../old/*_BROKEN*`); never leave them in `out/`.

**Don't**
129. Don't read a mutable module global for the film length; pass `TOTAL` explicitly or sum the blocks.
130. Don't reuse chunk files after a timeline edit; don't mix fresh and stale chunks.
131. Don't concat chunks with `-c copy` unless codec parameters are identical; don't skip the frame-count check.
132. Don't forget `-fps_mode cfr` / `-r FPS` — variable frame rate or duplicated frames fail review.
133. Don't drop colour tags (`bt709`/`tv`); don't encode to yuv444 or 10-bit for delivery unless asked.
134. Don't re-encode the audio with different settings per master; one mix, one AAC recipe, same MD5 everywhere.
135. Don't run a long render in a foreground shell where a timeout can kill it; detach.
136. Don't re-render everything when a single block changed unless doing a single-pass master anyway.

---

## H. Verification and QA

**Do**
137. Verify the decoded deliverable, not the source frames or a WAV.
138. Run `scripts/verify_master.py`: atoms/faststart, streams, size, CFR, frames, full decode, cadence, audio MD5,
     LUFS/LRA/TP.
139. Run `review.py --fps … --size … --seconds … --web --auto --max-peak -1`; require `errors: []`.
140. Inspect every `local_flashes_xy` candidate and every `largest_changes` entry; know what caused each.
141. Check `near_solid_runs` only contains the intended fade; `low_motion_runs` / doubled / irregular empty.
142. Run `scripts/audit_swap.py` on every variant against the reference master (shift-0 diff, shift search on
     outliers, chroma/bars audit, changed-range diffs).
143. Run a chroma audit on swapped ranges: every swapped frame clearly coloured, B&W neighbours near-neutral, bars
     neutral.
144. Compare the full region, not only the intended frames: block before/inside/after and the following blocks.
145. Look at full-resolution stills of every block and native-cadence strips of every transition.
146. Run `tempo.py` and check pace bands; look for dead stretches or quiet runs where motion is intended.
147. Check previous masters' sizes/mtimes before and after — approved masters must be unchanged.
148. Record the numbers in the docs (bytes, frames, bitrates, LUFS, LRA, dBTP, MD5s, diff stats, chroma).

**Don't**
149. Don't accept "looks colour" or "looks in sync" from thumbnails; open 100 % frames and measure.
150. Don't skip the shift search because the fix "only touches one block" — the bug may live in the frames after it.
151. Don't treat identical final-fade frames as a failed shift search (exclude the fade or accept them).
152. Don't ignore a single frame above the alignment/diff threshold without explaining it.
153. Don't trust a player's error message over an ffmpeg full decode plus a second player.
154. Don't mark work complete with a failing check — fix the encode, not the gate.

---

## I. Playback, delivery, docs

**Do**
155. Deliver standard H.264 High + AAC-LC MP4 with faststart (or the project's stated format); it plays everywhere.
156. If VLC refuses: check for the missing FFmpeg plugin (Arch: `vlc-plugin-ffmpeg`) before doubting the file.
157. Put deliverables in `out/` with clear names; move superseded files to `work/.../old/` with descriptive names.
158. Link files by absolute path in the reply; embed the proof strip/poster inline where useful.
159. State the delivery format plainly: codec/profile, size, duration, fps, audio, loudness.
160. Add the contact sheet + poster for each new master (with swapped frames injected and labelled).
161. Update the README (table row, section, rebuild commands) and credits; edit only your own section.

**Don't**
162. Don't claim a file plays everywhere without checking at least ffmpeg + one independent player.
163. Don't change delivery codec/profile because one local player fails.
164. Don't leave deliverables only in `work/` or only in chat; copy to `out/` and document.
165. Don't leave broken experiments in `out/` that look like deliverables.
166. Don't overwrite the approved master with a variant.

---

## J. Review loop and communication

**Do**
167. Reproduce the complaint exactly before replying; map the user's words to specific frames.
168. When a repeated complaint arrives, widen the audit scope (before/inside/after + following blocks).
169. Send a before/after strip (old vs new at the same frames) plus the sequence strip of the fixed region.
170. Say what stayed untouched (main masters, audio MD5, previous files) — reviewers worry about regressions.
171. Offer the next sensible options at the end (tweak a clip, promote the variant, adjust saturation) rather than
     guessing silently.
172. Keep replies structured: what changed → file link → proof → numbers → what's next.

**Don't**
173. Don't blame the reviewer's screen/player without evidence.
174. Don't answer a "go through it, check it out properly" note with a one-line "it's fine"; run the audit and show
     it.
175. Don't hide a failed attempt; label it, move it out of `out/`, explain the root cause briefly.
