# Engine components — how the machine is built and used

A small, reusable renderer for this style: Python + `numpy` + OpenCV for pixels, `skia-python` (or any 2D vector
canvas with alpha) for type and graphics, `soundfile`/`scipy` for audio, `ffmpeg` for encoding. No browser, no
node, no GPU. A 1,000-frame 1080p master renders in ~5–10 minutes in one process at ~1 GB RSS when the clip cache
is capped.

This file describes the architecture with neutral names so you can build it in a new project or extend an existing
engine. The worked example's concrete files, clip names, records and numbers are in
[case-study-seven.md](case-study-seven.md).

Dependencies: Python 3.11+, `numpy`, `opencv-python`, `skia-python`, `pillow`, `scipy`, `soundfile`, plus small
text/film helpers (font loading/text metrics, vignette map, weave, grain bank) from the Cinetic Studio helper
modules (`film.py`, `remake.py`) or your own. Run with `FONTCONFIG_FILE=/dev/null` to silence fontconfig noise.

---

## 1. Suggested project layout

```
project/
  edit_bw.py               B&W engine: blocks, tags, finish, audio, CLI
  edit_colour.py           parallel colour engine (same blocks/tags, colour grade/finish)
  tools/extract_clips.py   extract named clips from credited source videos -> work/clips_extra/
  work/remake/clips/       base archive clips
  work/clips_extra/        longer / re-timed clips (engine searches both dirs)
  work/edit/               audio_mix.wav, audio_info.json, chunks/, review reports, stills, strips
  work/colour/             colour chunks / final_only.mp4
  work/ink/                accent-ink chunks / final_only.mp4
  audio/voice/             dry commentary picks and band-passed *_room.wav
  out/                     delivered masters, previews, posters, contact sheets, credits.md
  README.md                cut description, verification, rebuild commands
```

Only final deliverables live in `out/`. Intermediates live under `work/`. Superseded or broken files are moved to
`work/.../old/` with a self-describing name (`*_STALE_CHUNKS_BROKEN_SYNC.mp4`). A reviewer opening `out/` must never
be able to pick a broken file by accident.

---

## 2. Constants and geometry (house defaults)

```python
W, H, FPS = 1920, 1080, 30
BAR = 138                  # top/bottom letterbox bars -> active picture 804 px = 2.388:1
AH = H - 2 * BAR           # 804
TOTAL = 1026               # frames = round(duration * FPS); pass explicitly, don't read a mutable module global
DUR = TOTAL / FPS
WHITE = 255.0
BLACK = 4.0                # bars are 4, not 0, so grain/vignette/halation live in them like film
```

**Global-name trap (real bug class):** never let a module-level `TOTAL` (or `FPS`, `W`, `H`) be reassigned later in
the file to mean something else (a list length, a record count, a panel count). A master script that imported the
film length and got 34 rendered a 34-frame "master" and succeeded. Use explicit project constants or `sum(b["n"]
for b in BLOCKS)`.

---

## 3. Block registry and timeline invariants

```python
BLOCKS = []

def block(f0, n, full=False, chrome_name="", dim=None, fade_out=0, grain=1.0, bloom=1.0):
    def deco(fn):
        BLOCKS.append(dict(f0=f0, n=n, fn=fn, full=full, chapter=chrome_name,
                           dim=dim, fade_out=fade_out, grain=grain, bloom=bloom))
        return fn
    return deco

BLOCKS.sort(key=lambda b: b["f0"])      # source order != timeline order if blocks were added later

def block_for(f):
    for b in BLOCKS:
        if b["f0"] <= f < b["f0"] + b["n"]:
            return b
    return BLOCKS[-1]
```

| field | meaning |
|---|---|
| `f0, n` | first global frame and length; the block function receives `(f, l, n)` with `l = f - f0` |
| `full` | `True` → function returns the full-frame plate (title cards, full-frame interludes, lockup). `False` → returns the active band; the engine places it at `[BAR:H-BAR]` and optionally dims it |
| `chapter` | when not `full`, draw bar chrome with this right-hand chapter label |
| `dim` | whole-frame gradient darkening after placement, e.g. `("bl", 0.58, 0.36)` = bottom + left; implement `"b","t","l","r","bl","br","tl","tb","tr","tbr","all"` |
| `fade_out` | last N frames of the block fade with `(0.5(1+cos(πu)))^1.2` |
| `grain`, `bloom` | per-block multipliers for the finish pass |

**Invariants — assert every run:**

