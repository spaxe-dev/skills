# Case study — SEVEN. (Lewis Hamilton archive edit) and its look variants

**This is the worked-example appendix: every project-specific name, number, path and command lives here.** The
general method is in [../SKILL.md](../SKILL.md) and the other references; read those for principles, read this for
a concrete instance: numbers to expect, failure modes to recognise, commands that were actually run.

Project: a 34.2 s fan edit of Lewis Hamilton's career cut to a supplied 103 BPM instrumental. 42 blocks, 1026 frames,
1920×1080 @ 30 fps. Ten FORMULA 1 / Formula 1 Videos YouTube highlight sources (54 archive clips in
`work/remake/clips/` + 21 longer/re-timed clips in `work/bwfx/clips/`, extracted with `tools/ext_clips.py`). Music
and footage are not cleared for commercial use; personal fan edit.

---

## 1. Delivered masters and variants

| file | look | bytes | video bitrate | verification |
|---|---|---|---|---|
| `out/seven_bw_fx_cut.mp4` | **B&W FX Cut** (primary master) | 108,205,401 | ~25.0 Mb/s | H.264 High@L5.0 1920×1080 yuv420p bt709/tv, 1026 f, 34.2 s, 30/1 CFR; AAC-LC 48 kHz stereo 320 kb/s; −14.0 LUFS / LRA 5.6 / −1.8 dBTP; review `errors: []`, offset 0.0 ms; tempo median 33.0 %, ≥8 % 94.8 % |
| `out/seven_bw_fx_red_fonts.mp4` | **Ferrari-red type** (same cut, all typography `#FF2800`) | 145,898,663 | ~33.8 Mb/s | same audio MD5; −14.0 / 5.6 / −1.8; review `errors: []`; glyph pixels ≈ (250,39,4); footage neutral; tempo median 35.6 % |
| `out/seven_color_fx_cut.mp4` | **Color FX Cut** (same cut, broadcast colour, white type) | 111,363,430 | ~25.7 Mb/s | same audio MD5; −14.0 / 5.6 / −1.8; review `errors: []`; tempo median 41.6 %, ≥8 % 97.0 % |
| `out/seven_bw_fx_red_orbit_color.mp4` | **Red type + colour orbit** (only frames 525–541 colour) | 117,711,568 | ~27.2 Mb/s | same audio MD5; −14.0 / 5.6 / −1.8; review `errors: []`, offset 0.0 ms; non-orbit shift-0 diff mean 1.20 / max 1.48; orbit picture chroma 27.2–107.8 vs neighbours 0.5–3.7 |
| `out/seven_bw_fx_red_orbit_color_preview_720p.mp4` | 720p preview of the above (kept) | 71,917,511 | ~16.5 Mb/s | 1280×720 CRF 18; same audio MD5; review `errors: []`; non-orbit diff mean 0.87 max 1.19 |

All share the decoded-audio MD5 `95b45d7c3cad5d0b87094502f8d89792` (mux of `work/bwfx/audio_mix.wav`, AAC 320k).

Assets: `out/seven_bw_fx_poster.jpg` + `_contact_sheet.jpg`; `out/seven_bw_red_fonts_poster.jpg` + contact sheet;
`out/seven_color_fx_poster.jpg` + contact sheet; `out/seven_bw_red_orbit_color_poster.jpg` +
`out/seven_bw_red_orbit_color_contact_sheet.jpg` (40 cells incl. orbit f527/533/537/540 labelled `ORBIT (colour)`).
Proof strips in `work/bwfx/`: `orbit_color_test_strip.jpg`, `red_orbit_color_strip.jpg`, `red_orbit_master_strip.jpg`,
`bug_vs_fixed_strip.jpg`, `preview_720p_sequence_sheet.jpg`, `orbit_all17_exp1.jpg`, `orbit_all17_exp2.jpg`.

---

## 2. Timeline — 42 blocks (30 fps)

