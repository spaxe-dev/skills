# Engine components — how the machine is built and used

The reference engine for this style is a small Python renderer: `numpy` + OpenCV for pixels, `skia-python` for
type and vector graphics, `soundfile`/`scipy` for audio, `ffmpeg` for encoding. No browser, no node, no GPU. A
1,026-frame 1080p master renders in about 7–10 minutes in one process at ~1.0–1.1 GB RSS (clip cache capped).

This file describes the design so you can lift it into a new project, or extend the SEVEN. engines
(`bw_fx.py`, `color_fx.py`) without breaking them.

Dependencies: Python 3.11+, `numpy`, `openv` (`opencv-python`), `skia-python`, `pillow`, `scipy`, `soundfile`, plus
the helper modules from the Cinetic Studio install (`film.py` as `pf`, `remake.py` as `rm`: fonts/text metrics,
vignette map, weave, grain bank). Run with `FONTCONFIG_FILE=/dev/null` to silence fontconfig.

---

## 1. File and memory layout

```
project/
  bw_fx.py                active B&W engine (blocks, tags, finish, audio, CLI)
  color_fx.py             parallel colour engine (same blocks/tags, colour grade/finish)
  tools/ext_clips.py      extract named 1080p30 clips from source footage -> work/bwfx/clips/
  work/remake/clips/      base archive clips (54)
  work/bwfx/clips/        longer / re-timed clips (21)
  work/bwfx/              audio_mix.wav, audio_info.json, chunks/, review reports, stills, strips
  work/redfx/             red-type chunks and final_only.mp4 (from rebuild_red_v10.sh)
  work/colorfx/           colour chunks and final_only.mp4
  audio/voice/            dry picks and *_room.wav
  out/                    delivered masters, previews, posters, contact sheets, credits.md
  README.md               cut description, verification, rebuild commands
```

Rule: **only final deliverables live in `out/`**; intermediates live under `work/`; superseded or broken files are
moved to `work/.../old/` with a self-describing name (`*_STALE_CHUNKS_BROKEN_SYNC.mp4`). A reviewer opening `out/`
must never be able to pick a broken file by accident.

---

## 2. Constants and geometry

```python
W, H, FPS = 1920, 1080, 30
BAR = 138                 # top/bottom letterbox bars -> active picture 804 px = 2.388:1
AH = H - 2 * BAR          # 804
TOTAL = 1026              # 34.2 s * 30 fps   <-- module global; see the TOTAL trap below
DUR = 34.2
WHITE = 255.0
BLACK = 4.0               # bars are 4, not 0, so grain/vignette/halation live in them like film
```

**The `TOTAL` trap (real bug):** in `bw_fx.py` the module-level `TOTAL` is set to `1026` at the top, then
reassigned to `N_ITEMS = 34` when the orbit section is defined (`TOTAL = N_ITEMS  # one lap of 34 records`).
Any external script importing `bw_fx` must **not** use `bw_fx.TOTAL` as the film length. Use an explicit `1026`
(or `sum(b["n"] for b in BLOCKS)`). The same script rendered a 34-frame (1.13 s) "master" on the first attempt.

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

BLOCKS.sort(key=lambda b: b["f0"])      # source order != timeline order when blocks were added later

def block_for(f):
    for b in BLOCKS:
        if b["f0"] <= f < b["f0"] + b["n"]:
            return b
    return BLOCKS[-1]
```

Block fields:

| field | meaning |
|---|---|
| `f0, n` | first global frame and length in frames; the function receives `(f, l, n)` with `l = f - f0` |
| `full` | `True` → function returns the full 1920×1080 plate (title cards, orbit, lockup). `False` → returns the 804-px active band; the engine places it at `[BAR:H-BAR]` and dims it |
| `chapter` | when not `full`, draws the bar chrome with this right-hand chapter name (e.g. `"02 / SILVER ERA"`) |
| `dim` | gradient darkening of the full frame after placement: tuples like `("bl", 0.58, 0.36)` = bottom + left; see `apply_dim` |
| `fade_out` | last N frames of the block fade with `(0.5(1+cos(πu)))^1.2` (final lockup uses 21) |
| `grain`, `bloom` | per-block multipliers for the finish pass (cards 1.12, cold open 1.15, default 1.0) |

**Invariants to assert** (add a small check script or CLI flag):

```python
assert BLOCKS[0]["f0"] == 0
for a, b in zip(BLOCKS, BLOCKS[1:]):
    assert a["f0"] + a["n"] == b["f0"], (a["fn"].__name__, b["fn"].__name__)