```python
assert BLOCKS[0]["f0"] == 0
for a, b in zip(BLOCKS, BLOCKS[1:]):
    assert a["f0"] + a["n"] == b["f0"], (a["fn"].__name__, b["fn"].__name__)
assert BLOCKS[-1]["f0"] + BLOCKS[-1]["n"] == TOTAL
```

A block function returns `(img, tags_fn)`:

```python
@block(384, 35, chrome_name="02 / ERA TWO", dim=("bl", 0.58, 0.32))
def b_champagne(f, l, n):
    img = active("spray-clip", l, 1.50 - 0.06 * esmooth(l / (n - 1)), dx=6 - 12 * l / n)
    if l <= 1:
        img = glitch(img, f, seed=44, strength=30, bands=4)
    img = add_streak(img, 600 + 18 * l, 360, length=820, sigma=4.2, amp=70 * eo(l / 3), tilt=0.02)
    img = scrim_left(img, 0.55, 660, 900, 760, 380)
    img = np.clip(img, 0, 255)

    def tags(c):
        particles(c, f, 26, seed=21, alpha=0.40)
        bracket(c, l, 960, 540, 1240, 660, st=0, dur=4, label="THE PODIUM")
        hud(c, l, "PLACE · DATE", "HEADLINE / SUBLINE", idx=None, st=1, align="left")
        big(c, "44", W - 104, 268, 112, l, st=2, dur=5, align="right", alpha=0.84 * P(l, 2, 5))

    return img, tags
```

---

## 4. The frame pipeline (`render_frame`)

```python
def render_frame(f, return_img=False):
    b = block_for(f)
    l = f - b["f0"]
    img, tag_fn = b["fn"](f, l, b["n"])                # 1. picture (band or full plate) + tag callback
    if b["full"]:
        full = np.asarray(img, np.float32).copy()
    else:
        full = np.full((H, W), BLACK, np.float32)
        full[BAR:H - BAR] = img                          # 2. place the active band
        apply_dim(full, b["dim"])                        # 3. gradient dim toward the copy side
    surf = sk.Surface(W, H); c = surf.getCanvas(); c.clear(0)
    if not b["full"] and b["chapter"]:
        chrome(c, b["chapter"])                          # 4a. bar chrome (HUD)
    tag_fn(c)                                            # 4b. per-block type / graphics
    arr = surf.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
    alpha = arr[..., 3].astype(np.float32) / 255.0       # 5. alpha-only: everything drawn white
    if alpha.any():
        sh = np.zeros_like(alpha); sh[4:, 3:] = alpha[:-4, :-3]
        sh = cv2.GaussianBlur(sh, (0, 0), 3.2) * 0.62    # 6. drop shadow (offset +4,+3, sigma 3.2, 0.62)
        full *= (1.0 - np.clip(sh, 0, 0.85))
        full = full * (1.0 - alpha) + 255.0 * alpha      # 7. composite white ink
    fade = 1.0                                           # 8. optional block fade-out
    if b["fade_out"]:
        f0 = b["n"] - 1 - b["fade_out"]
        if l >= f0:
            u = min(1.0, (l - f0 + 1) / (b["n"] - 1 - f0 + 1))
            fade = 0.5 * (1 + math.cos(math.pi * u)) ** 1.2
    out = finish(full, f, grain=b["grain"], bloom=b["bloom"], fade=fade)   # 9. film finish
    return np.clip(out + 0.5, 0, 255).astype(np.uint8) if not return_img else out
```

Key idea: **the tag canvas is alpha-only.** Type, rules, brackets and particles are drawn "white" on a transparent
full-frame surface; the engine uses alpha (and its shadow) to composite whatever the look's ink is — white for the
B&W master, an accent colour for the ink variant. Geometry is therefore identical across all variants for free.

---

## 5. Clip bank and grading

### B&W engine

```python
CLIP_DIRS = [ROOT / "work/remake/clips", ROOT / "work/clips_extra"]

@functools.lru_cache(maxsize=3)                    # only 3 decoded clips in RAM at once
def clip(name):
    for d in CLIP_DIRS:
        p = d / f"{name}.mp4"
        if p.exists():
            cap = cv2.VideoCapture(str(p)); frs = []
            while True:
                ok, fr = cap.read()
                if not ok: break
                b, g, r = (fr[..., i].astype(np.float32) for i in range(3))
                frs.append((0.26 * r + 0.58 * g + 0.16 * b).astype(np.uint8))   # red-weighted luma
            cap.release()
            if not frs: raise RuntimeError(f"empty clip {p}")
            return np.stack(frs)
    raise FileNotFoundError(name)

def C(name, idx): return int(max(0, min(len(clip(name)) - 1, idx)))
```