| time (s) | frames | section | content |
|---|---|---|---|
| 0.00–0.57 | 0–16 | Cold open | title `SEVEN.` / `LEWIS HAMILTON` (`SEVEN WORLD CHAMPIONSHIPS / ONE STORY`) — sweeps, giant type slam |
| 0.57–2.33 | 17–69 | 01 / Origin | 2026 Ferrari helmet (`BARCELONA · 14.06.2026 / WIN #106 / FIRST FERRARI WIN`) → 2008 McLaren onboard (`INTERLAGOS · 02.11.2008 / FIRST WORLD TITLE / 01 OF 07`) → 2020 arms-up wide throw to the top (`7× WORLD CHAMPION / 2014…2020`) |
| 2.33–3.47 | 70–103 | Origin | `THE ROOKIE` McLaren-Mercedes MP4-23 front (`2007 SEASON / 4 WINS · 9 STRAIGHT PODIUMS`) → young Lewis (`ROOKIE SEASON / 2007`) |
| 3.47–5.23 | 104–156 | Origin | pit-lane embrace freeze (`2008 WORLD CHAMPION / FIRST TITLE · AGE 23`) → 2008 tears (`THE FINAL LAP / INTERLAGOS`, `01 / 07`) → McLaren MP4-23 side |
| 5.23–7.00 | 157–209 | Origin | onboard helmet (`STEVENAGE, UK / BORN 07.01.1985 / KART #203 → F1 #44`) → diptych `THE ROOKIE 2007 | THE CHAMPION 2008` → `01 / 07 · 2008` Interlagos crowd |
| 7.00–7.60 | 210–227 | Card | `SILVER ERA` — `SIX WORLD TITLES WITH MERCEDES-AMG / 2014 · 2015 · 2017 · 2018 · 2019 · 2020` |
| 7.60–9.67 | 228–289 | 02 / Silver Era | W11 brake lights 15 f (`2020 / SILVER ARROWS`) → 2014 Abu Dhabi night 15 f (`ABU DHABI · 23.11.2014 / SECOND WORLD TITLE`) → 2024 Silverstone pan 17 f (`104TH GRAND PRIX WIN / 945-DAY WAIT ENDS`, `RECORD 9TH BRITISH GP WIN`) → 2020 dusk helmet 15 f (`ISTANBUL · 15.11.2020 / SEVENTH WORLD TITLE / 07 OF 07`) |
| 9.67–10.90 | 290–326 | Silver Era | **hero hold** 2020 Istanbul arms-up raise, 37 f (`7× WORLD CHAMPION / SIX TITLES WITH MERCEDES 2014–2020`) |
| 10.90–11.63 | 327–348 | Silver Era | 2024 Silverstone father embrace, 22 f (`104TH GRAND PRIX WIN / NINTH BRITISH GP VICTORY`, `945 DAYS BETWEEN WINS`) |
| 11.63–12.80 | 349–383 | **SIX TITLES. ONE TEAM.** | Silver Era chapter card at **2× speed**, 35 f: 2020 throw ghost; `SIX` f349, `2014` f352–353, `2015` f355–356, `TITLES.` f358–360, `2017` f362–363, `2018` f365–366, `2019` f369–370, `2020` f372–373; **`ONE TEAM.` 128 px at the top** f374–376; rule + `MERCEDES-AMG · SIX WORLD TITLES · 84 WINS` f377–378; hold |
| 12.80–13.97 | 384–418 | 02 / Silver Era | **2024 Silverstone podium champagne** `x24_spray`, 35 f (`SILVERSTONE · 07.07.2024 / 104TH GRAND PRIX WIN · NINTH BRITISH GP VICTORY`, `THE PODIUM`, `44`) |
| 13.97–14.67 | 419–439 | Silver Era | 2024 helmet + arms under Union Jack, double-exposed with 2014 trophy, 21 f (`SIXTEEN YEARS AFTER THE FIRST TITLE / STILL WINNING`, `2008 — 2024`) |
| 14.67–15.37 | 440–460 | Seven crowns | `CROWN 01 / 07 · 2008 · INTERLAGOS` — pit-lane embrace & raised arms, 21 f |
| 15.37–16.23 | 461–486 | Seven crowns | triptych `THREE CROWNS` (02/03/04): 2014 trophy lift | 2015 head bowed on helmet | 2017 garage high-five, 26 f |
| 16.23–17.03 | 487–510 | Seven crowns | `CROWN 05 / 07 · 2018 · SÃO PAULO` — hoisted on shoulders, arms shoot up, 24 f |
| 17.03–17.50 | 511–524 | Seven crowns | `CROWN 06 / 07 · 2019 · AUSTIN` — arms rise to full V on podium balcony, 14 f |
| 17.50–18.07 | 525–541 | **THE RECORD BOOK (cut off)** | OrbitList dial + archive picture, **17 of 70 frames**: `7× WORLD CHAMPION` f525–527 → `12 YEARS OF TITLES` f528–531 → `6 TITLES · ONE TEAM` f532–535 → `TITLES IN THREE DECADES` f536–539 → `MOST GRAND PRIX WINS` f540–541; cut off mid-spin by the first clap at 18.07 s (f542); no ded. SFX |
| 18.07–18.63 | 542–558 | Seven crowns | `CROWN 07 / 07 · 2020 · ISTANBUL` — wide arms-out throw → raised V, 17 f, glitch entry (`SEVENTH WORLD TITLE`) |
| 18.63–19.23 | 559–576 | Card | `THE RED CHAPTER` — `A NEW CHAPTER, IN RED / MARANELLO / BARCELONA / JUNE 2026` — lands on the 18.63 s drop |
| 19.23–19.80 | 577–593 | 03 / Red Chapter | 2025 Shanghai garage — sunglasses-and-scarf hand gesture ("the hand dab") (`SHANGHAI · 22.03.2025 / THE FERRARI YEARS BEGIN / 2025`, `A NEW TEAM`) |
| 19.80–21.07 | 594–631 | Red Chapter | **2025 Shanghai double-fist raise + hold**, 38 f (`FIRST WIN IN RED.`, `SPRINT WINNER / FIRST FOR FERRARI`) |
| 21.07–22.73 | 632–681 | Red Chapter | **"THROUGH GOES HAMILTON!"** 2022 British GP, Silverstone 03.07.2022, `x22_tgh`, 50 f (source 290.42 s, real time): Perez + Leclerc dice, Hamilton's Mercedes passes both; `THROUGH GOES` f654–657, `HAMILTON!` f659–662; tag `SILVERSTONE / 03.07.2022 / BRITISH GRAND PRIX`, `44` |
| 22.73–23.27 | 682–697 | Red Chapter | 2026 circuit aerial (`ROUND 07 / 66 LAPS / HOME OF THE SCUDERIA`) |
| 23.27–23.87 | 698–715 | Red Chapter | 2026 climb-out at the `HAMILTON` wall (`106 / GRAND PRIX WINS / BARCELONA · 14.06.2026 / FIRST FERRARI WIN / WIN #106`) |
| 23.87–24.37 | 716–730 | Red Chapter | 2026 crouched in red (`686 DAYS BETWEEN WINS / 106TH CAREER WIN / THE WEIGHT OF IT`) |
| 24.37–25.83 | 731–774 | Red Chapter | **2026 parc-fermé eruption**, 44 f (`FORZA FERRARI. / PARC FERMÉ / FIRST WIN TOGETHER / WIN #106`) |
| 25.83–26.40 | 775–791 | Red Chapter | 2026 podium arrival under count-up `100→106` (`106 GRAND PRIX WINS / BARCELONA / 14.06.2026 / FIRST FERRARI WIN`) |
| 26.40–27.43 | 792–822 | Red Chapter | **2026 champagne spray**, 31 f (`BARCELONA · 14.06.2026 / FIRST FERRARI WIN / WIN #106`, `44`) |
| 27.43–27.97 | 823–838 | Red Chapter | yellow-helmet onboard (`BARCELONA / 14.06.2026`, `STILL CHASING.`) |
| 27.97–28.53 | 839–855 | Outro card | `STILL CHASING.` — `SEVEN WORLD CHAMPIONSHIPS / AND COUNTING`, `106 GRAND PRIX WINS / BARCELONA 2026` |
| 28.53–30.33 | 856–909 | 04 / Outro | **three memories, 18 f each** (`MEMORY 01–03 / 03`): 2008 Interlagos tears → 2014 Abu Dhabi champagne smile → 2024 Silverstone helmet & Union Jack |
| 30.33–34.20 | 910–1025 | Final lockup | name f912 (30.40 s) → giant `SEVEN.` f946 (31.53 s) → rule + `7× WORLD CHAMPION · 106 WINS · 105 POLES · 209 PODIUMS` + title years + `STILL CHASING.` f980 (32.67 s) → 21-frame fade (near-solid 1023–1025). Backplate: one continuous, un-looped 116-frame walk along the red wall (`x26_wall`). Top-left `A LEWIS HAMILTON FILM / 2026` only |

