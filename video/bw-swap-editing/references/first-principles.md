# First principles — what makes an archive edit land

This file is the taste and reasoning layer under [../SKILL.md](../SKILL.md). The engine can render anything;
these principles decide what is worth rendering.

---

## 1. The film is an argument, not a highlight reel

An archive edit earns its length by saying one thing about its subject and proving it with real moments.

- **One thesis, stated by structure.** SEVEN. argues a career in seven titles: *Origin (the kid, 2007–2008) →
  Silver Era (six titles with one team, 2014–2020) → Red Chapter (2025–2026, a new team in red) → Still chasing.*
  The chapter cards (`SILVER ERA`, `SIX TITLES. ONE TEAM.`, `THE RED CHAPTER`, `STILL CHASING.`) are the argument's
  joints; the footage is the evidence.
- **A list is a spine.** Counting structure gives rhythm and a promise of completeness: seven crowns, one count-up
  (100→106), 34 records. The viewer feels progress even when moments are reordered.
- **Every block answers "why is this here?"** A celebration gesture plays out; a number lands; a place/date tag
  anchors it; a memory returns. If a block only repeats the previous one, it is cut or replaced.
- **Land on the hits.** The 2× `SIX TITLES. ONE TEAM.` card halves into a bar; the orbit is cut off mid-spin by
  the clap; `THE RED CHAPTER` lands on the 18.63 s drop; the giant `SEVEN.` hits at 31.53 s with the line
  "seven-time" over it. Big visual events sit on musical events.
- **Return, transformed.** The 2020 arms-up throw appears as cold-open beat, hero hold, ghost under the card,
  and CROWN 07. A returning image gains meaning each time. Do not loop it passively.

**Test:** mute the music and describe each block in one sentence. If two sentences are the same, cut one.

---

## 2. One timeline, many looks (the swap model)

The single most reusable idea in this project: **separate the cut from the look**.

- The timeline (block table, cut points, copy, keyframes of motion, audio cues) is canonical and shared.
- A look is a render of that timeline: B&W, Ferrari-red type, full colour, colour in one block, red type + colour
  orbit. Every look is judged on how it changes emphasis, not on having a different edit.
- Because the timeline is canonical, a variant can be verified mechanically: every frame outside the swapped
  range must equal the reference (shift 0). That is what makes a variant trustworthy.
- The first look built is B&W. It is the hardest to fake — no colour to hide behind — and it exposes weak
  composition, weak type and weak footage immediately. Colour, red type and colour accents are then control
  knobs on a proven cut.

---

## 3. Footage: real, credited, chosen for gesture

- **Real archive only.** Every picture comes from a real broadcast/highlight upload; credits list source URLs,
  clip names, channels and rights notes. The edit is a fan work, not a clearance: say so in credits.
- **Extract for the gesture, not the highlight.** Choose source windows where the action completes (arms finish
  rising, the fist reaches the top, the pass completes). A 0.6 s archive moment cut before the gesture finishes
  reads as a glitch. `ext_clips.py` uses longer windows and slow-motion (`setpts`) exactly for this.
- **Match era to meaning.** A record has no single "day" — use a related moment from the right era; for the real
  milestones (first title 2008, seventh 2020, first Ferrari win 2026) use the exact day, and tag it with place and
  date.
- **Coverage across eras.** Mix close-ups (face, helmet, visor, fists), wide celebrations (arms-out throws,
  podium, parc fermé), machines (onboards, front/side cars, aerials) and crowd/human exterior shots. A film built
  only of faces loses scale; only of cars loses the person.
- **Clips are 1080p30.** 50 fps sources are resampled to 30 (motion interpolation only when the effective source
  rate would drop below 27.5 fps after a speed ramp). Frame counts are verified after extraction (`got >= want`).
  Each clip gets a short mnemonic name (`x20_hold`, `x24_spray`, `x22_tgh`, `0350_20_helmet_dusk`) so blocks read
  like a script.
- **Aspect and crop.** Source 16:9; clips are zoom-cropped on the subject (zoom 1.14–1.54) and scaled to 1920×1080,
  then the engine crops to the 2.39:1 band (`BAR=138`) or warps them for diptychs/splits.

---

## 4. The B&W look: silver-gelatin, not desaturated video

Why black and white wins for a career portrait:

- **It unifies eras.** 2008 broadcast SD, 2014 night races, 2020 onboard, 2026 4K highlights all have different
  cameras, colour science and compression. In monochrome with shared grain, halation and weave they read as one
  archive.
- **Type owns the frame.** White (or red) type over monochrome does not fight red suits, yellow helmets, green
  kerbs and sponsor boards. Over colour it competes.