Working B&W grade — silver-gelatin contrast:

```python
def grade_bw(gray_u8):
    x = gray_u8.astype(np.float32) / 255.0
    x = np.clip((x - 0.032) / (0.952 - 0.032), 0, 1)
    x = np.power(x, 1 / 1.045)
    s = x * x * (3 - 2 * x)
    out = (0.70 * s + 0.30 * x) * 255.0
    blur = cv2.GaussianBlur(out, (0, 0), 1.1)
    out = out + 0.42 * (out - blur)                 # clarity
    out = np.where(out > 226, 226 + (out - 226) * 0.56, out)   # highlight shoulder
    return out.astype(np.float32)

def warp(img, zoom=1.0, dx=0.0, dy=0.0, angle=0.0):
    h, w = img.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2.0, h / 2.0), angle, zoom)
    M[0, 2] += dx; M[1, 2] += dy
    return cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def active(name, idx, zoom=1.02, dx=0.0, dy=0.0, angle=0.0):      # active band, graded + warped
    return warp(grade_bw(clip(name)[C(name, idx)][BAR:H - BAR]), zoom, dx, dy, angle)

def full_look(name, idx, zoom=1.0, dx=0.0, dy=0.0, angle=0.0):    # whole frame, graded + warped
    g = grade_bw(clip(name)[C(name, idx)])
    return warp(g, zoom, dx, dy, angle) if (zoom != 1.0 or dx or dy or angle) else g
```

Conventions: `idx` is the clip frame (0-based; clamp it). Speed ramps vary `zoom` with `esmooth(l/(n-1))`; a slow
push uses `z0 + push*l`. Negative `dx` centres a subject that sits right in the source.

### Colour engine

```python
CAP_LIMIT = 3                       # open decoders kept alive (LRU, sequential reads; no whole-clip caches)
HALF_CLIPS = set()                  # names of huge backplate clips decoded at half-res to save RAM
# clip(name)[idx] -> RGB uint8 (H, W, 3)

def grade_colour(rgb_u8):
    x = rgb_u8.astype(np.float32) / 255.0
    lum = 0.2126*x[...,0] + 0.7152*x[...,1] + 0.0722*x[...,2]
    lc = np.power(np.clip((lum - 0.022) / (0.972 - 0.022), 0, 1), 0.96)
    lt = 0.56 * (lc*lc*(3.0 - 2.0*lc)) + 0.44 * lc
    out = np.clip(x * ((lt + 0.004) / (lum + 0.004))[..., None], 0, 1.35)
    lum2 = 0.2126*out[...,0] + 0.7152*out[...,1] + 0.0722*out[...,2]
    out = lum2[..., None] + (out - lum2[..., None]) * 1.24            # saturation lift
    hi = np.clip((lum2 - 0.52) / 0.48, 0, 1); sh = np.clip((0.42 - lum2) / 0.42, 0, 1)
    out[..., 0] += 0.030 * hi - 0.010 * sh
    out[..., 1] += 0.008 * hi + 0.004 * sh
    out[..., 2] += -0.024 * hi + 0.026 * sh
    out = np.clip(out, 0, 1) * 255.0
    out = out + 0.30 * (out - cv2.GaussianBlur(out, (0, 0), 1.1))     # clarity
    out = np.where(out > 232.0, 232.0 + (out - 232.0) * 0.56, out)    # shoulder
    return np.clip(out, 0, 255).astype(np.float32)
```

The colour engine keeps the **same function names and signatures** (`active`, `full_look`, `echo`, `add_streak`,
`hud`, `big`, …) so block functions mirror the B&W engine one-to-one. `render_frame(f)` is the colour twin of the
B&W `render_frame(f)` and composites white type. A warm tint constant (e.g. `(1.0, 0.965, 0.905)`) warms streaks
and sweeps in colour.

**Sync contract between engines:** identical `BLOCKS` order and `(f0, n)`; identical copy; identical chrome;
identical timing functions. Check with `[b["f0"] for b in BLOCKS]` equality and by rendering the same held frame in
both and comparing geometry.

---

## 6. FX primitives (B&W; colour twins identical up to clipping)

