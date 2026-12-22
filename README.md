# skills

A curated, security-reviewed library of **135 agent skills** for OpenCode, plus **59 upstream pstack workflows** for engineering practice. The curated collection (134 skills plus the authored `bw-swap-editing`, added 22 Dec 2026) was downloaded, read, scored and audited before installation. The pstack pack is retained as an upstream collection at the owner's request.

```
3d/                    24   Three.js r186 · R3F · GLSL · GSAP (official) · Blender
frontend/              17   design direction · anti-slop UI · React/Next perf · Tailwind · TS · Playwright
backend/               21   MongoDB · Postgres · Redis (all official) · FastAPI · architecture · GraphQL
resume-career/         10   ATS · bullets · metrics · tailoring · LinkedIn · portfolio · GitHub
engineering-practices/ 16   TDD · review · debugging · git · CI/CD · ADRs · security · launch
video/                  1   archive-footage B&W FX editing + look-swap variants · timeline, render, master QC
unslop/                46   de-slop diffs · thermo-nuclear review · interface + motion craft · design vocabulary
pstack/                 59   engineering principles and rigorous task workflows from pstack
```

Each skill is a directory with a `SKILL.md` (YAML front matter + instructions) and, where the upstream shipped them, its `references/`, `scripts/` and examples.

---

## Install

The library is already installed on this machine at the OpenCode global skill path:

```
C:\Users\<you>\.config\opencode\skills\
```

OpenCode discovers `~/.config/opencode/skills/**/SKILL.md` automatically. To install from a fresh clone:

```powershell
git clone https://github.com/spaxe-dev/skills.git
cd skills
powershell -ExecutionPolicy Bypass -File scripts\install.ps1
```

The installer never overwrites an existing skill ID and never runs anything from the skills themselves.

## How skills activate (read this once)

A skill is **not** injected into every prompt. At each model step OpenCode sends only the skill's **ID + name + description**. The full `SKILL.md` body is loaded only when:

1. the model decides the description matches the task and calls the `skill` tool, or
2. you invoke it explicitly.

Measured on this library: **~9.2k tokens of descriptions per step** (~0.9% of a 1M context). Prompt caching makes that cheap after the first step — at this model's cache-read rate it is roughly $0.00003 per step — but it is not zero, and it grows with every skill you add. See [Token cost](#token-cost) for the levers.

### Invoke explicitly

| What you type | What happens |
|---|---|
| `@ui-craft build the pricing page` | Loads `ui-craft` before answering |
| `use the threejs-shaders skill to write a caustics effect` | Model loads it by name |
| `@design-critique-loop review this screen` | Runs the full loop |
| *nothing* — "make this dashboard not look AI-generated" | Description matches, model loads `ui-craft` + `design-critique-loop` on its own |

`@skill-id` is the reliable path; the ID is the directory name, not the display name. If a skill misbehaves in one project, deny it for that project:

```jsonc
// .opencode/opencode.json — project-level
{
  "permissions": [
    { "action": "skill", "resource": "*", "effect": "allow" },
    { "action": "skill", "resource": "ui-craft-*", "effect": "deny" }
  ]
}
```

## The seven chains (what this library is actually for)

Skills are most useful **chained**. These are the sequences that matter; full detail in [docs/WORKFLOWS.md](docs/WORKFLOWS.md).

**1 · Ship a 3D product page**
`product-visualization-pipeline` → `blender-pro-workflow` → `blender-export` → `threejs-asset-pipeline` → `threejs-react-three-fiber` → `gsap-scrolltrigger` → `threejs-performance`

**2 · Make an interface look designed**
`frontend-design` (direction) → `ui-craft` (+ `ui-craft-minimal` / `-editorial` / `-dense-dashboard`) → build → `webapp-testing` (screenshots) → `design-critique-loop` (score → fix) → `web-design-guidelines` + `accessibility-engineering` (gates)