---

## 3. The Record Book — 34 records, pictures, schedule

**Schedule:** `TRANS_W = [5, 4, 4] + [3]×8 + [2]×10 + [1]×13` → 34 windows, sum 70 frames. Cut plays `l = 0..16`
(frames 525–541). `SWITCH` for the played part: (0,0,3) (1,3,7) (2,7,11) (3,11,15) (4,15,18) … → the first four
spans are 3, 4, 4, 4 frames; record 5's span is l = 15–17 (3 f) and the cut ends after l = 16, so it plays 2 frames
(f540–541) — cut mid-span.
`BG_SPECS` format `(clip, idx0, zoom0, dx0, dy0, push)`.

| # | label | meta | picture clip (B&W engine) | idx0 | zoom0 | dx0 |
|---|---|---|---|---|---|---|
| 1 ● | 7× WORLD CHAMPION | 2008 — 2020 | x20_hold | 4 | 1.12 | 500 |
| 2 ● | 12 YEARS OF TITLES | 2008 — 2020 | x08_mem | 3 | 1.15 | 330 |
| 3 ● | 6 TITLES · ONE TEAM | MERCEDES | x20_raise | 4 | 1.27 | 390 |
| 4 ● | TITLES IN THREE DECADES | RECORD | x14_mem | 2 | 1.15 | 330 |
| 5 ● | MOST GRAND PRIX WINS | 106 | x26_spray | 8 | 1.34 | 40 |
| 6 | WINS IN A DEBUT SEASON | 4 · 2007 | 0192_08_young_face | 2 | 1.18 | 320 |
| 7 | MOST WINS · ONE TEAM | 84 · MERCEDES | 0297_20_brakelights | 3 | 1.22 | 340 |
| 8 | 9 WINS AT ONE GRAND PRIX | BRITISH GP | x24_flag | 3 | 1.24 | 320 |
| 9 | MOST WINS FROM POLE | 61 | 0664_26_onboard_helmet | 3 | 1.10 | 330 |
| 10 | MOST SEASONS WITH A WIN | 17 | 0350_20_helmet_dusk | 2 | 1.22 | 330 |
| 11 | 15 STRAIGHT WINNING SEASONS | 2007 — 2021 | 0315_14_night_track | 3 | 1.22 | 320 |
| 12 | 19 YEARS OF WINNING | 2007 — 2026 | 0647_26_aerial | 4 | 1.20 | 300 |
| 13 | MOST WINS · ONE ENGINE | 105 | 0332_24_silverstone_pan | 3 | 1.22 | 340 |
| 14 | WINS IN HIS 20s, 30s, 40s | FIRST EVER | x25_fists | 12 | 1.20 | 300 |
| 15 | WINS AT 31 CIRCUITS | RECORD | 0402_14_smoke | 4 | 1.22 | 320 |
| 16 | WINS AT 32 GRANDS PRIX | RECORD | x26_podium | 7 | 1.22 | 300 (dy −6) |
| 17 | MOST POLE POSITIONS | 105 | 0821_26_onboard_helmet_b | 4 | 1.22 | 380 |
| 18 | MOST POLES IN A DEBUT SEASON | 6 · 2007 | 0052_08_mclaren_front | 2 | 1.20 | 320 |
| 19 | POLES AT 30 GRANDS PRIX | RECORD | 0384_24_crowd_pan | 4 | 1.20 | 300 |
| 20 | 17 SEASONS WITH A POLE | RECORD | 0157_08_mclaren_side | 3 | 1.20 | 330 |
| 21 | 15 STRAIGHT SEASONS ON POLE | 2007 — 2021 | 0454_18_on_shoulders | 4 | 1.20 | 330 |
| 22 | MOST CAREER POINTS | 5,301.5 | x26_parc | 20 | 1.24 | 300 |
| 23 | 20 STRAIGHT SEASONS SCORING | 2007 — 2026 | 0175_08_onboard_b | 3 | 1.18 | 330 |
| 24 | 48 STRAIGHT POINTS FINISHES | RECORD | 0577_25_garage_hug | 4 | 1.22 | 330 |
| 25 | MOST PODIUM FINISHES | 209 | 0769_26_podium_trophy | 3 | 1.20 | 340 |
| 26 | PODIUMS IN A DEBUT SEASON | 12 · 2007 | 0105_08_pit_hug_a | 3 | 1.20 | 300 |
| 27 | MOST PODIUMS · ONE TEAM | 153 · MERCEDES | x19_arms | 10 | 1.26 | 330 |
| 28 | MOST CONSECUTIVE RACE STARTS | 265 | 0315_14_night_onboard | 4 | 1.20 | 330 |
| 29 | MOST FRONT ROW STARTS | 179 | x24_hug | 6 | 1.22 | 300 |
| 30 | MOST RACES LED | 196 | x26_climb | 6 | 1.22 | 340 |
| 31 | MOST LAPS LED | 5,530 | 0367_18_on_car | 4 | 1.20 | 330 |
| 32 | FASTEST LAP IN 19 SEASONS | RECORD | 0140_08_pit_hug_b | 3 | 1.22 | 320 |
| 33 | 3 GRAND SLAMS IN A SEASON | 2017 | x25_wave | 12 | 1.18 | 330 |
| 34 | 19 SEASONS WITH A PODIUM | RECORD | 0717_26_crouch | 6 | 1.24 | 330 |