| function | signature | behaviour |
|---|---|---|
| `eo(x, p=4)` | ease-out | `1-(1-x)^p`, clamped |
| `esmooth(x)` | smoothstep | `x²(3-2x)`, clamped |
| `screen(a,b,op=1)` | screen blend | `255-(255-a)(255-b·op)/255` |
| `echo(img, offs)` | ghost trail | screen warped copies at `(dx, dy, opacity)`, e.g. `[(24,0,0.18),(-18,0,0.12)]` |
| `zoom_blur(img, strength=0.06, steps=5)` | radial smear | average of 5 zooms `1 → 1+strength` |
| `motion_blur(img, dx, dy, steps=5)` | linear smear | average of 5 translations |
| `add_streak(img, x, y, length=650, sigma=4.5, amp=110, tilt=0, core=0.35)` | anamorphic flare | gaussian line + wide glow added |
| `add_sweep(img, pos, ang=18, width=120, amp=70, core=0.3)` | diagonal light band | gaussian band + core |
| `glitch(img, f, seed=1, strength=36, bands=5, scan=0.14, noise=True)` | datamosh/VHS tear | 5 displaced horizontal bands, occasional 2-px bright line, every 3rd row darkened, noise blocks; seeded by `seed*9973 + f*131` |
| `vhs_tear(img, y, height, amp, f)` | sine tear band | row displacements + bright top line |
| `flash(img, amt)` | add brightness | `clip(img+amt)` |
| `scrim_left(img, strength=0.5, y0=660, y1=900, x0=760, x1=400)` | lower-left scrim | smooth ramp behind lower-left titles (works on band or full frame) |
| `apply_dim(full, spec)` | whole-frame gradient dim | linear gradients from edges + combinations |
| `act_ramp(f, l, n, a=1.06, b=1.14, dx=0, dy=0)` | zoom helper | zoom from `a` to `b` by `esmooth(l/(n-1))` |

Typical entry recipe for a new shot: `glitch` on `l <= 1` → `add_streak` decaying with `eo(l/3)` → `scrim_left` if
a lower-left HUD sits over a bright area → `np.clip(img, 0, 255)`.

`particles(c, f, n=34, seed=0, alpha=0.55, y0=BAR+10, y1=H-BAR-10, drift=1.0)` draws seeded drifting/twinkling
dots on the tag canvas (positions driven by `f`). `ticker(c, text, y, l, f, size=28, speed=2.4, alpha=0.8)` is a
slow scrolling micro-text line for full cards.

---

## 7. Type canvas and helper functions

All positions are in **full-frame coordinates**. Pick two families: a heavy condensed display face (e.g. Anton)
and a condensed grotesque in two weights (e.g. Barlow Condensed Black / SemiBold). Measure with `text_w(family,
text, size, tracking)`; draw with a thin wrapper over your text painter (`draw_text(canvas, family, text, x, y,
size, colour=white, tracking=…, angle=…, alpha=…, align=…, scale=…)`).

```python
def T(c, fam, s, x, y, size, align="left", tracking=0.0, alpha=1.0, angle=0.0, scale=1.0):
    if alpha <= 0.001 or size <= 0.1: return
    draw_text(c, fam, s, x, y, size, WHITE, tracking=tracking, angle=angle,
              alpha=min(1.0, alpha), align=align, scale=scale)

def R(c, x0, y0, x1, y1, alpha=1.0):        # filled rule / rectangle
    if alpha <= 0.002: return
    c.drawRect(Rect.MakeLTRB(float(x0), float(y0), float(x1), float(y1)), fill_paint(WHITE, min(1.0, alpha)))

def P(l, st, dur=5.0):                      # ease-out presence 0..1 starting at local frame st
    return 0.0 if l < st else eo((l - st + 1.0) / dur, 4)
```

Building blocks of the type system (adapt sizes to your canvas):

- `chrome(c, chapter, top_left="TITLE   /   A … FILM")` — top-left film line, top-right chapter label, bottom
  centred footer line, registration plus marks in the bars.
- `hud(c, l, title, sub, idx=None, st=1.0, align="left", x=104.0, y=896.0, size=60.0, subsize=34.0, dur=6.0)` —
  lower-third: growing rule, optional index, title (display face), subline (label face); slides in ~44 px from the
  side with `P(l, st, dur)`.
- `big(c, text, x, y, size, l, st=0, dur=4, align="left", fam="display", tracking=0, alpha=0.97, dx=0, dy=0,
  scale_from=1.12)` — kinetic display: scales 1.12 → 1.0, slides `dx`, alpha ramps `1.35×p`.
- `bracket(c, l, cx, cy, w, h, st=0, dur=5, pad=0, ln=42, th=3, alpha=0.9, label=None)` — four growing corner
  brackets around a rect + optional tiny label.
- `line_grow(c, l, st, x0, y0, x1, y1, dur=5, th=2, alpha=0.9)` — rule that draws on.
- `plus(c, x, y, s=9, alpha=0.65)` — registration cross.

