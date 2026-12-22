# Workflows

Seven chains that turn 135 skills into a working system. Each chain is a sequence with gates - not a prompt to paste. Say the first line, and the skills load as the work reaches them.

---

## 1 · 3D product page, shipped

**Say:** "Build a 3D product page for <product>. Here's the brief."

```
product-visualization-pipeline   ← the conductor: order, budgets, failure modes
  → blender-pro-workflow         ← production order for the asset
  → blender-modeling/materials/lighting/rendering
  → blender-export               ← glTF, +Y up, applied transforms
  → threejs-asset-pipeline       ← Draco/meshopt/KTX2, GLB size
  → threejs-react-three-fiber    ← viewer component
  → threejs-lighting/loaders/materials
  → gsap-scrolltrigger + gsap-performance   ← one motion idea
  → threejs-performance          ← measure, then fix
  → webapp-testing               ← screenshots at 390/768/1440
```

**Gates (do not skip):**

| Gate | Pass condition |
|---|---|
| Brief | `docs/3d-brief.md` has audience, hero angle, one motion idea |
| Asset | GLB < 2 MB, < 80k triangles, draw calls < 60 |
| Viewer | Poster image, Suspense, clamped DPR, disposed on unmount |
| Motion | `prefers-reduced-motion` renders the final state |
| Budget | `docs/3d-budget.md` filled with measured frame times |

**Shaders or WebGL effects:** add `threejs-shaders` then `threejs-postprocessing` - and only if the scene is already under budget. Post-processing is the last thing added, first thing cut.

---

## 2 · Interface that looks designed

**Say:** "The pricing page looks AI-generated. Fix it." or "Design a landing page for <thing>."

```
frontend-design            ← pick ONE aesthetic direction, name a signature element
  → ui-ux-pro-max          ← optional: palette / font pairing / UX rules for the product type
  → ui-craft               ← mandatory rules + discovery phase
  → ui-craft-minimal | -editorial | -dense-dashboard   ← register, if the brief asks
  → frontend-ui-engineering + tailwind-design-system   ← implementation + tokens
  → react-best-practices / composition-patterns / motion-framer
  → webapp-testing         ← screenshots, not source reading
  → design-critique-loop   ← score /20, fix the 0-rows, max two rounds
  → web-design-guidelines + accessibility-engineering   ← final gates
```

**Why this order matters:** `frontend-design` decides *what it should feel like*; `ui-craft` decides *whether the CSS is defensible*. Skip the first and you get competent generic; skip the second and you get an aesthetic with 11px body text.

**The 16/20 rule** from `design-critique-loop`: ship at 16/20 with no zero rows. Rows are hierarchy, typography, colour, layout systems, signature, states, motion, copy, accessibility, craft.

**Explicit invocation:** `@design-critique-loop` on any screen you already built; `@ui-craft` before building.

---

## 3 · Backend from CRUD to production

**Say:** "Design the backend for <feature>" or "Review this API before we ship it."

```
domain-modeling + codebase-design        ← names, seams, deep modules
  → architecture-patterns                ← clean/hexagonal/DDD, dependency rule
  → microservices-patterns               ← only if you actually need distribution
  → api-and-interface-design + graphql-schema (if GraphQL)
  → fastapi-expert  OR  nodejs-backend-patterns
  → supabase-postgres-best-practices + postgresql-table-design
  → sql-optimization-patterns            ← EXPLAIN before index
  → mongodb-schema-design + mongodb-query-optimizer + mongodb-connection
  → redis-core + redis-connections + redis-semantic-cache
  → auth-implementation-patterns
  → observability-and-instrumentation
  → security-and-hardening + differential-review
  → test-driven-development
```

**Monolith first.** `microservices-patterns` opens with the strangle-fig and decomposition strategies for a reason: the default answer for a new product is a modular monolith. `architecture-patterns` gives you the boundaries without the network hop.

**MERN specifics:** `mongodb` is the router - it decides whether you need schema design, query optimisation or connection tuning, then hands off. Do not skip `mongodb-schema-design` when modelling embed-vs-reference; that decision is the difference between one query and four.

**Python specifics:** `fastapi-expert` covers async SQLAlchemy sessions, Pydantic v2 validators, JWT flows and async tests, with reference files for each. Pair with `supabase-postgres-best-practices` (rules apply to any Postgres, not just Supabase).

---

## 4 · Feature without AI-drift

**Say:** "Implement <feature> properly." or "Plan this change before writing code."

```
spec-driven-development        ← what and why, with an explicit out-of-scope list
  → planning-and-task-breakdown ← atomic tasks, each independently verifiable
  → test-driven-development     ← RED first, discover the project's real test command
  → incremental-implementation  ← one thin slice, commit, verify
  → code-review-and-quality     ← five axes before merge
  → differential-review         ← security/blast-radius view of the diff (Trail of Bits)
  → verification-before-completion  ← evidence, not claims
  → git-workflow-and-versioning + documentation-and-adrs
  → ci-cd-and-automation + shipping-and-launch
```

**The anti-drift rule:** every phase produces an artefact in the repo (`SPEC.md`, task list, tests, review notes, ADR). If a phase leaves no artefact, it did not happen - and the next session cannot tell it happened either.

**For a small bug** you do not need the full chain: `systematic-debugging` → `test-driven-development` → `verification-before-completion`. Three skills, still gated.

---

## 5 · Get hired

**Say:** "My applications get no responses." or "Make my GitHub presentable for internships."