● = played in the cut (records 1–5). All 34 records are from Wikipedia's *List of career achievements by Lewis
Hamilton* (Records tables, snapshot 22 Dec 2026; CC BY-SA 4.0; facts condensed/re-typeset). All photos/pictures are
illustrative archive moments (the exact day for the milestone moments; a related moment from the right era otherwise).

**Colour orbit (red-type variant, frames 525–541 only)** — `ORBIT_COLOUR_SPECS`, `SAT_BOOST = 1.20`, records 1–5:

| # | clip | idx0 | zoom0 | dx0 | why it reads colour |
|---|---|---|---|---|---|
| 1 | x20_hold | 4 | 1.12 | 500 | 2020 face close-up, teal/blue background (chroma 37→32) |
| 2 | x08_mem | 3 | 1.15 | 330 | 2008 tears, white/red McLaren suit, warm skin (46→38) |
| 3 | **0350_20_helmet_dusk** | 4 | 1.24 | 330 | 2020 dusk PETRONAS helmet: purple/gold visor, red/orange (28); replaces the near-grey `x20_raise` |
| 4 | x14_mem | 2 | 1.15 | 330 | 2014 Abu Dhabi champagne smile, red jacket (41→37) |
| 5 | x26_spray | 8 | 1.34 | 40 | 2026 Ferrari red champagne (108 / 99) |

