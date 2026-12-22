# First principles — what makes an archive edit land

The taste and reasoning layer under [../SKILL.md](../SKILL.md). The engine can render anything; these principles
decide what is worth rendering. All concrete numbers/quotes from the worked example are in
[case-study-seven.md](case-study-seven.md).

---

## 1. The film is an argument, not a highlight reel

An archive edit earns its length by saying one thing about its subject and proving it with real moments.

- **One thesis, stated by structure.** Pick a claim the footage can prove, break it into 2–4 chapters, and let
  chapter cards name the turns. Worked example: a career in seven titles as *Origin → Silver Era → Red Chapter →
  Still chasing*.
- **A list is a spine.** Counting structures give rhythm and a promise of completeness: seven crowns, one
  count-up, a catalogue of records. The viewer feels progress even when moments are reordered.
- **Every block answers "why is this here?"** A celebration gesture plays out; a number lands; a place/date tag
  anchors it; a memory returns. If a block only repeats the previous one, cut or replace it.
- **Land on the hits.** Put big visual events on musical events: the count-up hits on the drop, the accelerated
  card ends before a fill, a list is cut off mid-motion by a clap, the giant title slams with the vocal phrase or
  main hit.
- **Return, transformed.** A recurring image (a gesture, a helmet, a wall) gains meaning each time it returns
  with a different treatment. Do not loop it passively.

**Test:** mute the music and describe each block in one sentence. If two sentences are the same, cut one.

---

## 2. One timeline, many looks (the swap model)

The most reusable idea in this style: **separate the cut from the look**.

- The timeline (block table, cut points, copy, motion keyframes, audio cues) is canonical and shared.
- A look is a render of that timeline: B&W, accent-ink type, full colour, colour in one block, ink + colour
  block. Every look is judged on how it shifts emphasis, not on being a different edit.
- Because the timeline is canonical, a variant can be verified mechanically: every frame outside the swapped
  range must equal the reference (shift 0). That is what makes a variant trustworthy.
- Build B&W first. It is the hardest to fake — no colour to hide behind — and exposes weak composition, weak
  type and weak footage immediately. Colour, ink colour and colour accents are then control knobs on a proven cut.

---

## 3. Footage: real, credited, chosen for gesture

- **Real archive only.** Every picture comes from a credited real source; record URL, channel, licence/rights
  status and clip names. A fan edit is not a clearance — say so in credits.
- **Extract for the gesture, not the highlight.** Choose source windows where the action completes (arms finish
  rising, the fist reaches the top, the pass completes). An archive moment cut before the gesture finishes reads
  as a glitch. Use longer windows and slow motion rather than cutting short.
- **Match era to meaning.** For abstract claims (statistics, streaks, records) use a related moment from the right
  era; for real milestones (a first title, a final win) use the exact day and tag it with place and date.
- **Coverage across eras and scales.** Mix close-ups (face, helmet, fists), wide celebrations, machinery
  (onboards, cars, aerials) and crowd/human exterior shots. A film of only faces loses scale; only machines loses
  the person.
- **Standardise clips at ingest.** Project fps (default 30) and resolution (default 1920×1080), constant frame
  rate, verified frame count. Slow-motion via time-stretch (`setpts`); motion interpolation only where the
  effective source rate would drop below ≈ 27.5 fps.
- **Name clips mnemonically** (`x24_spray`-style helper names or plain words like `winner-embrace`); blocks refer
  to clips by name so the edit reads like a script.
- **Frame the subject.** Crop/zoom to the subject on even pixel dimensions, scale with a good filter, then let the
  engine crop/warp into the active band or split panels.

---

## 4. The B&W look: silver-gelatin, not desaturated video

Why black and white wins for a career portrait or any mixed-era archive:

- **It unifies eras.** SD broadcast, night races, 2020s onboard cameras and 4K highlights have different colour
  science and compression. In monochrome with shared grain, halation and weave they read as one archive.
- **Type owns the frame.** White or ink-coloured type over monochrome does not fight liveries, helmets, grass and
  sponsor boards the way type over colour does.
- **It carries archive/monument weight.** Monochrome signals memory and record; a bright new era still reads
  through imagery and chapter cards.

