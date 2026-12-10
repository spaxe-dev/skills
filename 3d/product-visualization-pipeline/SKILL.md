---
name: Product Visualization Pipeline
description: End-to-end pipeline for a 3D product visualisation on the web - Blender source, glTF export and optimisation, React Three Fiber viewer, GSAP choreography and a measured performance budget. Use when building a product configurator, hero 3D showcase, e-commerce 3D viewer, or any interactive 3D scene that must ship to production and stay smooth on mid-range hardware.
---

# Product Visualization Pipeline

A production pipeline, not a demo. The failure mode of AI-built 3D is a scene that
looks fine in a screenshot and stutters at 25 fps on a laptop while shipping a
40 MB GLB. This skill fixes the order of operations and gives you numbers to hit.

## When to use

- "Build a 3D product page / configurator / hero scene"
- "Make this GLB load faster" / "the scene drops frames on mobile"
- Any request that spans modelling, export, React viewer, animation and performance.

Single-topic requests should load the narrow skill instead: `threejs-shaders`,
`gsap-scrolltrigger`, `blender-export`, `threejs-performance`.

## The pipeline

```
[1] ART DIRECTION      -> what the object must communicate (1 hero angle + 1 story)
[2] SOURCE ASSET       -> Blender scene, real-world scale, applied transforms
[3] EXPORT             -> glTF 2.0, +Y up, metres, KTX2 + Draco/meshopt
[4] OPTIMISE + AUDIT   -> triangle/draw-call/texture budget, GLB size
[5] VIEWER             -> R3F scene, lights, environment, controls
[6] CHOREOGRAPHY       -> GSAP entrance/scroll, one idea per section
[7] BUDGET GATE        -> measured frame time, draw calls, transfer size
```

Never start at step 5. A viewer built against an unoptimised asset cannot be
fixed with code.

### 1. Art direction (10 minutes, before any code)

Write three lines and keep them in the repo, e.g. `docs/3d-brief.md`:

- **Subject and audience** - "titanium watch for 30-45 professional buyers".
- **Hero angle** - the single camera position that sells it. Everything else is secondary.
- **One motion idea** - reveal, rotate, explode, or assemble. One. Not four.

If the brief is vague, propose one direction and confirm. Load `frontend-design`
if the 3D must carry the page's visual identity.

### 2. Source asset (Blender)

Load `blender-pro-workflow` for sequencing and `blender-modeling` /
`blender-materials` for the work itself.

Non-negotiables before export:

- Real-world scale in metres; `Ctrl+A` apply scale and rotation.
- Object names prefixed (`GEO-`, `LGT-`) - unnamed `Cube.027` objects become
  unnamed nodes in the GLB.
- Normals consistent and outward; no non-manifold geometry on visible surfaces.
- UVs present on anything that gets a texture; texel density roughly even.
- Modifier stack applied or intentionally baked.

### 3-4. Export and optimise

Load `blender-export` then `threejs-asset-pipeline`. Budgets for a hero product
scene on a mid-tier laptop and a 2021 phone:

| Metric                | Target            | Hard ceiling |
| --------------------- | ----------------- | ------------ |
| GLB transfer          | < 2 MB            | 4 MB         |
| Triangles (hero mesh) | < 80k             | 150k         |
| Draw calls            | < 60              | 100          |
| Texture memory        | < 64 MB           | 128 MB       |
| Frame time (desktop)  | < 10 ms           | 16.6 ms      |
| Frame time (mobile)   | < 16 ms           | 22 ms        |

Techniques: KTX2/Basis for textures, Draco or meshopt for geometry, instancing
for repeated parts, baked lighting for static objects, LOD swap beyond a camera
distance, and a low-poly fallback in the poster image.

Record the measured numbers in `docs/3d-budget.md`. Unmeasured budgets are wishes.

### 5. Viewer (React Three Fiber)

Load `threejs-react-three-fiber`, then `threejs-lighting`, `threejs-materials`,
`threejs-loaders` as needed.

Viewer checklist:

- `Canvas` with `dpr={[1, 2]}` and `gl={{ antialias: true, powerPreference: 'high-performance' }}`.
- `Environment`/HDRI for reflections; one key light, one fill - not five.
- `Suspense` + a poster image so the first paint is never a blank canvas.
- `OrbitControls` with `enableDamping`, clamped `minDistance`/`maxDistance` and
  `enablePan={false}` for products.
- Pointer events on the mesh for hotspots; `raycaster` only on the objects that matter.
- Dispose geometries, materials and textures on unmount.

Anti-patterns that break product scenes: `setState` inside `useFrame`, creating
materials or vectors per frame, one mesh per screw (instance them), and
`useGLTF` without preloading the next asset.

### 6. Choreography (GSAP)

Load `gsap-core`, `gsap-timeline`, `gsap-scrolltrigger` and `gsap-performance`.

- One timeline owns the entrance; scroll drives a single camera dolly, not five
  competing animations.
- Animate transforms and opacity only. Never animate `width`, `height`, `top` or `left`.
- Respect `prefers-reduced-motion`: render the final state, no timeline.
- Kill ScrollTriggers on unmount (`gsap.context()` / `useGSAP`).
- Pin one section maximum; long pins feel broken on mobile.

### 7. Budget gate (do not skip)

Load `webapp-testing` and take screenshots at 390, 768 and 1440 px. Then measure:

```js
// in the viewer, temporarily
const { gl } = useThree()
console.log(gl.info.render)        // calls, triangles
console.log(gl.info.memory)        // geometries, textures
```

Ship only when `docs/3d-budget.md` is filled with real numbers and every row is
under budget. If a row fails, fix in this order: textures -> geometry -> draw
calls -> lights/shadows -> post-processing. Post-processing is the last thing
added and the first thing cut.

## Deliverables

1. `docs/3d-brief.md` - audience, hero angle, one motion idea.
2. Source `.blend` (or a note on where it lives) plus the exported `.glb`.
3. `docs/3d-budget.md` - measured vs target table.
4. The viewer component, with loading, error and reduced-motion states.
5. Screenshots at three widths in `docs/screens/`.

## Common failures and the real cause

| Symptom                          | Usually caused by                                    |
| -------------------------------- | ---------------------------------------------------- |
| Stutter while scrolling          | layout-thrashing GSAP props, or a pinned section     |
| Fans spin up, fps fine           | unbounded `useFrame` work, dpr not clamped           |
| White flash then model           | no poster, asset not preloaded                       |
| Model dark / wrong colours       | missing `Environment`, wrong colour space on textures|
| Configurator feels cheap         | no easing, instant state changes, no load feedback   |
| 40 MB GLB                       | textures unoptimised, no Draco, duplicate meshes     |