---

## 4. Audio record

**Instrumental:** `out/archive_cut_audio_clean.wav` — supplied *Les* instrumental edit, 103 BPM, 34.2 s, 48 kHz
stereo PCM; untouched speed/pitch.

**SFX layer** (`audio/bwfx_sfx.wav`, 8 active regions): title boom + air; two gentle whooshes (first shots);
reverse swell + soft impact into `SILVER ERA` (7.02 s); one long build through the crowns (16.75 → 18.61 s, impact
18.655 s + air on `THE RED CHAPTER`); swell + soft boom into `STILL CHASING.` (27.99 s); three low accents on the
final lockup (30.40, 31.53, 32.67 s). No spin sound in the orbit; no per-cut whooshes; no ticking.

**Commentary drops** (`work/bwfx/make_commentary.py` → `audio/voice/{tgh,seven}_{line,room}.wav`; placed in
`bw_fx.COMMENTARY`):

| layer | dry pick | dry edit | room filter / level | placement (start, fade-in end, fade-out start, fade-out end) |
|---|---|---|---|---|
| `tgh_room.wav` | Crofty "Through goes Hamilton!", 2022 British GP, source 295.34–297.25 s (1.91 s) | 100 Hz HP; 35 ms in, +0.30 s tail with 150 ms fade-out; peak 0.63 | HP 280 Hz 2nd order + LP 3.2 kHz 4th order; RMS 0.120; tanh ceiling 0.52 | **21.35 s**, 21.80, 22.93, 24.05 (moved +0.35 s in the sync pass) |
| `seven_room.wav` | "Lewis Hamilton" 16.92–17.94 s + 60 ms + "seven-time champion of the world" 20.75–23.71 s, 2020 Turkish GP | atempo 1.13 pitch-preserved; peak 0.76 | same filter; RMS 0.132; tanh ceiling 0.55 | **30.574 s**, 31.08, 33.25, 34.20 ("seven-time" at 31.53 s = frame 946) |