assert BLOCKS[-1]["f0"] + BLOCKS[-1]["n"] == 1026
assert len(BLOCKS) == 42
```

A block function returns `(img, tag_fn)`:

```python
@block(384, 35, chrome_name="02 / SILVER ERA", dim=("bl", 0.58, 0.32))
def b_spray24(f, l, n):
    img = active("x24_spray", l, 1.50 - 0.06 * esmooth(l / (n - 1)), dx=6 - 12 * l / n)
    if l <= 1:
        img = glitch(img, f, seed=44, strength=30, bands=4)
    img = add_streak(img, 600 + 18 * l, 360, length=820, sigma=4.2, amp=70 * eo(l / 3), tilt=0.02)
    img = scrim_left(img, 0.55, 660, 900, 760, 380)
    img = np.clip(img, 0, 255)

    def tags(c):
        particles(c, f, 26, seed=21, alpha=0.40)
        bracket(c, l, 960, 540, 1240, 660, st=0, dur=4, label="THE PODIUM")
        hud(c, l, "SILVERSTONE · 07.07.2024", "104TH GRAND PRIX WIN / NINTH BRITISH GP VICTORY",
            idx=None, st=1, align="left")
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
        full[BAR:H - BAR] = img                          # 2. place the 2.39:1 band
        apply_dim(full, b["dim"])                        # 3. gradient dim toward copy side
    surf = sk.Surface(W, H); c = surf.getCanvas(); c.clear(0)
    if not b["full"] and b["chapter"]:
        chrome(c, b["chapter"])                          # 4a.bar chrome (HUD)
    tag_fn(c)                                            # 4b. per-block type / graphics
    arr = surf.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
    alpha = arr[..., 3].astype(np.float32) / 255.0       # 5. alpha-only: everything drawn white
    if alpha.any():
        sh = np.zeros_like(alpha); sh[4:, 3:] = alpha[:-4, :-3]
        sh = cv2.GaussianBlur(sh, (0, 0), 3.2) * 0.62    # 6. drop shadow (offset +4,+3, sigma 3.2, 0.62)
        full *= (1.0 - np.clip(sh, 0, 0.85))
        full = full * (1.0 - alpha) + 255.0 * alpha      # 7. composite white type
    fade = 1.0                                           # 8. optional block fade-out
    if b["fade_out"]:
        f0 = b["n"] - 1 - b["fade_out"]
        if l >= f0:
            u = min(1.0, (l - f0 + 1) / (b["n"] - 1 - f0 + 1))
            fade = 0.5 * (1 + math.cos(math.pi * u)) ** 1.2
    out = finish(full, f, grain=b["grain"], bloom=b["bloom"], fade=fade)   # 9. film finish
    return np.clip(out + 0.5, 0, 255).astype(np.uint8) if not return_img else out
```

Key idea: **the tag canvas is alpha-only.** All type, rules, brackets, particles are drawn "white" on a
transparent Skia surface; the engine uses the alpha channel to composite whatever the look's ink colour is
(white for B&W, `RED_TYPE` for red). This is what makes a red-type variant a ~30-line change and guarantees the
geometry is identical across variants.

---

## 5. Clip bank and grading

### B&W engine

```python
CLIP_DIRS = [ROOT / "work" / "remake" / "clips", ROOT / "work" / "bwfx" / "clips"]

@functools.lru_cache(maxsize=3)                 # only 3 decoded clips in RAM at once (1080p, ~150 frames each)
def clip(name):
    for d in CLIP_DIRS:
        p = d / f"{name}.mp4"
        if p.exists():
            cap = cv2.VideoCapture(str(p)); frs = []
            while True:
                ok, fr = cap.read()
                if not ok: break
                b, g, r = (fr[..., i].astype(np.float32) for i in range(3))
                y = (0.26 * r + 0.58 * g + 0.16 * b).astype(np.uint8)   # red-weighted luma
                frs.append(y)
            cap.release()
            if not frs: raise RuntimeError(f"empty clip {p}")
            return np.stack(frs)
    raise FileNotFoundError(name)

def C(name, idx): return int(max(0, min(len(clip(name)) - 1, idx)))

def grade(gray_u8):
    x = gray_u8.astype(np.float32) / 255.0
    x = np.clip((x - 0.032) / (0.952 - 0.032), 0, 1)
    x = np.power(x, 1 / 1.045)
    s = x * x * (3 - 2 * x)
    out = (0.70 * s + 0.30 * x) * 255.0
    blur = cv2.GaussianBlur(out, (0, 0), 1.1)
    out = out + 0.42 * (out - blur)
    out = np.where(out > 226, 226 + (out - 226) * 0.56, out)
    return out.astype(np.float32)

def warp(img, zoom=1.0, dx=0.0, dy=0.0, angle=0.0):
    h, w = img.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2.0, h / 2.0), angle, zoom)
    M[0, 2] += dx; M[1, 2] += dy
    return cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def active(name, idx, zoom=1.02, dx=0.0, dy=0.0, angle=0.0):      # the 804-px band, graded + warped
    g = grade(clip(name)[C(name, idx)][BAR:H - BAR])
    return warp(g, zoom, dx, dy, angle)