A grade recipe that held up (tune, don't worship):

1. luma mix slightly red-weighted (e.g. `0.26R + 0.58G + 0.16B`) for silver-friendly skin and reds;
2. clip black point and white point (e.g. 0.032–0.952) to use the full scale;
3. mild gamma;
4. smoothstep contrast mixed with the linear signal (e.g. 70/30) for contrast without crushing;
5. clarity/unsharp (σ ≈ 1.1 px) at low strength;
6. highlight shoulder (compress above ≈ 226 with slope ≈ 0.56).

Then **finish** every frame — footage and cards alike: highlight bloom (threshold ≈ 188, two low-res Gaussian
radii), vignette, gate weave (sub-pixel drift + slight scale breathing), luminance flicker (≈ ±2.5 %), two-layer
35 mm grain, rare dust and faint scratches. Bars use near-black (`4/255`) rather than 0 so grain and halation live
in them like film.

Geometry: letterbox band inside 16:9 is the default presentation; the bars carry chrome (film line, chapter, footer,
registration marks). It is a house default, not a requirement — any consistent band works.

---

## 5. The colour look: a grade, not a LUT

If the film is rendered in colour, it must still feel like one film:

- hue-preserving luminance S-curve; saturation lift around Rec.709 luma (≈ ×1.2); split tone (warm highlights,
  cool shadows); mild clarity; highlight shoulder;
- per-channel halation/bloom; warm-white lens streaks and sweeps;
- monochrome grain shared across channels (never per-channel RGB noise — that reads as video noise);
- the same weave, flicker, dust and vignette as the B&W master.

**Where colour wins:** scenes where the colour *is* the subject — a team's red era, liveries of different teams in
an overtake, national flags, night lighting. **Where B&W wins:** everything else — coherence, legibility, weight.
Offer the comparison and let the reviewer decide which is primary.

**Colour as punctuation inside a B&W film.** Restricting colour to *one* block makes it a flash-card interlude:
arrives as an event, hits hard, leaves on a cut. Rules: every frame in the block must read unmistakably in
colour (choose clips for saturation); letterbox bars stay black; type stays the variant's ink on top; the film
returns to B&W immediately after.

---

## 6. Typography: a system, not decoration

Pick two families and stay with them: one condensed heavy display face for titles/numerals/kinetic words, one
condensed grotesque in two weights for labels, caps and meta. Everything is uppercase, tightly tracked, aligned to
a grid (side margins, bar baselines, lower-third baselines).

**Hierarchy (one job per element):**
- **Display** — rare, big: the film title, chapter words, a giant kinetic line, count-ups.
- **Title/caption** — one per footage block: the HUD headline plus a smaller location/date/subline.
- **Labels/meta** — small, tracked, softer: kickers, chapter markers, meta on list rows, plus marks.

**Rules that held up**
- **One idea per block.** A card says one thing; a footage block carries one HUD and at most one big kinetic word.
  Copy that narrates what the viewer can already see gets cut.
- **Copy is factual and verified.** Numbers, dates and names come from sources checked on a stated date. Prefer
  positive, real achievements; never dress non-records as records. Record the facts list in the docs.
- **No self-labels.** Never put the cut name, runtime, codec, version or "archive cut" on screen. Only in-universe
  meta text is allowed (a film-credit style "A … FILM / year" line).
- **Type lands with motion.** Words enter with ease-out presence ramps (small slide/scale-from ≈ 1.1 and a short
  alpha ramp), timed to the beat. No bouncy/elastic easing.
- **Type never fights the face.** Big type sits on cards or on the side away from the face; HUD copy sits in the
  lower third over feet/machinery; scrims darken bright plates where needed.
- **Scrims over text backing.** Linear/radial dark scrims (black, ~0.3–0.6) keep type legible over white jerseys
  and bright skies. Over a busy full-frame plate, a horizontal scrim can clear from black behind a dial to full
  image across the other half.
- **Shadow = depth.** Give all type/graphic alpha a small soft drop shadow before colour compositing so it
  survives busy highlights.
- **Numbers look like broadcast:** consistent separators (`·`, en dashes in ranges), `7×` style multipliers,
  thousands separators, leading zeros where used.
- **Ink is exact.** One accent colour, a precise value (e.g. Rosso Corsa `#FF2800`). Composite it before the film
  finish so the ink gets its own halation and the shared grain. Never tint the whole plate for an ink-type variant.
- **Bigger is not better.** If display type starts competing with the subject, scale the display sizes down
  (30–65 %) while keeping every word — the subject should be the biggest thing in the frame most of the time.

**Type anti-patterns:** more than two families; outlines/drop-shadow effects on type; an accent colour plus
several other accents; all-caps paragraphs; text over a face; copy that narrates the obvious; a title on every
shot (a sparse pass with no type on half the blocks is a legitimate study).

---

## 7. Motion and FX grammar

Every FX is optional and must serve a cut, a beat or a landing.

| Effect | How | When |
|---|---|---|
| hard cut on the beat | block boundary on the grid (±2 frames) | every cut |
| one-frame flash on entry | add decaying brightness `amp·e^(−j/τ)`; scale amplitude with the span (bigger spans can take more, 1-frame flashes need only a little) | new scenes, flashes |
| echo punch | screen-blend warped copies of frame 0 for the first 1–2 frames | punch-ins, list entries, embraces |
| zoom / smear blur on entry | average of several slightly zoomed/translated copies | car shots, night tracks, pans |
| glitch / VHS tear | seeded horizontal band shifts, scan-line darkening, noise blocks | raw/hard scene entries |
| anamorphic streak | gaussian line + wide glow | every new scene at low strength |
| diagonal sweep | moving gaussian band | cards, hero shots, title slams |
| particles | seeded drifting dots on the type layer | dark plates and cards |
| viewfinder bracket | four corner L-brackets growing in | camera-look HUDs |
| registration plus marks | small crosses in bars | chrome on footage blocks |
| double exposure | second graded clip ghost at low opacity | card ghosts, flag+trophy style pairings |
| diptych / triptych | sliding two/three panels with separate clips | contrasts, three moments at once |
| hold / slow push | slow zoom or hold over the block | celebration peaks, final lockup backplate |

**Rules**
- **Acceleration reads as motion.** A list of items can run windows that shorten (e.g. 5, 4, 4, 3×8, 2×10,
  1×13 frames) and be *cut off mid-lap by a musical event* — no deceleration, no landing, no duplicate rows.
- **Flash amplitude scales inversely with span.** A 1-frame flash at high amplitude whites out the strobe.
- **Deterministic randomness.** Seed every FX choice from `(seed, frame index)`; a single frame rendered in a new
  process must be identical.
- **Measure pace.** Use `tempo.py` (median changed area, % of pairs changing ≥ 8 %, < 1 % pairs) and inspect
  quiet runs. Strongest passage should be a deliberate montage/card run; quietest should be deliberate holds.
  Worked-example values are sanity bands, not targets: they depend on footage and length.

---

## 8. Pacing and holds

- Pick the bar length from the song (`4 × 60/BPM` s → frames). Plan the cut on bars; mid-beat accents are fine
  when intentional.
- **Typical block lengths:** ~0.4–0.9 s for a cut (12–26 f at 30 fps), ~1.2 s for a half-bar card or full beat
  (35 f), 1.5–2 s for a hero gesture or a longer action (45–60 f), up to 3–4 s for the final lockup backplate.
- **Holds are earned by gesture** (an arms-up completion, a slow push on a portrait) or by a card being read —
  never by empty frames.
- **Ending:** calmer, non-repeating. E.g. 2–3 short memories then one continuous un-looped backplate under the
  final lockup; clean fade (≈ 20 frames).
- **Opening:** a question in 2–3 shots — a title slam, a glimpse of the latest era, the origin — then the chapters.
- **Silence is an accent.** If the music builds under a montage, let it; a dedicated effect can hurt.

---

## 9. What gets rejected (and the principle behind it)

| Rejected thing | Why | Principle |
|---|---|---|
| Paper-collage layer (stickers, torn cards, tape, stars, checkered scraps) | The real footage + type was stronger; scrapbook graphics dated it | Real footage and type only; no gimmick overlay |
| Pitching/speeding the supplied song | The supplied track is the brief | Original speed/pitch, always |
| Voice in front + music ducking | Song must stay the lead; ducking pumps | Never duck; layer behind |
| Echo/reverb on commentary | Sounds like an effect, not a room | Room = band-pass + level + fades, no echo |
| Dry voice leading picture | Described action before it happened | Audio follows picture |
| Technical self-labels (`B&W FX CUT`, runtime, codec) | Meta-noise | No self-labels on screen |
| Song-title words or theses on screen | Belonged to another edit | Film has its own title; copy is subject facts |
| Two copies of one section | Repetition | One section, one place; move, don't duplicate |
| A long spinner/list playing its full lap | Too long; killed the run into the next hit | Cut it mid-motion on a musical event |
| Spin sound (swell, detent tick, exit whoosh) | Clutter against music | No dedicated effect if music carries it |
| Negative/drought stats posing as records | Reviewer: only positive, real records | Curate for the thesis; verify every figure |
| Giant display type covering the subject | Type competed with the subject | Scale type to serve the image |
| Arbitrary decorative words | Meaningless | Every word earns its place |
| Full-resolution "previews" | Slower review, spoiled the final master | Preview at requested size only |
| Stale-cache replay in a variant | Variant appeared twice / in the wrong look | Variants align frame-exact to one timeline |

---

## 10. Working with a reviewer

- **Their words are the spec.** Write the note down, translate it into one change, make only that change, show
  the proof. If a note is ambiguous, test the whole region and report what you measured.
- **Preview → approve → master.** Small, honest previews with a strip and numbers; once approved, render the
  master once and never touch it again. Later notes become new variants or audio-only remuxes, not overwrites.
- **Report what you verified and what you did not.** Numbers beat adjectives: frames, seconds, LUFS, dBTP, MD5,
  bytes, chroma. Note the limits (source artefacts in footage, illustrative pictures, uncleared music).
- **Own mistakes quickly.** If a bug produced what the reviewer spotted, reply with root cause, fix, before/after
  strip and numbers.
- **Keep a log.** One doc section per cut: what it is, what is in it, verification numbers, rebuild commands; a
  credits file for sources and licences. Future-you and other agents rely on it.