**Mix / master:** `instrumental + 0.80·sfx + commentary`; `USE_VOICE = False` (no ducking, no in-front voice).
Raw: −13.6 LUFS / −1.6 dBTP; gain −0.4 dB → PCM −14.0 LUFS / −2.0 dBTP; delivered AAC −14.0 LUFS / LRA 5.6 /
−1.8 dBTP. Decoded MD5 `95b45d7c3cad5d0b87094502f8d89792`. Sync: 0 samples lag (decoded vs WAV, 3 s windows at
5/17/26 s); A/V offset 0.0 ms. Song RMS windows through both drops continuous (no dips). Voice layer spectrum:
40–180 Hz −52.8 dBFS; 280–3000 Hz −19.5 dBFS; 5–12 kHz −52.6 dBFS. Largest sample step 0.24; sample peak 0.81.

Rejected audio iterations: in-front voice + ducking (`DUCK_DB = −12.5`), echo/reverb on the room layer, initial
placement of TGH at 21.00 s (led picture by ~0.8 s), optional narration path (`USE_VOICE`), 1.2×-pitched song.

---

## 5. How the cut evolved (note → change)

1. "Back to the original B&W archive edit, more impressive, effects not just cuts, add tags, remove the paper-cut layer." → FX engine, block table, HUD tags, paper layer removed.
2. "Calmer, sparser SFX; full celebration gestures; three memories + one continuous lockup backplate." → fewer SFX, longer clips via `tools/ext_clips.py`, outro rebuilt.
3. "Fit the OrbitList records dial" → Rare-UI-OrbitList-style dial in Skia (34 records).
4. "Strip the technical self-labels." → no `B&W FX CUT`, `ARCHIVE CUT`, `34.2 SEC`, `CAREER WIN #105`.
5. "Go on Wikipedia and get those; add a shit ton; only positive real records; dial left, picture right." → 34 verified records + per-record archive clip.
6. "Non-linear accelerating spin, cut off mid-spin (no landing); no spin sound." → `TRANS_W`, `orbit_r`, build swell only.
7. "Move the 2.3 s record book to 17.5 s; there shouldn't be two." → one record book only; old bar-6 slot freed.
8. "The orbit is too long; let it get cut by the quad clap at 18 s; add back the stuff after the orbit (hand dab)." → orbit plays 17 f (525–541); CROWN 07 (542–558), RED CHAPTER card (559–576), garage 577–593, fists 594–631 restored.
9. "Six Titles card twice as fast; ONE TEAM. at the top and bigger." → 35 f card, `ONE TEAM.` 128 px top; freed half-bar = 2024 Silverstone champagne `x24_spray` (384–418).
10. "Instead of the clip at 0:22 add the through-goes-Hamilton pass (1–2 s)." → `x22_tgh`, 50 f at 632–681; kinetic `THROUGH GOES` / `HAMILTON!`.
11. "Separate render with all main fonts Ferrari red." → `seven_bw_fx_red_fonts.mp4` (`--red-fonts`, `#FF2800`).
12. "Add 'through goes Hamilton' commentary there; when 7 hits, add 'Lewis Hamilton becomes 7-time champion of the world'; background, not front; remove echo; room low-pass/high-pass; fade in/out." → two room-filtered background drops; no ducking; re-mux both masters.
13. "+0.3 s TGH tail; fade out." → 1.91 s pick, ring-out.
14. "Sync fix: call leads picture." → TGH layer +0.35 s (21.35 s); audio only.
15. "Experiment: colour only the orbit clips in the B&W cut." → exp1 (B&W master + colour orbit via `color_fx.render_frame`) → found near-grey record 3 (`x20_raise`).
16. "Red font back; black letterbox border with red on top." → exp2 (red-type master + colour orbit; record 3 → `0350_20_helmet_dusk`, SAT 1.20) — but stale chunk c2 made 542–593 lag 17 f → B&W orbit replay.
17. "The ending few parts of the Orbit record catalog are still B&W … go through it properly; 720p previews only." → found the 17-frame shift; rebuilt preview from the red master + fresh orbit render; verified shift 0 / chroma; approved.
18. "Yuh render it." → single-pass 1080p master `seven_bw_fx_red_orbit_color.mp4` + assets + docs.