def full_look(name, idx, zoom=1.0, dx=0.0, dy=0.0, angle=0.0):    # whole 1080 frame, graded + warped
    g = grade(clip(name)[C(name, idx)])
    if zoom != 1.0 or dx or dy or angle: g = warp(g, zoom, dx, dy, angle)
    return g
```

Conventions: `idx` is the clip frame (0-based); callers pass `idx = idx0 + l` or `min(idx0 + l, len-1)`. Extra
`dx` shifts the image right (so negative dx centres a subject that sits right in the source). Speed ramps come
from varying `zoom` with `esmooth(l/(n-1))`; “push” comes from `z0 + push*l`.

### Colour engine (`color_fx.py`)

```python
CAP_LIMIT = 3                       # open decoders LRU (sequential reads; decoders not whole-clip caches)
HALF_CLIPS = {"x26_wall"}           # huge backplate clip decoded at half-res to save RAM
# clip(name) returns a _ClipSeq whose __getitem__ calls frame_rgb(name, idx) -> RGB uint8 (H,W,3)

def grade(rgb_u8):
    x = rgb_u8.astype(np.float32) / 255.0
    lum = 0.2126*x[...,0] + 0.7152*x[...,1] + 0.0722*x[...,2]
    l0 = np.clip((lum - 0.022) / (0.972 - 0.022), 0, 1)
    lc = np.power(l0, 0.96)
    sc = lc * lc * (3.0 - 2.0 * lc)
    lt = 0.56 * sc + 0.44 * lc
    ratio = (lt + 0.004) / (lum + 0.004)
    out = np.clip(x * ratio[..., None], 0, 1.35)
    lum2 = 0.2126*out[...,0] + 0.7152*out[...,1] + 0.0722*out[...,2]
    out = lum2[..., None] + (out - lum2[..., None]) * 1.24                  # saturation x1.24
    hi = np.clip((lum2 - 0.52) / 0.48, 0, 1); sh = np.clip((0.42 - lum2) / 0.42, 0, 1)
    out[..., 0] += 0.030 * hi - 0.010 * sh
    out[..., 1] += 0.008 * hi + 0.004 * sh
    out[..., 2] += -0.024 * hi + 0.026 * sh
    out = np.clip(out, 0, 1) * 255.0
    blur = cv2.GaussianBlur(out, (0, 0), 1.1)
    out = out + 0.30 * (out - blur)
    out = np.where(out > 232.0, 232.0 + (out - 232.0) * 0.56, out)
    return np.clip(out, 0, 255).astype(np.float32)
```

The colour engine keeps the **same function names** (`active`, `full_look`, `echo`, `add_streak`, `hud`, `big`, …
with `np.clip` bounds 0–255) so its block functions mirror `bw_fx.py` one-to-one. `color_fx.render_frame(f)` is the
colour twin of `bw_fx.render_frame(f)` and composites white type (`full = full*(1-a3) + 255*a3`).
`LIGHT_TINT = (1.0, 0.965, 0.905)` warms streaks/sweeps in colour.

**Sync contract between the two engines:** identical `BLOCKS` order and `(f0, n)`; identical copy strings;
identical chrome; identical keyframe timings (`P(l, st, dur)`, fades). Check with a block-edge diff
(`== [b["f0"] for b in BLOCKS]`) and by rendering the same held frame in both and comparing geometry.

---

## 6. FX primitives (B&W; colour twins identical up to clipping)

| function | signature | behaviour |
|---|---|---|
| `eo(x, p=4)` | ease-out | `1-(1-x)^p`, clamped |
| `esmooth(x)` | smoothstep | `x²(3-2x)`, clamped |
| `screen(a,b,op=1)` | screen blend | `255-(255-a)(255-b·op)/255` |
| `echo(img, offs)` | ghost trail | screens warped copies at `(dx, dy, opacity)` offsets, e.g. `[(24,0,0.18),(-18,0,0.12)]` |
| `zoom_blur(img, strength=0.06, steps=5)` | radial smear | average of 5 zooms 1→1+strength |
| `motion_blur(img, dx, dy, steps=5)` | linear smear | average of 5 translations |
| `add_streak(img, x, y, length=650, sigma=4.5, amp=110, tilt=0, core=0.35)` | anamorphic flare | gaussian line + wide glow added |
| `add_sweep(img, pos, ang=18, width=120, amp=70, core=0.3)` | diagonal light band | gaussian band + core |
| `glitch(img, f, seed=1, strength=36, bands=5, scan=0.14, noise=True)` | datamosh/VHS tear | 5 displaced horizontal bands, occasional 2-px white line, every 3rd row darkened 14 %, 2 noise blocks; seeded by `seed*9973 + f*131` |
| `vhs_tear(img, y, height, amp, f)` | sine tear band | row displacements + bright top line |
| `flash(img, amt)` | add brightness | `clip(img+amt)` |
| `scrim_left(img, strength=0.5, y0=660, y1=900, x0=760, x1=400)` | lower-left scrim | smooth ramp behind lower-left titles (works on band or full frame) |
| `apply_dim(full, spec)` | whole-frame gradient dim | `"b"`, `"l"`, `"r"`, `"t"`, `"bl"`, `"br"`, `"tl"`, `"tb"`, `"tr"`, `"tbr"`, `"all"` with strengths |
| `act_ramp(f, l, n, a=1.06, b=1.14, dx=0, dy=0)` | zoom helper | returns zoom from `a` to `b` by `esmooth(l/(n-1))` |

Typical entry recipe for a new shot: `glitch` on `l <= 1` → `add_streak` decaying with `eo(l/3)` → `scrim_left`
if a lower-left HUD sits over a bright area → `np.clip(img, 0, 255)`.

`particles(c, f, n=34, seed=0, alpha=0.55, y0=BAR+10, y1=H-BAR-10, drift=1.0)` draws seeded drifting/twinkling
dots on the tag canvas (every 7th dot larger and dimmer). `ticker(c, text, y, l, f, size=28, speed=2.4, alpha=0.8)`
is a slow scrolling micro-text line for full cards.

---

## 7. Tag canvas and type helpers

All positions are in **full 1920×1080 coordinates**. Font keys: `"AN"` Anton (display), `"BC"` Barlow Condensed
Black (labels/titles), `"BS"` Barlow Condensed SemiBold/Bold (kickers/meta). Measured with `pf.text_w(fk, s, size, tr)`;
drawn with `pf.text(c, fk, s, x, y, size, pf.WHITE, tracking=tr, angle=ang, alpha=a, align=align, scale=sc)` via the wrapper:

```python
def T(c, fk, s, x, y, size, align="left", tracking=0.0, alpha=1.0, angle=0.0, scale=1.0):
    if alpha <= 0.001 or size <= 0.1: return
    pf.text(c, fk, s, x, y, size, pf.WHITE, tracking=tracking, angle=angle,
            alpha=min(1.0, alpha), align=align, scale=scale)