Type rules of thumb: tracking ≈ 0.24–0.28 for small caps chrome, 0.12–0.16 for sublines/meta, 0.01–0.05 for
display. Alphas: display 0.96–0.98, titles 0.86–0.94, chrome 0.50–0.62, inactive rows ~0.34. Never outline or
italicise display type.

---

## 8. Film finish (`finish` and `finish_rgb`)

```python
def finish(full, f, *, grain=1.0, bloom=1.0, exposure=1.0, fade=1.0, scratches=True):
    out = full
    if bloom > 0.001:                                   # highlight bloom
        hi = np.clip((out - 188.0) / 67.0, 0, 1)
        hi_s = cv2.resize(hi, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        b1 = cv2.resize(cv2.GaussianBlur(hi_s, (0, 0), 2.2), (W, H), interpolation=cv2.INTER_LINEAR)
        b2 = cv2.resize(cv2.GaussianBlur(hi_s, (0, 0), 9.0), (W, H), interpolation=cv2.INTER_LINEAR)
        out = out + bloom * (15.0 * b1 + 30.0 * b2)
    out *= vignette_map(0.30)                           # corner falloff
    dx, dy, s = weave(f)                                # gate weave (sub-pixel drift + breathing)
    M = np.array([[s, 0, (1 - s) * W / 2 + dx * 0.9], [0, s, (1 - s) * H / 2 + dy * 0.9]], np.float32)
    out = cv2.warpAffine(out, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    fl = 1.0 + 0.016 * math.sin(f * 0.713 + 1.3) + 0.009 * math.sin(f * 1.931 + 0.2)
    rng = random.Random(191985 + f * 104729)            # per-frame deterministic randomness
    fl *= 1.0 + rng.uniform(-0.010, 0.010)
    out *= exposure * fl
    if grain > 0.001:                                   # two grain layers from a fixed bank
        layer = grain_bank[(f * 11 + 3) % N_BANK].astype(np.float32)
        layer = np.roll(layer, (rng.randrange(0, 25), rng.randrange(0, 25)), axis=(0, 1))
        amp = 6.9 * grain * (0.62 + 0.50 * (1.0 - np.clip(out / 255.0, 0, 1)))
        out = out + layer * amp
        out = out + grain_bank[(f * 5 + 13) % N_BANK] * (1.35 * grain)
    if scratches:                                       # rare thin vertical scratch + 0-3 dust specks
        ...
    if fade < 1.0: out *= fade
    return np.clip(out, 0, 255)
```

`finish_rgb(rgb, f, *, grain=1.0, bloom=1.0, exposure=1.0, fade=1.0)` is the same pass on an `(H,W,3)` RGB plate:
bloom per channel; vignette and weave as above; grain amplitude driven by the plate's mean luma and the **same
scalar grain layer added to all three channels** (shared monochrome grain, never per-channel RGB noise); dust and
scratch identical. This is why an accent-ink frame and a B&W frame look like the same film stock.

---

## 9. Accent-ink variant (`render_ink`)

```python
INK = (255.0, 40.0, 0.0)                 # example: Rosso Corsa #FF2800

def render_ink(f, return_img=False):
    b = block_for(f); l = f - b["f0"]
    img, tag_fn = b["fn"](f, l, b["n"])
    ...                                  # same plate placement / apply_dim as render_frame
    surf = sk.Surface(W, H); c = surf.getCanvas(); c.clear(0)
    if not b["full"] and b["chapter"]: chrome(c, b["chapter"])
    tag_fn(c)
    arr = surf.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
    alpha = arr[..., 3].astype(np.float32) / 255.0
    rgb = np.repeat(full[..., None], 3, axis=2)                  # grey plate -> RGB
    if alpha.any():
        sh = np.zeros_like(alpha); sh[4:, 3:] = alpha[:-4, :-3]
        sh = cv2.GaussianBlur(sh, (0, 0), 3.2) * 0.62
        rgb *= (1.0 - np.clip(sh, 0, 0.85))[..., None]           # shadow darkens RGB plate
        a3 = alpha[..., None]
        rgb = rgb * (1.0 - a3) + np.asarray(INK, np.float32)[None, None, :] * a3
    out = finish_rgb(rgb, f, grain=b["grain"], bloom=b["bloom"], exposure=1.0, fade=fade)
    return np.clip(out + 0.5, 0, 255).astype(np.uint8)
```

- Block functions are unchanged. Only differences: RGB plate, ink colour, `finish_rgb`.
- CLI: add a `--ink` flag that switches the frame renderer and the raw input pixel format (gray → rgb24).
- Expected side effects: bigger file than the B&W master (chroma costs bits); decoded glyph pixels near the ink
  value; plate pixels neutral. Check both.