---

## 6. Failure log (the lessons in the order they bit)

1. **Stale chunk replay (exp2).** `work/redfx/chunks/c2.mp4` (05:23) predated a timeline change; `c2_orbcol.mp4`
   replaced only frames 525–541 (local 111–127) but the rest of the old chunk still held the old timeline from frame
   542. Result: colour orbit 525–541 → **B&W orbit replay 542–558** → CROWN 07 559–575 → RED CHAPTER card 576–593 →
   resync at 594. Detected by thumbnail comparison: frames 542–593 best-matched `red_master[n−17]` (diff 0.7–0.9).
   Fix: preview built from the approved master + fresh orbit frames only; master rendered from the engine.
2. **Same bug in exp1 (B&W + colour orbit):** frames 542–593 matched `bw_master[n−17]` (RED CHAPTER card right
   after the orbit, CROWN 07 skipped, then resync at 594).
3. **Near-grey "colour" clip (exp1/exp2 design).** `x20_raise` 2020 wide (black polo, grey building) had picture
   chroma 12.3–13.3 / colourfulness ~15 while B&W frames measured ~3; it looked B&W inside the colour orbit.
   Measured candidates with `cf.active(...)`, chose `0350_20_helmet_dusk`, added `SAT_BOOST = 1.20`.
4. **`bw_fx.TOTAL` is 34.** A master builder imported `bf.TOTAL` → rendered 34 frames (1.13 s, 4.2 MB) and
   "succeeded". Fixed by explicit `TOTAL = 1026`. Assert frame count and duration before muxing.
5. **`record_book_tags(c, r, tilt)` has no `alpha` kwarg** → `TypeError` on the first probe. Check signature.
6. **1080p previews** (exp1, exp2 at 1080p) annoyed the reviewer: "when you are previewing, only give me a 720p
   one so that later we can properly do it."
7. **Diagnosis too narrow:** measured only 525–541 and reported "all colour" while 542–558 was a B&W replay.
   When the reviewer repeats a complaint, widen the audit.
8. **Process kill:** a long `for … sleep` polling loop got interrupted by the tool timeout and killed the render
   process group (even a `nohup … &` child). Relaunch with `setsid` (own session) and short checks.
9. **VLC "codec not supported":** local VLC 3.0.24 lacked `vlc-plugin-ffmpeg` (Arch split packages) — failed on all
   H.264 files including approved masters. Fixed by installing the plugin (83 KiB); file codec never changed.
10. **Commentary leading picture:** TGH call placed at 21.00 s while the pass happens ~22.3–22.5 s; moved +0.35 s.
11. **`MP4` concat with mixed params / chunk drift risk:** chunks must share codec params; after a timeline edit all
    chunks after the edit are stale. Prefer single-pass masters.
12. **Archive HUD artefacts in source footage:** contextual source tags `945 DAYS` / `686 DAYS` remained inside
    the footage; documented as known limits (not engine labels).

---

## 7. Key commands used (paths relative to the project root)