def R(c, x0, y0, x1, y1, alpha=1.0):          # filled rule / bar / rectangle
    if alpha <= 0.002: return
    c.drawRect(sk.Rect.MakeLTRB(float(x0), float(y0), float(x1), float(y1)),
               pf.fill_paint(pf.WHITE, min(1.0, alpha)))

def P(l, st, dur=5.0):                        # ease-out presence 0..1 starting at local frame st
    return 0.0 if l < st else eo((l - st + 1.0) / dur, 4)
```

Building blocks of the type system:

- `chrome(c, chapter, top_left="SEVEN.   /   A LEWIS HAMILTON FILM")` — top-left film line, top-right chapter, bottom
  centre career line (y 1018, 23 px, tracking 0.24, alpha 0.50), four plus marks (60/1860, 84/1018).
- `hud(c, l, title, sub, idx=None, st=1.0, align="left", x=104.0, y=896.0, size=60.0, subsize=34.0, dur=6.0)` —
  lower-third: growing rule (`R` 54 px), optional index (`BS` 27 px, tracking 0.22), title (`AN` size, tracking
  0.012), subline (`BC` subsize, tracking 0.12); slides in 44 px from the side with `P(l, st, dur)`.
- `big(c, text, x, y, size, l, st=0, dur=4, align="left", fk="AN", tracking=0, alpha=0.97, dx=0, dy=0,
  scale_from=1.12, sign=1)` — kinetic display: scales from 1.12 down to 1.0, slides `dx`, alpha ramps `1.35×p`.
- `bracket(c, l, cx, cy, w, h, st=0, dur=5, pad=0, ln=42, th=3, alpha=0.9, label=None)` — four growing L corners
  around a rect + optional tiny label above-left.
- `line_grow(c, l, st, x0, y0, x1, y1, dur=5, th=2, alpha=0.9)` — horizontal/vertical rule that draws on.
- `plus(c, x, y, s=9, alpha=0.65)` — registration cross.
- `particles(...)`, `ticker(...)` as above.

Type rules of thumb: tracking 0.24–0.28 for small caps chrome, 0.12–0.16 for sublines/meta, 0.012–0.05 for Anton
display. Alphas: display 0.96–0.98, titles 0.86–0.94, chrome 0.50–0.62, inactive rows 0.34. Never italicise or
outline.

---

## 8. Film finish (`finish` and `finish_rgb`)

```python
def finish(full, f, *, grain=1.0, bloom=1.0, exposure=1.0, fade=1.0, scratches=True):
    out = full
    if bloom > 0.001:                                  # highlight bloom
        hi = np.clip((out - 188.0) / 67.0, 0, 1)
        hi_s = cv2.resize(hi, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        b1 = cv2.resize(cv2.GaussianBlur(hi_s, (0, 0), 2.2), (W, H), interpolation=cv2.INTER_LINEAR)
        b2 = cv2.resize(cv2.GaussianBlur(hi_s, (0, 0), 9.0), (W, H), interpolation=cv2.INTER_LINEAR)
        out = out + bloom * (15.0 * b1 + 30.0 * b2)
    out *= rm.vignette_map(0.30)                       # corner falloff
    dx, dy, s = rm.weave(f)                            # gate weave (sub-pixel drift + breathing)
    M = np.array([[s, 0, (1 - s) * W / 2 + dx * 0.9], [0, s, (1 - s) * H / 2 + dy * 0.9]], np.float32)
    out = cv2.warpAffine(out, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    fl = 1.0 + 0.016 * math.sin(f * 0.713 + 1.3) + 0.009 * math.sin(f * 1.931 + 0.2)
    rng = random.Random(191985 + f * 104729)           # per-frame deterministic randomness
    fl *= 1.0 + rng.uniform(-0.010, 0.010)
    out *= exposure * fl
    if grain > 0.001:                                  # two grain layers from rm.grain_bank()
        layer = bank[(f * 11 + 3) % rm.GRAIN_LAYERS].astype(np.float32)
        layer = np.roll(layer, (rng.randrange(0, 25), rng.randrange(0, 25)), axis=(0, 1))
        amp = 6.9 * grain * (0.62 + 0.50 * (1.0 - np.clip(out / 255.0, 0, 1)))
        out = out + layer * amp
        out = out + bank[(f * 5 + 13) % rm.GRAIN_LAYERS] * (1.35 * grain)
    if scratches:                                      # rare vertical scratch + 0-3 dust specks
        ...
    if fade < 1.0: out *= fade
    return np.clip(out, 0, 255)
```

`finish_rgb(rgb, f, *, grain=1.0, bloom=1.0, exposure=1.0, fade=1.0)` is the same pass on an `(H,W,3)` RGB plate:
bloom is applied per channel to the high pass of all channels; vignette `[..., None]`; weave/flicker identical;
grain amplitude is driven by `out.mean(2)` (luminance), the same scalar grain layer is added to all three channels
(**monochrome grain shared across channels** — never per-channel RGB noise); dust/scratch same logic per channel.
This is why a red-type frame and a B&W frame look like the same film stock.

---

## 9. The red-type variant (`render_frame_red`, `--red-fonts`)

```python
RED_TYPE = (255.0, 40.0, 0.0)          # Rosso Corsa #FF2800

def render_frame_red(f, return_img=False):
    b = block_for(f); l = f - b["f0"]
    img, tag_fn = b["fn"](f, l, b["n"])
    ...                                # same plate placement / apply_dim as render_frame
    surf = sk.Surface(W, H); c = surf.getCanvas(); c.clear(0)
    if not b["full"] and b["chapter"]: chrome(c, b["chapter"])
    tag_fn(c)
    arr = surf.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
    alpha = arr[..., 3].astype(np.float32) / 255.0
    rgb = np.repeat(full[..., None], 3, axis=2)       # grey plate -> RGB
    if alpha.any():
        sh = np.zeros_like(alpha); sh[4:, 3:] = alpha[:-4, :-3]
        sh = cv2.GaussianBlur(sh, (0, 0), 3.2) * 0.62
        rgb *= (1.0 - np.clip(sh, 0, 0.85))[..., None]          # shadow darkens RGB plate
        a3 = alpha[..., None]
        rgb = rgb * (1.0 - a3) + np.asarray(RED_TYPE, np.float32)[None, None, :] * a3
    out = finish_rgb(rgb, f, grain=b["grain"], bloom=b["bloom"], exposure=1.0, fade=fade)
    return np.clip(out + 0.5, 0, 255).astype(np.uint8)
```

- B&W blocks must return `(band,)` float or `full` float image; `render_frame_red` reuses every block function
  unchanged. The only differences: RGB plate, red ink, `finish_rgb`.
- CLI: `python bw_fx.py --chunk out.mp4 --start 0 --stop 1026 --crf 20 --preset slow --red-fonts` or
  `python bw_fx.py --render out.mp4 --crf 20 --preset slow --red-fonts` (writes RGB24 rawvideo to ffmpeg).
- Expected side effects: bigger file (~146 MB vs 108 MB for SEVEN.) because red type costs chroma bits; glyph
  pixels measure ≈ (250, 39, 4) after H.264; footage pixels stay neutral (footage has no chroma).
- Add a header note: `--red-fonts` only switches the compositor; no block code changes.

---

## 10. OrbitList-style records dial (the bespoke component)

Adapted (concept and geometry only) from Rare UI's open-source OrbitList; re-implemented in Skia in the engine.

**Data (34 records in SEVEN.):**

```python
ORBIT_ITEMS = [("7× WORLD CHAMPION", "2008 — 2020"), ("12 YEARS OF TITLES", "2008 — 2020"), ...]   # (label, meta)
BG_SPECS = [("x20_hold", 4, 1.12, 500.0, 0.0, 0.004), ...]   # (clip, idx0, zoom0, dx0, dy0, zoom-per-frame)
N_ITEMS = len(ORBIT_ITEMS)        # 34
```

**Geometry:** radial list on a circle radius `R_ORBIT = 620`, centre `(off-frame left, Y_C = 540)`; row pitch
`ITEM_H = 50` px (2.17× the component's 23 px base, `SCALE = 50/23`); pointer x ≈ 96, rows to x ≈ 800, meta to
x ≈ 990; viewport y 310–770 with a 26 %→74 % top/bottom fade mask; `LIMIT = 2.9 × STEP_RAD` → at most 6 rows
visible, never duplicates. Active row slides right `SHIFT = 86` px; ticks `7×` (inactive, 28 % white) vs `13×`
(active, full white) plus a half-step minor tick; pointer tilts against velocity (spring, clamp ±18°). Labels
Barlow Condensed Black 42 px tracking 0.045; meta Barlow Condensed SemiBold 27.5 px tracking 0.16.

**Schedule — accelerating, never landing:**

```python
TRANS_W = [5, 4, 4] + [3] * 8 + [2] * 10 + [1] * 13     # 34 window lengths, sum 70 frames (2.33 s)
S_START = [0];  for w in TRANS_W: S_START.append(S_START[-1] + w)      # 0, 5, 9, 13, ... 70
N_FRAMES = 70

def orbit_window(l):                                     # record index k for local frame l
    k = 0
    for i, s in enumerate(S_START):
        if i < N_ITEMS and l >= s: k = i
    return k

def orbit_r(l):                                          # dial position in item steps: k + j/w
    k = orbit_window(l); j = l - S_START[k]; w = TRANS_W[k]
    return k + (j / float(w) if w > 1 else 0.0)

def record_at(l):                                        # displayed record
    return max(0, min(N_ITEMS - 1, int(math.floor(orbit_r(l) + 0.5))))

def _orbit_switches():                                   # [(record, first_local_frame, end_local_frame), ...]
    prev = max(0, min(N_ITEMS - 1, int(math.floor(orbit_r(0) + 0.5)))); start = 0; out = []
    for l in range(1, N_FRAMES):
        k = max(0, min(N_ITEMS - 1, int(math.floor(orbit_r(l) + 0.5))))
        if k != prev:
            out.append((prev, start, l)); prev, start = k, l
    out.append((prev, start, N_FRAMES))
    return out
SWITCH = _orbit_switches()
```

In SEVEN. only `l = 0..16` (frames 525–541) play: records 1–5 show for 3, 4, 4, 4, 2 frames (record 5's span is
15–17 in the schedule, cut after l = 16; frame 542 is the next block). Keep the full 70-frame schedule in the engine
regardless — truncation is a render choice
(`@block(525, 17, ...)`), not a generator change, so the montage can be re-opened later without redesign.

**Drawing:** `record_book_tags(c, r, tilt)` draws the dial (rows, ticks, pointer, labels, meta), the card chrome
(`CAREER RECORDS / 2008 — 2026` top-left, `SEVEN. / THE RECORD BOOK` top-right, footer, plus marks) and corner
badges. Text is drawn white on the Skia surface; the compositor makes it red or white. `orbit_tilt(l)` smooths
`-(v·30)·5·0.42` with `t += (tg - t)·0.32` over the last 14 frames.

**Background per record (`bg_frame_bw` / `bg_frame_color`):**

```python
def bg_frame_bw(k, j, dur):
    clipname, idx0, z0, dx0, dy0, push = BG_SPECS[k]
    idx = min(idx0 + j, len(clip(clipname)) - 1)
    band = active(clipname, idx, z0 + push * j, dx0, dy0)          # moving archive picture, never a still
    if j == 0 and dur >= 3:
        band = echo(band, [(24, 0, 0.18), (-18, 0, 0.12)])          # one-frame echo punch
    amp = 30.0 if dur >= 3 else (14.0 if dur == 2 else 6.0)        # lighter flash on 1-2 f spans
    band = band + amp * math.exp(-j / 1.15)
    band = band * SCRIM_O[0, :, 0][None, :]                        # black behind dial -> full image at x>=1280
    return np.clip(band, 0, 255).astype(np.float32)
```

```python
_xs = np.arange(W, dtype=np.float32)
_SC = np.clip((_xs - 760.0) / 520.0, 0, 1)          # 0 left of x=760, 1 right of x=1280
SC_O = _SC * _SC * (3 - 2 * _SC)
SCRIM_O = (0.04 + 0.96 * SC_O)[None, :, None]        # shape (1,W,1): works on (H,W) via [0,:,0] and (H,W,3)
```

**Colour orbit inside a red-type cut (`orbit_frame_red_colour(f)`)** — the swap recipe in 20 lines:

```python
ORBIT_COLOUR_SPECS = [
    ("x20_hold", 4, 1.12, 500.0, 0.0, 0.004),              # 7× WORLD CHAMPION — 2020 face close-up (teal/blue)
    ("x08_mem", 3, 1.15, 330.0, 0.0, 0.007),               # 12 YEARS OF TITLES — 2008 tears (white/red suit)
    ("0350_20_helmet_dusk", 4, 1.24, 330.0, 0.0, 0.007),  # 6 TITLES · ONE TEAM — 2020 PETRONAS helmet visor
    ("x14_mem", 2, 1.15, 330.0, 0.0, 0.007),               # TITLES IN THREE DECADES — 2014 champagne smile
    ("x26_spray", 8, 1.34, 40.0, 0.0, 0.007),              # MOST GRAND PRIX WINS — 2026 Ferrari red champagne
]
SAT_BOOST = 1.20

def orbit_frame_red_colour(f):
    l = f - 525
    k = cf.record_at(l); st, en = next((a, b) for kk, a, b in cf.SWITCH if a <= l < b)
    band = colour_band(k, l - st, en - st)                 # cf.active(...) + echo + flash + cf.SCRIM_O + SAT_BOOST
    rgb = np.zeros((H, W, 3), np.float32)                  # LETTERBOX BARS STAY BLACK
    rgb[BAR:H - BAR] = band
    surf = sk.Surface(W, H); c = surf.getCanvas(); c.clear(0)
    bf.record_book_tags(c, cf.orbit_r(l), cf.orbit_tilt(l))        # NOTE: no alpha kwarg
    arr = surf.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
    alpha = arr[..., 3].astype(np.float32) / 255.0
    sh = np.zeros_like(alpha); sh[4:, 3:] = alpha[:-4, :-3]
    sh = cv2.GaussianBlur(sh, (0, 0), 3.2) * 0.62
    rgb *= (1.0 - np.clip(sh, 0, 0.85))[..., None]
    a3 = alpha[..., None]
    rgb = rgb * (1.0 - a3) + np.asarray(bf.RED_TYPE, np.float32)[None, None, :] * a3
    out = bf.finish_rgb(rgb, f, grain=1.12, bloom=1.0, exposure=1.0, fade=1.0)
    return np.clip(out + 0.5, 0, 255).astype(np.uint8)
```

Notes: `record_book_tags` takes `(c, r, tilt)` only (passing `alpha=1.0` raises `TypeError`). The colour band
caller uses `cf.active`, `cf.echo`, `cf.SCRIM_O`, `cf.orbit_r`, `cf.orbit_tilt`, `cf.SWITCH`, `cf.record_at` — the
colour engine duplicates the orbit geometry so both engines stay independent. `SAT_BOOST` scales chroma around
mean luma after the grade (`lum + (band - lum) * SAT_BOOST`).

**Generalisable pattern for any accelerating list:** choose a window schedule whose sum is the full lap; map
local frame → `(k, j)`; make the dial position `k + j/w`; derive the displayed item by rounding; build switch
spans from that; render only the first N frames in the cut. Verify no duplicate rows (limit ±2.9 steps) and that
no state accumulates across frames (stateless in `l`).

---

## 11. Audio components

```python
# build_sfx_layer(): procedural SFX added into an (n,2) float32 buffer at 48 kHz (see references/audio-craft.md)
# build_commentary(n, sr): reads audio/voice/*_room.wav, lays each at its (t0, fade-in end, fade-out start, fade-out end)
# build_audio(final_out): mix, loudness gain, write PCM24 + audio_info.json
```

`COMMENTARY = [("tgh_room.wav", 21.35, 21.80, 22.93, 24.05), ("seven_room.wav", 30.574, 31.08, 33.25, 34.20)]`
`(file, start, fade-in-end, fade-out-start, fade-out-end)`.

`build_audio` skeleton:

```python
m, sr = sf.read(music_path, dtype="float32", always_2d=True)    # out/archive_cut_audio_clean.wav, 48 kHz stereo
N = int(DUR * 48000)
sfx = build_sfx_layer()
v_com = build_commentary(n, 48000)                              # cosine-enveloped layers
mix = m[:n] + sfx[:n] * 0.80 + v_com                            # USE_VOICE=False in the final cut: no ducking
raw = WORK / "mix_raw.wav"; sf.write(raw, mix, sr, subtype="FLOAT")
li, tp = lufs_tp(raw)                                           # ffmpeg ebur128=peak=true parser
gain = -14.0 - li
if tp + gain <= -1.0:
    mix *= 10 ** (gain / 20.0); sf.write(final_out, mix, sr, subtype="PCM_24")
else:
    ... alimiter=limit=0.85:attack=4:release=60:level=disabled ...   # only if needed; record in audio_info.json
```

`USE_VOICE = False` disables the old test narration path (and with it the `DUCK_DB = -12.5` duck curve, which is
only computed when `voice_raw is not None`). Keep it disabled unless the brief explicitly asks for an in-front
voice.

Mux helper:

```python
def mux(video, audio, out):
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-v", "error", "-i", str(video), "-i", str(audio),
                    "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k",
                    "-ar", "48000", "-ac", "2", "-movflags", "+faststart", "-shortest", str(out)], check=True)