- **It carries "hall of fame" weight.** Monochrome signals archive, monument, memory; the 2026 red era still
  reads through imagery and the chapter card.

The grade in `bw_fx.py` (`grade()`), tuned by eye and then left alone:

1. luma mix `0.26R + 0.58G + 0.16B` (more red than Rec.601 → silver-friendly skin and reds);
2. levels: clip at 0.032, white at 0.952;
3. gamma `1/1.045`;
4. smoothstep `s = x²(3−2x)`, then `0.70·s + 0.30·x` (contrast without crushing);
5. clarity: unsharp `0.42 × (out − blur σ1.1)`;
6. highlight shoulder: above 226 compress to 0.56 slope.

Then **finish** (`finish()`): highlight bloom (threshold 188, two ¼-res gaussians σ2.2/σ9.0, amplitudes 15/30),
vignette 0.30, gate weave (sub-pixel drift + scale breathing), luminance flicker (≈ ±2.5 %), two-layer 35 mm grain
(6.9·grain·(0.62+0.50·(1−lum)) + 1.35·grain second layer), rare dust and scratches (13 % chance/frame of a thin
vertical scratch; 0–3 specks). Bars are `BLACK = 4.0` (never 0) so grain and halation reach them like film.

**Geometry:** 1920×1080, `BAR = 138` → active band y 138–942, 804 px tall = 2.388:1. The bars carry the HUD chrome:
top-left `SEVEN. / A LEWIS HAMILTON FILM`, top-right chapter name, bottom-centre career line
`7× WORLD CHAMPION · 106 WINS · 105 POLES · 209 PODIUMS`, corner plus marks.

---

## 5. The colour look: a grade, not a LUT

When the film is rendered in colour (`color_fx.py`), the footage must still feel like one film:

- hue-preserving luminance S-curve (levels 0.022–0.972, gamma 0.96, smoothstep mixed 0.56/0.44, ratio applied to RGB);
- saturation **×1.24** around Rec.709 luma;
- split tone: warm highlights (+0.030 R, +0.008 G, −0.024 B), cool shadows (−0.010, +0.004, +0.026 B);
- clarity `0.30 × (out − blur)`, highlight shoulder above 232 ×0.56;
- per-channel halation/bloom; warm-white lens streaks and sweeps (`LIGHT_TINT = (1.0, 0.965, 0.905)`);
- monochrome grain shared across channels (not per-channel RGB noise — that reads as video noise).