**3 · Raise a backend from CRUD to production**
`domain-modeling` + `codebase-design` → `architecture-patterns` → `fastapi-expert` or `nodejs-backend-patterns` → `supabase-postgres-best-practices` / `postgresql-table-design` → `mongodb-schema-design` → `redis-core` → `auth-implementation-patterns` → `observability-and-instrumentation` → `security-and-hardening`

**4 · Build a feature without the AI-drift**
`spec-driven-development` → `planning-and-task-breakdown` → `test-driven-development` → `incremental-implementation` → `code-review-and-quality` → `differential-review` → `verification-before-completion` → `shipping-and-launch`

**5 · Get hired**
`github-profile-showcase` → `portfolio-case-study-writer` → `resume-quantifier` → `resume-bullet-writer` → `tech-resume-optimizer` → `resume-tailor` + `resume-ats-optimizer` → `cover-letter-generator` → `linkedin-profile-optimizer`

**6 · De-slop what the agent just built**
`deslop` (diff hygiene) → `thermo-nuclear-code-quality-review` (structure) → `grill-me` (interrogate the plan) → `create-verification-skill` (prove it works) → `impeccable` or `better-interface` (visual craft) → `design-critique-loop` (score it) → `verification-before-completion` (gate)

**7 · Cut real archive footage into a B&W FX film (and its look variants)**
`source-anything` (separate repo: find, verify, download and credit real footage) → `bw-swap-editing` (timeline, blocks, type, grade, audio, previews, master renders) → `verification-before-completion` (delivery gates)

## What was selected, and why

Full catalogue with install counts: [docs/SKILLS.md](docs/SKILLS.md). Scoring and rejections: [docs/EVALUATION.md](docs/EVALUATION.md).

The selection rule was **authority first, adoption second, depth third**:

- **Vendor-official** where a vendor maintains one: GSAP (`greensock/gsap-skills`, 8 skills, 808k installs), MongoDB (4), Redis (4), Supabase/Postgres (1), Apollo (1), Vercel (4), Anthropic (2).
- **Named professionals** where no official skill exists: Addy Osmani's `agent-skills` (web-perf + lifecycle), Paul Bakaus-derived design discipline via `educlopez/ui-craft` (instruction-only fork, no binary), Matt Pocock's `codebase-design`/`domain-modeling`, Trail of Bits security review.
- **Specialist packs with current versions**: CloudAI-X Three.js targets r186 / R3F 9.8 / drei 10.7 and ships a "Common Mistakes" section per skill — that currency is why it beat larger, older 3D packs.
- **Career**: `dabydat/resume-builder-skill` (Harvard + r/EngineeringResumes references) plus Param Choudhary's 8 specialisers, each with a distinct job.
- **Four authored workflow skills** fill gaps no upstream skill covered well: `product-visualization-pipeline`, `design-critique-loop`, `github-profile-showcase`, and `bw-swap-editing` (added 22 Dec 2026 — a general method for archive-footage B&W FX editing and look-swap variants: timeline/sync math, engine components, typography, audio, rendering, master QC; distilled from the SEVEN. fan-edit project, which is kept as a separate worked-example case study).
- **Anti-slop pack** (added 12 Dec 2026 from [The Coding Sloth's "Useful AI Skills That'll Clean Your Slop"](https://www.youtube.com/watch?v=e4fd9cG3N2Q)): `cursor/plugins` team kit, `cloudflare/oxlint-config`, Matt Pocock's `grill-me`/`grilling`, Jakub Krehel's `better-*` interface pack, Emil Kowalski's motion pack, and `pbakaus/impeccable` — kept together under `unslop/` because they are one workflow, not five separate domains.
- **Pstack engineering pack** (added 12 Dec 2026 from [backnotprop/pstack](https://github.com/backnotprop/pstack)): 59 portable workflows and principles; the pack retains its upstream MIT license.

## What was rejected

12 notable rejections, with reasons in [docs/EVALUATION-REJECTED.md](docs/EVALUATION-REJECTED.md):

- **`pbakaus/impeccable`** (444k installs, superb content) — its workflow requires executing a self-contained binary that is downloaded on first run, which the "no unreviewed binaries" rule forbids. **Reversed on 12 Dec 2026 at the owner's request:** `impeccable` now ships in `unslop/` together with its launcher, which still downloads the engine on first run. Review `scripts/impeccable` before first use.
- **`shadcn-ui/ui` `shadcn`** (180k installs, official) — Socket audit `FAIL`, Snyk `warn`; contains `` !`npx shadcn@latest info --json` `` shell directives.
- **`SankaiAI/ats-optimized-resume-agent-skill`** — needs a Python renderer plus `install.ps1`/`install.sh`; would have required installing dependencies.
- Plus: superseded 3D packs, persona-only role skills, vendor product-provisioning skills, book-summary frameworks, and gimmick skills.

Two of the rejected "gimmick" candidates were also reinstated on 12 Dec 2026: `grill-me` (plus `grilling`, which does the actual interview) and the `cursor/plugins` review skills.

## Token cost

| Situation | Measured cost |
|---|---|
| Original 134-skill collection advertised, every model step | **~13k tokens** (prompt-cached after step 1) |
| One skill body loaded | +1–4k tokens, once |
| Skill + its `references/` | +3–15k tokens, on demand |

The original 134 skills with rich descriptions are the price of good auto-activation; the pstack pack adds more descriptions. The 46-skill `unslop/` category accounts for ~3.4k of those tokens; if you only want the design half, keep `unslop/` and delete `3d/`. Three levers, cheapest first:

**1 · Delete a category you don't use** — the largest single saving, and it removes dead weight rather than degrading trigger quality:

```powershell
$s = "$env:USERPROFILE\.config\opencode\skills"
Remove-Item "$s\3d\blender-*" -Recurse     # 7 skills, ~700 tokens
Remove-Item "$s\frontend\ui-craft-minimal","$s\frontend\ui-craft-editorial","$s\frontend\ui-craft-dense-dashboard" -Recurse
```

**2 · Trim descriptions to a cap** — keeps every skill loadable by `@id`, shortens what is advertised:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\trim-descriptions.ps1 -DryRun
powershell -ExecutionPolicy Bypass -File scripts\trim-descriptions.ps1 -MaxChars 220
```

**3 · Hide a skill from auto-invocation** — it stays registered and loadable by ID, but its description is not sent:

```yaml
metadata:
  opencode/autoinvoke: false
```

Do **not** trim descriptions of the skills you rely on for auto-activation (`ui-craft`, `frontend-design`, `threejs-*`, `fastapi-expert`, `resume-tailor`); a description that no longer names its triggers is a skill that never fires.

## Repository layout

```
<category>/<skill-id>/SKILL.md     the skill
<category>/<skill-id>/references/  optional depth, loaded on demand
<category>/<skill-id>/scripts/     optional helpers (reviewed, never auto-run)
docs/SKILLS.md                     full catalogue (135 curated + 59 pstack rows)
docs/EVALUATION.md                 scorecard + per-category rankings
docs/EVALUATION-REJECTED.md        rejected candidates and why
docs/RESEARCH.md                   how the search was done, what was inspected
docs/SECURITY.md                   audit method + findings
docs/VERIFICATION.md               discovery proof on this machine
docs/WORKFLOWS.md                  the five chains in detail
manifest.json                      machine-readable inventory + provenance
scripts/install.ps1                install into OpenCode's global dir
scripts/verify.ps1                 re-validate structure, IDs, links
```

## Provenance and licences

Each skill keeps its upstream `license` field where one was present. Origins are recorded per skill in `manifest.json` and summarised in [NOTICE.md](NOTICE.md). The authored skills (`product-visualization-pipeline`, `design-critique-loop`, `github-profile-showcase`, `bw-swap-editing`) and the repository scaffolding are MIT (see [LICENSE](LICENSE)).

Front matter was normalised on install: Claude-only `allowed-tools` keys were removed, weak descriptions were rewritten for OpenCode's description-driven discovery, and one broken upstream link in `ui-craft` was repaired (the example file was copied in). No instruction bodies were otherwise edited.