```

---

## 12. Encode and CLI (`encode`, `main`)

`bw_fx.py` CLI: `--preview` (960×540, CRF 24 veryfast, no audio), `--stills f1,f2,…`, `--sheet "f1,f2,…"` (contact
sheet), `--blocks` (mid-frame of every block, 3 columns), `--chunk OUT --start A --stop B [--crf 20 --preset slow]`,
`--render OUT [--crf 20 --preset slow]`, `--red-fonts` switches `render_frame` → `render_frame_red` and pixel format
gray → rgb24. The encoder always pipes raw frames into ffmpeg:

```python
cmd = ["ffmpeg", "-y", "-hide_banner", "-v", "error",
       "-f", "rawvideo", "-pix_fmt", pix, "-s", f"{outw}x{outh}", "-r", str(FPS), "-i", "-",
       "-vf", vf,
       "-c:v", "libx264", "-preset", preset, "-crf", str(crf), "-pix_fmt", "yuv420p",
       "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
       "-g", "60", "-keyint_min", "1", "-sc_threshold", "0", "-bf", "2", "-threads", "6",
       "-x264-params", "rc-lookahead=20:sync-lookahead=0",
       "-movflags", "+faststart", out_path]
# B&W:   pix="gray",  vf="format=yuv420p,scale=in_range=full:out_color_matrix=bt709:out_range=tv,..."
# red:   pix="rgb24", vf="scale=in_range=full:out_color_matrix=bt709:out_range=tv,format=yuv420p,..."
```

(Full delivery-grade command in [rendering-and-delivery.md](rendering-and-delivery.md).)

---

## 13. Extending safely — recipes

**Add / change a block.** Pick `f0, n` so neighbours stay contiguous; write `fn(f, l, n)` returning `(band or full
plate, tags)`; decorate; assert the invariants; update README timeline; re-render affected range; re-check
neighbours and audio cues; if anything after it moved, the whole downstream timeline ripples.

**Add a clip.** Add a `SPECS` row to `tools/ext_clips.py`:
`(name, src_id, source_seconds, n_frames, speed, zoom, cx, cy)`; extract; verify `got >= n`; add it to `BG_SPECS`
or call it by name. Keep names stable — blocks refer to clips by name only.

**Add a look variant.** Prefer a new render path over forking the engine:
1. copy the `render_frame` pipeline into `render_<variant>(f)` and change only the composite/finish bits;
2. keep all block functions and tags untouched;
3. write a `render_*_master.py` that loops `0..1025`, calls the right renderer per frame, pipes RGB24 to the
   delivery encode, and muxes `audio_mix.wav`; build an assets script; run `audit_swap.py` against the reference
   master.

**Add a colour-in-one-block swap.** Take the reference master (for a preview) or the current engine (for a
master); override only the frames of the block with a colour renderer that returns full RGB (black bars, colour
band, type on top, `finish_rgb`); verify shift 0 elsewhere.

**Add an audio layer.** Build the layer as a stereo 48 kHz float WAV; add an entry to `COMMENTARY` with start
time and fade times (or the SFX function); rebuild `audio_mix.wav`; remux with `-c:v copy` into every master;
confirm the same audio MD5 everywhere.

---

## 14. Gotchas, memory, and deterministic behaviour

- `bw_fx.TOTAL` is 34 after import — use explicit 1026 (already noted).
- `record_book_tags(c, r, tilt)` takes no `alpha` kwarg.
- `clip()` caches only 3 whole clips in B&W; rendering frames in random order thrashes the cache and is ~3× slower.
  Sequential render (0→1025) keeps it warm. Colour engine streams decoders, also LRU 3.
- The final lockup backplate (`x26_wall`, 116 frames, full-frame colour) is decoded at half-res in colour engine to
  limit memory; B&W is grey so lighter.
- Per-frame randomness must be seeded only by `f` (or `(seed, f)`): `random.Random(seed * 9973 + f * 131)` in
  glitch, `random.Random(191985 + f * 104729)` in finish. Never use global `random` state or time.
- `np.clip(..., 0, 255)` after every additive effect; convert to `uint8` with `np.clip(out + 0.5, 0, 255)` only at
  the very end (round, don't truncate).
- `apply_dim` mutates in place — pass the full-frame array only.
- Skia canvases are created per frame; clear with `c.clear(0)`; snapshot via `toarray(colorType=kRGBA_8888)`.
- Fonts: Barlow Condensed / Anton must be installed in the environment; run with `FONTCONFIG_FILE=/dev/null`.
- Renderer memory ≈ 1.0–1.1 GB, ffmpeg ≈ 300 MB; a 16 GB machine handles two renders at once only if asked.
- Long renders launched from an agent shell should be detached (`setsid`) — a tool timeout that kills the process
  group will kill a plain `nohup … &` child too.
- Old chunks are stale the moment a timeline edit lands. Move superseded chunks to `work/.../old/`, or rebuild.