```
github-profile-showcase      ← audit profile + pinned repos, README skeletons, evidence checklist
  → portfolio-case-study-writer  ← problem → constraints → decisions → measured result
  → resume-quantifier            ← find/estimate defensible numbers
  → resume-bullet-writer         ← XYZ/STAR, impact-first
  → tech-resume-optimizer        ← SWE/intern framing, what engineers screen for
  → resume-builder               ← Harvard + r/EngineeringResumes formatting base
  → resume-tailor + resume-ats-optimizer   ← per-posting version + parser check
  → cover-letter-generator
  → linkedin-profile-optimizer
```

**Consistency is the deliverable.** The same project must state the same numbers on GitHub, the resume and LinkedIn. `github-profile-showcase` ends with a checklist that compares all three, because diverging metrics are the fastest way to lose credibility in an interview.

**Per application:** `resume-tailor` produces the tailored version and a change log; `resume-ats-optimizer` scores it against the posting. Keep versions in `applications/<company>/`.

---

## 6 → De-slop what the agent built

**Say:** "This works but it reads like AI wrote it. Clean it up." or "Review this branch like a hostile staff engineer."

```
deslop                        → diff against main: stray comments, defensive noise, any-casts, nesting
  → thermo-nuclear-code-quality-review  → structure: abstraction quality, giant files, code judo
  → grill-me (loads grilling)  → interrogate the plan before rewriting anything
  → create-verification-skill  → generate a project-local harness that drives the real app
  → impeccable | better-interface       → interface audit across hierarchy, type, colour, motion
  → better-ui / better-typography / better-colors / better-motion   → exact values per layer
  → animate | review-animations | improve-animations                → motion with intent
  → design-critique-loop       → score the screen, fix the zero rows
  → verification-before-completion     → evidence, then merge
```

**Order matters:** `deslop` removes the noise so the structural review sees real code; `grill-me` runs before the rewrite so you do not polish the wrong design; verification runs last so every claim is reproducible.

**Narrow cuts:** `@deslop` on a diff, `@thermo-nuclear-code-quality-review` on a branch, `@better-ui` or `@better-typography` on one screen, `@review-animations` on motion only. `impeccable` is the broadest of the design skills and the only one that runs a downloaded engine - see [EVALUATION-REJECTED.md](EVALUATION-REJECTED.md) before first use.

---

## 7 · Archive-footage B&W FX edit + look swaps

**Say:** "Cut this archive footage to the supplied track in the B&W FX style" or "Make a red-type / colour-orbit variant of the approved cut."

```
source-anything (separate repo)  ← credited real footage: research, verify, download, CREDITS.md
  → bw-swap-editing              ← the conductor: clip bank → beat-timed block timeline → engine (blocks, grade,
                                    Skia type canvas, finish) → audio (untouched song, sparse SFX, room-filtered
                                    commentary) → preview at the requested size → approval → single-pass master
  → bw-swap-editing/scripts      ← verify_master.py (atoms/codec/CFR/decode/MD5/EBU R128)
                                    audit_swap.py (shift-0 alignment, change scope, chroma/bars)
                                    make_assets.py (poster + labelled contact sheet)
  → verification-before-completion  ← evidence from the decoded master before saying done
```

**Gates (do not skip):**

| Gate | Pass condition |
|---|---|
| Timeline | contiguous blocks, sum == TOTAL frames, cuts within ±2 frames of the beat grid |
| Preview | the size the reviewer asked for (e.g. 720p only); strip + numbers; approval before any full-size master |
| Sync | A/V offset 0.0 ms, frames at FPS/1 CFR, decoded-audio MD5 identical across masters |
| Loudness | −14.0 LUFS / LRA ≈ 5–6 / true peak ≤ −1.0 dBTP on the delivered AAC (or the brief's target) |
| Swap | non-swapped frames shift 0 vs reference master; swapped frames show the intended change (e.g. chroma 27–108 vs 0.5–3.7; bars neutral) |
| Delivery | a broken local player never changes the codec; masters approved earlier stay byte-identical |

**Single-topic requests:** use `bw-swap-editing` references directly (`engine-components.md` for the renderer, `timeline-and-sync.md` for drift/sync bugs, `audio-craft.md` for commentary drops, `rendering-and-delivery.md` for encode/QC).

---

## Cross-cutting habits

| Situation | Skill |
|---|---|
| The agent claims it's done | `verification-before-completion` |
| Something broke and the fix "looks obvious" | `systematic-debugging` |
| The code works but is hard to change | `codebase-design`, then `improve-codebase-architecture` (explicit only) |
| An interface is dangerous to misuse | `sharp-edges` |
| Slow page, unknown cause | `performance-optimization` → `react-best-practices` → `threejs-performance` (if 3D) |
| New service, no monitoring plan | `observability-and-instrumentation` |
| Shipping tomorrow | `shipping-and-launch` |

## Composing your own chain

1. Pick the **conductor** (the skill that owns ordering): `product-visualization-pipeline`, `design-critique-loop`, or `spec-driven-development`.
2. Add **one authority per layer** - one design skill, one framework skill, one data skill. Two opinions at the same layer produce drift, not quality.
3. End every chain with a **gate**: screenshots, tests, or a measured budget. A chain without a gate is just a longer prompt.

Store the chains you use as project skills (`.opencode/skills/<chain>/SKILL.md`) so they are versioned with the project and take precedence over these global ones.