```bash
# --- engine ---------------------------------------------------------------
export FONTCONFIG_FILE=/dev/null
.venv/bin/python bw_fx.py --preview                    # 960x540 light preview (no audio)
.venv/bin/python bw_fx.py --sheet "520,524,525,527,531,533,537,540,541,542,548,558,559,576"
.venv/bin/python bw_fx.py --chunk work/redfx/chunks/c2.mp4 --start 414 --stop 594 --crf 20 --preset slow --red-fonts

# --- full red-type master (chunked, historical) ----------------------------
work/bwfx/rebuild_red_v10.sh     # five red chunks -> concat -> CRF23 -> mux audio -> assets
# --- colour master ---------------------------------------------------------
work/bwfx/rebuild_color_v16.sh   # five colour chunks -> concat -> CRF23 -> mux -> assets

# --- red type + colour orbit: 720p preview (from the approved red master) ---
.venv/bin/python work/bwfx/make_orbit_color_test.py         # (BROKEN old) exp1 - kept in work/bwfx/old/
.venv/bin/python work/bwfx/make_red_orbit_color_preview.py  # -> out/seven_bw_fx_red_orbit_color_preview_720p.mp4

# --- red type + colour orbit: 1080p master (single pass from the engine) ----
.venv/bin/python work/bwfx/render_red_orbit_color_master.py        # -> out/seven_bw_fx_red_orbit_color.mp4
.venv/bin/python work/bwfx/make_assets_red_orbit_color.py out/seven_bw_fx_red_orbit_color.mp4
.venv/bin/python work/bwfx/audit_red_orbit_master.py out/seven_bw_fx_red_orbit_color.mp4
.venv/bin/python ~/.agents/skills/cinetic-studio/scripts/review.py out/seven_bw_fx_red_orbit_color.mp4 \
    --out work/bwfx/review_redorbitmaster --fps 30 --size 1920x1080 --seconds 34.2 --web --auto --max-peak -1

# --- audio-only pass --------------------------------------------------------
.venv/bin/python work/bwfx/make_commentary.py
.venv/bin/python -c "import bw_fx; print(bw_fx.build_audio(bw_fx.WORK / 'audio_mix.wav'))"
ffmpeg -y -i work/bwfx/final_only.mp4  -i work/bwfx/audio_mix.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 320k -ar 48000 -ac 2 -movflags +faststart -shortest out/seven_bw_fx_cut.mp4
ffmpeg -y -i work/redfx/final_only.mp4 -i work/bwfx/audio_mix.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 320k -ar 48000 -ac 2 -movflags +faststart -shortest out/seven_bw_fx_red_fonts.mp4

# --- this skill's generic tools (from video/bw-swap-editing/) --------------
python scripts/verify_master.py out/seven_bw_fx_red_orbit_color.mp4 --frames 1026 --seconds 34.2 --size 1920x1080 \
    --audio-md5 95b45d7c3cad5d0b87094502f8d89792 --lufs -14.0 --lra 5.6 --tp -1.8
python scripts/audit_swap.py out/seven_bw_fx_red_orbit_color.mp4 out/seven_bw_fx_red_fonts.mp4 \
    --changed 525-541 --chroma 518-546
python scripts/make_assets.py out/seven_bw_fx_red_orbit_color.mp4 \
    --poster out/seven_bw_red_orbit_color_poster.jpg --contact out/seven_bw_red_orbit_color_contact_sheet.jpg \
    --add-frames 527,533,537,540 --add-label "ORBIT (colour)"
```

(Old broken experiment files, kept out of `out/`:
`work/bwfx/old/seven_bw_fx_orbit_color_test_STALE_CHUNKS_BROKEN_SYNC.mp4`,
`work/bwfx/old/seven_bw_fx_red_orbit_color_test_STALE_CHUNKS_BROKEN_SYNC.mp4`, plus the two old builder scripts
with `STALE_CHUNKS_BROKEN` in their names.)

---

## 8. Numbers to recognise

| quantity | value |
|---|---|
| frame count / duration | 1026 frames / 34.200 s |
| canvas / active band | 1920×1080; bars 138 px; active 804 px (2.388:1) |
| blocks | 42 (f0 0 → f1025) |
| beat grid | beat = 0.048 + n·0.5821 s; bar = 70 f |
| audio MD5 | `95b45d7c3cad5d0b87094502f8d89792` |
| loudness | −14.0 LUFS, LRA 5.6, −1.8 dBTP (AAC) |
| PTS cadence | 1026 packets, worst |Δ−1/30| = 0.001 ms |
| shift-0 diff (independent encodes of same frames) | mean ≈ 0.9–1.2 / 255, max ≤ 1.5 |
| 720p preview vs 1080p master | mean 0.87, max 1.19 |
| B&W neighbours picture chroma | 0.5–3.7 (red type/particles only) |
| colour orbit picture chroma | 27.2–107.8 (min record 3 = 27.2) |
| bar spread (plain rows) | 0.46–1.3 |
| B&W master | 108,205,401 B · ~25.0 Mb/s |
| red-type master | 145,898,663 B · ~33.8 Mb/s |
| colour master | 111,363,430 B · ~25.7 Mb/s |
| red+colour-orbit master | 117,711,568 B · ~27.2 Mb/s |
| 720p orbit preview | 71,917,511 B · ~16.5 Mb/s |
| reference render time | ~0.37 s/frame single pass → ~6.5 min at 1080p; 720p preview ~95 s |