---

## 10. Accelerating list / "orbit" component (generic pattern)

An "orbit" is a list of N items shown on a dial on one side of the frame with a moving archive picture on the
other, accelerating non-linearly across its windows until a cut interrupts it. Geometry numbers below are a
working default; the worked example's record text, clips and buttons are in [case-study-seven.md](case-study-seven.md).

**Data**

```python
ITEMS = [(label, meta), ...]                 # N display rows
BG = [(clip, idx0, zoom0, dx0, dy0, zoom_per_frame), ...]   # picture per item
N = len(ITEMS)
```

**Geometry defaults:** radial rows on a big circle whose centre is off-frame left (e.g. radius 620 px, pitch 50 px
= 2.17× a 23-px base row); pointer x ≈ 96; rows to x ≈ 800, meta to x ≈ 990; viewport y 310–770 with a tall
top/bottom fade mask; `LIMIT ≈ 2.9` pitches so at most 6 rows show and no row duplicates; active row slides right
≈ 86 px; ticks 7× (inactive) vs 13× (active) plus a half-step minor tick; pointer tilts against velocity (spring,
clamp ±18°); labels 42 px heavy condensed, meta 27.5 px semibold.

**Accelerating schedule (stateless in `l`):**

```python
TRANS_W = [5, 4, 4] + [3] * 8 + [2] * 10 + [1] * 13     # N window lengths, sum = full lap (70 f in the example)
S_START = [0]
for w in TRANS_W: S_START.append(S_START[-1] + w)
N_FRAMES = S_START[-1]

def orbit_window(l):                        # item window k containing local frame l
    k = 0
    for i, s in enumerate(S_START):
        if i < N and l >= s: k = i
    return k

def orbit_r(l):                             # dial position in item steps: k + j/w  (j = l - S_START[k], w = TRANS_W[k])
    k = orbit_window(l); j = l - S_START[k]; w = TRANS_W[k]
    return k + (j / float(w) if w > 1 else 0.0)

def record_at(l):                           # displayed item = rounded dial position, clamped
    return max(0, min(N - 1, int(math.floor(orbit_r(l) + 0.5))))

def _switches():                            # [(item, first_local_frame, end_local_frame), ...]
    prev = max(0, min(N - 1, int(math.floor(orbit_r(0) + 0.5)))); start = 0; out = []
    for l in range(1, N_FRAMES):
        k = max(0, min(N - 1, int(math.floor(orbit_r(l) + 0.5))))
        if k != prev: out.append((prev, start, l)); prev, start = k, l
    out.append((prev, start, N_FRAMES))
    return out
SWITCH = _switches()
```

Because windows shorten, the display switches every 3–5 frames at first and ends in single-frame flashes. In a cut
that plays only the first `K` frames of the lap (e.g. `K = 17`), records 1–5 play and the block simply ends on the
next block boundary: **truncation is a block-length choice, not a generator change** — keep the full schedule so
the longer version can return.

**Background per item (`bg_frame_bw` / `bg_frame_colour`):**

```python
def bg_frame_bw(k, j, dur):
    clipname, idx0, z0, dx0, dy0, push = BG[k]
    band = active(clipname, min(idx0 + j, len(clip(clipname)) - 1), z0 + push * j, dx0, dy0)   # always moving footage
    if j == 0 and dur >= 3:
        band = echo(band, [(24, 0, 0.18), (-18, 0, 0.12)])         # one-frame echo punch
    amp = 30.0 if dur >= 3 else (14.0 if dur == 2 else 6.0)        # lighter flash on short spans
    band = band + amp * math.exp(-j / 1.15)
    band = band * SCRIM_O[0, :, 0][None, :]                        # black behind the dial -> full image at x>=1280
    return np.clip(band, 0, 255).astype(np.float32)
```

```python
_xs = np.arange(W, dtype=np.float32)
_SC = np.clip((_xs - 760.0) / 520.0, 0, 1)       # 0 left of x=760, 1 right of x=1280
SC_O = _SC * _SC * (3 - 2 * _SC)
SCRIM_O = (0.04 + 0.96 * SC_O)[None, :, None]    # shape (1,W,1): works on (H,W) via [0,:,0] and (H,W,3)
```

**Colour block inside an ink-type cut (the swap recipe):**