**Where colour wins (SEVEN. viewer's verdict):** the Red Chapter (Ferrari red, yellow helmet, Barcelona podium),
the 2022 Silverstone overtake (Red Bull navy / Ferrari red / Mercedes teal mid-pass), the Union Jack at
Silverstone, 2014 Abu Dhabi night lights. **Where B&W wins:** everything else — coherence, type legibility,
monument weight. The colour master stays an alternate; B&W is the primary.

**Colour is a punctuation mark in swaps.** Putting colour into *one* block of a B&W film (the orbit) makes it a
flash-card interlude: colour arrives as an event, hits hard, and leaves. Rules:
- every frame in the block must read unmistakably in colour (picture chroma ≥ ~27; choose clips for saturation);
- the letterbox bars stay black; the type stays the variant's colour (red or white) on top;
- the block ends on a cut, not a fade; the film returns to B&W immediately after.

---

## 6. Typography: a system, not decoration

Two families do all the work: **Anton** (display: titles, numerals, big kinetic words) and **Barlow Condensed**
(SemiBold for labels/kickers/meta, Black for dial rows and tag lines). Everything is uppercase, tightly tracked,
Optically aligned to a grid: 96 px / 104 px side margins, chrome at y 84 and y 1018, HUD lower-third baseline ≈ y 896.

**Hierarchy (one job per element):**
- **Display** (Anton 100–250 px, rare): the title `SEVEN.`, chapter words (`SILVER ERA`, `THE RED CHAPTER`), the
  giant kinetic line (`ONE TEAM.` 128 px on top, `THROUGH GOES` / `HAMILTON!`, `STILL CHASING.`), count-ups.
- **Title/caption** (Anton 54–72 px or Barlow Black 42–60 px): the HUD title line — `7× WORLD CHAMPION`,
  `FIRST WIN IN RED.`, `TITLES IN THREE DECADES`.
- **Labels/meta** (Barlow 23–34 px, tracking 0.12–0.28, alpha 0.5–0.9): kickers (`01 / ORIGIN`, `CAREER RECORDS /
  2008 — 2026`), dates, locations, sublines, dial meta, plus marks.

**Rules that held up:**
- **One idea per block.** A card says one thing; a footage block carries one HUD (title + subline) and at most one
  big kinetic word. If the copy explains the edit, delete it.
- **Copy is factual and verified.** Numbers and dates come from sources checked at the time (Wikipedia records
  page, official race results); every claim on screen is positive and real — no invented milestones, no waits or
  droughts dressed up as records. Write the facts list in the README with the check date.
- **No self-labels.** Never put `B&W FX CUT`, `34.2 SEC`, codec, runtime, version or "archive cut" on screen. The
  only meta text allowed is in-universe: `A LEWIS HAMILTON FILM / 2026`.
- **Type lands with motion.** Words enter with ease-out presence (`P(l, st, dur) = 1−e^(−(l−st+1)/dur)`), often
  with a small slide/scale-from-1.12 and a 1–3 frame alpha ramp; not with bouncy or elastic easing.
- **Type never fights the subject's face.** Big type sits on cards or on the side/away from the face; HUD copy sits
  in the lower third over feet/machinery, with a scrim if the plate is bright.
- **Scrims over pure text backing.** Left/bottom linear or radial dark scrims (black, 0.3–0.6 strength) keep type
  legible over white jerseys and bright skies. On the orbit the scrim is a hard horizontal ramp: black to x = 760,
  clearing by x = 1280.
- **Shadow = depth.** All canvas alpha gets a small drop shadow (offset +4,+3 px, blur σ3.2, 62 % strength, capped
  at 0.85) before the colour composite, so type survives busy highlights.
- **Numbers format like broadcast:** `7×`, `106`, `5,301.5`, `07 / 07`, `2014 — 2020` (en dash, thin spaces around
  the separators), tracking 0.16–0.24 on small caps lines.
- **Red type is exact:** Rosso Corsa `#FF2800` = float `(255, 40, 0)`. Composite it before the film finish so red
  gets its own halation and the shared grain; never tint the whole frame red, never use pure `#FF0000`.
- **Bigger is not better.** When display type started competing with the subject (the MOVE 37 "Lower Type" pass),
  scaling display type down ~55–65 % while keeping all copy fixed the film. The subject must be the biggest thing
  in the frame most of the time.

**Typography anti-patterns:** more than two families; drop shadows/outlines/bevels on type; more than one accent
colour plus neutral; all-caps paragraphs; text over a face; copy that narrates what the viewer can see; a title on
every single shot (sparse is a choice — 25 of 42 blocks can carry no type at all).

---

## 7. Motion and FX grammar

Every FX is optional and must serve a cut, a beat or a landing. The palette that worked:

| Effect | How | When |
|---|---|---|
| hard cut on the beat | block boundary at the grid (±2 f) | every cut |
| one-frame flash on entry | `img + amp·e^(−j/1.15)`, amp 30 (≥3 f), 14 (2 f), 6 (1 f) | new scenes, flashes |
| echo punch | `screen(img, warp(img, ±dx))` on frame 0 of a span | punch-ins, orbit records, embrace |
| zoom/smear blur on entry | `zoom_blur` / `motion_blur` averaging 5 warped copies | car shots, night track, pans |
| glitch / VHS tear | seeded horizontal band shifts, scanline darkening, noise blocks | entries of raw/hard scenes (CROWN 07, 2008 onboard, champagne, TGT) |
| anamorphic streak | horizontal gaussian line + wide glow | every new scene, low intensity |
| diagonal sweep | moving gaussian band | cards, hero shots, title slam |
| particles | seeded drifting dots, white alpha, small | over cards and dark plates |
| viewfinder bracket | four corner L-brackets growing in | footage HUDs ("camera-look") |
| plus grid | small registration plus marks in the bars | chrome on every footage block |
| double exposure | second graded clip ghost at 0.15–0.34 over the plate | card ghosts, flag+trophy, diptych |
| diptych / triptych | sliding two/three panels with separate clips & grading | contrasts (`THE ROOKIE | THE CHAMPION`, `THREE CROWNS`) |
| hold / slow push | 1.02→1.10 zoom over the block, 24–44 frames | celebration peaks, lockup (`x26_wall` 116 f) |

**Rules:**
- **Acceleration reads as a spin.** A list of records plays spans 5, 4, 4, 3×8, 2×10, 1×13 frames (70 f total) and
  is *cut off mid-lap by the clap* — no deceleration, no landing, no duplicate rows. Cutting a long montage early
  is free: generate the whole schedule, play its first frames, cut.
- **Flash amplitude scales with span.** A 1-frame flash needs only 6–14 extra brightness; 30 would white-out the
  strobe.
- **Ripple-free randomness.** All FX random choices are seeded by the frame index; re-rendering a single frame in
  a new process yields the identical frame.
- **Pace by measurement:** SEVEN.'s B&W master: median changed area 33 %, 94.8 % of frame pairs change ≥ 8 %,
  0 % under 1 %; the strongest passage is the 12.6–14.0 s card+champagne+flag run (56.7 %); quiet passages are
  deliberate holds (arms-up hero 13.7 %, final lockup 8.9 %). `tempo.py` measures it; don't guess.

---

## 8. Pacing and holds

- **30 fps, 1026 frames, 34.2 s, 103 BPM, 13 bars of 70 f + 116 f finale.** Bar = 4 beats = 70 frames.
- **Typical block lengths:** 14–26 frames for a shot (0.47–0.87 s); 35 frames for a half-bar card or a full
  champagne beat; 38–50 frames for a hero celebration or an overtake; 116 frames for the final lockup backplate.
- **Holds are earned by gesture, not by emptiness.** 37 f hero arms-up hold; 17 f CROWN 07; 18 f per memory.
- **Three memories, then one continuous backplate.** No cross-fading loop of five clips — one un-looped 116-frame
  shot under the lockup. Calm, non-repeating endings.
- **The opening is a question.** Cold open: title slam → 2026 fastest era → 2008 origin → 2020 throw; it promises
  "how did he get from there to here?" and the chapters answer it.
- **Silence is an accent.** The orbit has no dedicated whoosh or tick; the existing crown→red build swell rises
  underneath and its impact lands on the next card.

---

## 9. What was rejected (and why it matters)

| Rejected thing | Why | Principle |
|---|---|---|
| Paper-cut layer: stickers, torn cards, tape, stars, checkered scrap panels | The real footage + type was stronger; scrapbook graphics dated it | Real footage and type only; no gimmick overlay |
| 1.2× pitched/sped-up instrumental | User wanted the supplied song as recorded | Instrumental at original speed/pitch, always |
| Voice in front + music ducking | Song must stay the lead; ducking pumps | Never duck; layer behind |
| Echo/reverb on commentary | Sounded like an effect, not a room | Room = band-pass + level + fades, no echo |
| Commentary's first dry placement | "Through goes" led the picture by ~0.8 s | Audio follows picture (moved +0.35 s) |
| Technical self-labels (`B&W FX CUT / 34.2 SEC`, `ARCHIVE CUT`) | Meta-noise | No self-labels on screen |
| Song-title words/thesis words on screen (`LESS`, `DOUBT`, …) | Belonged to the rejected paper edit | Film is titled `SEVEN.`; copy is career facts |
| Two record-book sections (one at bar 6, one at 17.5 s) | Repetition | One section, one place; move, don't duplicate |
| Record book playing its full 70 f (2.33 s) | Too long; killed the run into the clap | Play only its first 17 f and cut mid-spin |
| A 15-frame spinner at 17.5 s | Abrupt; lost the acceleration | Non-linear spans (5,4,4,3…), cut by the clap |
| Spin sound: swell, detent tick, exit whoosh | Ticking/sfx clutter | No dedicated spin SFX; let the music build |
| Wait/drought stats on the records dial | User: only positive, real records | Curate for the thesis; verify every figure |
| `CAREER WIN #105` sublabel (wrong/dated) | Factual error | Facts checked; 106 wins after Barcelona 2026 |
| Giant display type covering the subject (MOVE 37) | Type competed with Hamilton | Scale display type to serve the image |
| Two stray club-word cards; "ARBITRARY WORDS" | Meaningless decoration | Every word earns its place |
| 1080p "previews" | Wasted the moment; slower review loop | 720p previews only |
| Full 70-frame orbit re-issued at the end of a run | Duplicate replay caused by stale chunks | Variants must be frame-aligned to one timeline |

---

## 10. Working with a reviewer

- **Their words are the spec.** Write down the note verbatim, translate it into one change, make only that change,
  show the proof. If a note is ambiguous ("the later clips are still B&W in the orbit thing"), test the whole
  region — and say what you measured.
- **Preview → approve → master.** Small, fast, honest previews (720p) with a strip and numbers; once approved,
  render the 1080p master once and never touch it again. Every later note becomes a new variant or an audio-only
  remux, not an overwrite.
- **Report what you verified and what you did not.** Numbers beat adjectives: frames, seconds, LUFS, dBTP, MD5,
  byte size, chroma. Note the limits (archive HUD tags still in the footage, illustrative pictures for abstract
  records, music not cleared).
- **Own mistakes quickly.** A stale chunk bug produced B&W orbit frames the reviewer spotted before I did; the
  right reply was the root cause, the fix, a before/after strip and the numbers.
- **Keep a log.** README section per cut: what it is, what is in it, verification numbers, rebuild commands;
  credits file for sources and licences. Future-you and other agents will rely on it.