```python
COLOUR_BG = [(clip, idx0, zoom0, dx0, dy0, push), ...]      # per item: choose saturated clips
SAT_BOOST = 1.20

def colour_band(k, j, dur):
    clipname, idx0, z0, dx0, dy0, push = COLOUR_BG[k]
    band = cf.active(clipname, min(idx0 + j, len(cf.clip(clipname)) - 1), z0 + push * j, dx0, dy0)
    if j == 0 and dur >= 3: band = cf.echo(band, [(24, 0, 0.18), (-18, 0, 0.12)])
    band = band + (30.0 if dur >= 3 else (14.0 if dur == 2 else 6.0)) * np.exp(-j / 1.15)
    band = np.clip(band * cf.SCRIM_O, 0, 255).astype(np.float32)
    lum = band.mean(axis=2, keepdims=True)                   # saturation lift around mean luma
    return np.clip(lum + (band - lum) * SAT_BOOST, 0, 255).astype(np.float32)

def orbit_frame_colour(f, f0):
    l = f - f0
    k = cf.record_at(l); st, en = next((a, b) for kk, a, b in cf.SWITCH if a <= l < b)
    band = colour_band(k, l - st, en - st)
    rgb = np.zeros((H, W, 3), np.float32)                    # LETTERBOX BARS STAY BLACK
    rgb[BAR:H - BAR] = band
    surf = sk.Surface(W, H); c = surf.getCanvas(); c.clear(0)
    draw_orbit_tags(c, cf.orbit_r(l), cf.orbit_tilt(l))      # dial rows, ticks, pointer, chrome, labels, meta
    arr = surf.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
    alpha = arr[..., 3].astype(np.float32) / 255.0
    sh = np.zeros_like(alpha); sh[4:, 3:] = alpha[:-4, :-3]
    sh = cv2.GaussianBlur(sh, (0, 0), 3.2) * 0.62
    rgb *= (1.0 - np.clip(sh, 0, 0.85))[..., None]
    a3 = alpha[..., None]
    rgb = rgb * (1.0 - a3) + np.asarray(INK, np.float32)[None, None, :] * a3
    out = finish_rgb(rgb, f, grain=1.12, bloom=1.0, exposure=1.0, fade=1.0)
    return np.clip(out + 0.5, 0, 255).astype(np.uint8)
```

Notes: drawing helpers take only the canvas (no `alpha=` kwarg unless the signature has it — read it first). The
colour engine duplicates `record_at`, `orbit_r`, `orbit_tilt`, `SWITCH`, the scrim and the tag drawing so the two
engines stay independent; keep them identical by convention. `SAT_BOOST` scales chroma around mean luma after the
grade. See [../scripts/audit_swap.py](../scripts/audit_swap.py) for how the swap is audited.

**Generalisable checklist for any accelerating list:** pick window lengths that sum to the full lap; map local
frame to `(k, j)`; make dial position `k + j/w`; derive the displayed item by rounding; derive spans from that;
render only the first frames in the cut; verify no duplicate rows (LIMIT) and no cross-frame state.

---

## 11. Audio components

```python
# build_sfx_layer(): procedural SFX added into an (n,2) float32 buffer at 48 kHz
# build_commentary(n, sr): lays each band-passed layer at (t0, fade_in_end, fade_out_start, fade_out_end)
# build_audio(final_out): mix, loudness gain, write PCM + audio_info.json
```

`COMMENTARY = [(file, start, fade_in_end, fade_out_start, fade_out_end), ...]` (seconds).

```python
def build_audio(final_out):
    m, sr = sf.read(str(music_path), dtype="float32", always_2d=True)   # supplied instrumental, 48 kHz stereo
    N = int(DUR * 48000); n = min(len(m), N)
    sfx = build_sfx_layer()
    v_com = build_commentary(n, 48000)
    mix = m[:n] + sfx[:n] * 0.80 + v_com                       # never duck; no in-front voice unless asked
    sf.write(str(WORK / "mix_raw.wav"), mix, sr, subtype="FLOAT")
    li, tp = lufs_tp(WORK / "mix_raw.wav")                     # parse ffmpeg ebur128=peak=true
    gain = TARGET_LUFS - li                                    # e.g. -14.0
    if tp + gain <= -1.0:
        sf.write(str(final_out), mix * (10 ** (gain / 20.0)), sr, subtype="PCM_24")
    else:
        # gain to target then a transparent limiter pass; record it in audio_info.json
        ...
```

Keep an in-front-voice/duck path disabled by a flag (if it exists) — do not enable it for this style. Mux helper:

```python
def mux(video, audio, out):
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-v", "error", "-i", str(video), "-i", str(audio),
                    "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k",
                    "-ar", "48000", "-ac", "2", "-movflags", "+faststart", "-shortest", str(out)], check=True)
```

---

## 12. Encode and CLI (`encode`, `main`)

Suggested CLI: `--preview` (small, fast, no audio), `--stills f1,f2,…`, `--sheet "f1,f2,…"`, `--blocks`
(mid-frame of every block), `--chunk OUT --start A --stop B [--crf 20 --preset slow]`, `--render OUT`, `--ink`
(switches renderer + input pixel format). The encoder pipes raw frames into ffmpeg:

```python
cmd = ["ffmpeg", "-y", "-hide_banner", "-v", "error",
       "-f", "rawvideo", "-pix_fmt", pix, "-s", f"{outw}x{outh}", "-r", str(FPS), "-i", "-",
       "-vf", vf,
       "-c:v", "libx264", "-preset", preset, "-crf", str(crf), "-pix_fmt", "yuv420p",
       "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
       "-g", "60", "-keyint_min", "1", "-sc_threshold", "0", "-bf", "2", "-threads", "6",
       "-x264-params", "rc-lookahead=20:sync-lookahead=0",
       "-movflags", "+faststart", out_path]
# B&W: pix="gray",  vf="format=yuv420p,scale=in_range=full:out_color_matrix=bt709:out_range=tv,..."
# RGB: pix="rgb24", vf="scale=in_range=full:out_color_matrix=bt709:out_range=tv,format=yuv420p,..."
```

(Full delivery-grade command in [rendering-and-delivery.md](rendering-and-delivery.md).)

---

## 13. Extending safely — recipes

**Add / change a block.** Pick `f0, n` so neighbours stay contiguous; write `fn(f, l, n)` returning `(band or full
plate, tags)`; decorate; assert invariants; update the timeline doc; re-render the affected range; re-check
neighbours and audio cues. If anything after it moved, the downstream timeline ripples — verify per
[timeline-and-sync.md](timeline-and-sync.md).

**Add a clip.** Add a spec row to your extraction tool (`name, source_id, source_seconds, n_frames, speed, zoom,
cx, cy`); extract; verify `decoded >= n_frames`; name it mnemonically; reference by name only.

**Add a look variant.** Prefer a new render path over forking the engine:
1. copy the `render_frame` pipeline into `render_<variant>(f)` and change only composite/finish bits;
2. keep block functions and tags untouched;
3. write a master script that loops `0…TOTAL-1` explicitly, calls the right renderer per frame, pipes RGB24 to the
   delivery encode, and muxes the audio; build an assets script; run `audit_swap.py` against the reference master.

**Add a colour-in-one-block swap.** Preview: read frames from the approved reference master and override only the
block's frames with a colour renderer (black bars, colour band, type on top, `finish_rgb`). Master: run the current
engine in one pass with a per-frame switch. Verify shift 0 elsewhere.

**Add an audio layer.** Build the layer as stereo 48 kHz float WAV; add an entry to `COMMENTARY` (start time +
fade times) or the SFX builder; rebuild `audio_mix.wav`; remux with `-c:v copy` into every master; confirm one
audio MD5 everywhere.

---

## 14. Gotchas, memory and deterministic behaviour

- Never let module-level film constants be reassigned later in the module (see §2).
- Check helper signatures before calling them from variant code (e.g. tag drawing functions may not accept an
  `alpha=` kwarg).
- Whole-clip caches cap at ~3 clips in B&W (random access thrashes them and is ~3× slower — render sequentially).
  Colour engines stream decoders with a small LRU; huge backplate clips can decode at half-res.
- Per-frame randomness must be seeded only by `f` (or `(seed, f)`): e.g. `random.Random(seed*9973 + f*131)` in
  glitch, `random.Random(191985 + f*104729)` in finish. Never use global `random` state, wall clock or thread
  order.
- `np.clip(..., 0, 255)` after every additive effect; convert to `uint8` with `np.clip(out + 0.5, 0, 255)` only at
  the very end (round, don't truncate).
- `apply_dim` mutates in place — pass the full-frame array only.
- Create/clear a fresh canvas per frame; snapshot RGBA8888.
- Pin fonts and run with `FONTCONFIG_FILE=/dev/null`.
- Renderer RSS ≈ 1–1.1 GB, ffmpeg ≈ 300 MB; don't run two heavy renders at once on a 16 GB machine unless asked.
- Detach long renders (`setsid`) — a tool timeout that kills a process group will also kill a plain `nohup … &`
  child.
- Any cached chunk is stale the moment a timeline edit lands. Rebuild it or move it to `old/`.
