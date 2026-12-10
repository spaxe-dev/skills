# OpenCode Skill Arsenal

A curated, security-reviewed library of **88 agent skills** for OpenCode, built for a 3D / frontend / backend / career workflow. Every skill was downloaded, read, scored and audited before it was installed — nothing here was added because a list said it was popular.

```
3d/                    24   Three.js r186 · R3F · GLSL · GSAP (official) · Blender
frontend/              17   design direction · anti-slop UI · React/Next perf · Tailwind · TS · Playwright
backend/               21   MongoDB · Postgres · Redis (all official) · FastAPI · architecture · GraphQL
resume-career/         10   ATS · bullets · metrics · tailoring · LinkedIn · portfolio · GitHub
engineering-practices/ 16   TDD · review · debugging · git · CI/CD · ADRs · security · launch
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
git clone https://github.com/<you>/opencode-skill-arsenal.git
cd opencode-skill-arsenal
powershell -ExecutionPolicy Bypass -File scripts\install.ps1
```

The installer never overwrites an existing skill ID and never runs anything from the skills themselves.

## How skills activate (read this once)

A skill is **not** injected into every prompt. At each model step OpenCode sends only the skill's **ID + name + description** (roughly 30–70 tokens each). The full `SKILL.md` body is loaded only when:

1. the model decides the description matches the task and calls the `skill` tool, or
2. you invoke it explicitly.

With 88 skills that is roughly **3.5k tokens of descriptions per step** — small against a 1M context, but not free. See [Token cost](#token-cost) for how to trim.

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

## The five chains (what this library is actually for)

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

## What was selected, and why

Full catalogue with install counts: [docs/SKILLS.md](docs/SKILLS.md). Scoring and rejections: [docs/EVALUATION.md](docs/EVALUATION.md).

The selection rule was **authority first, adoption second, depth third**:

- **Vendor-official** where a vendor maintains one: GSAP (`greensock/gsap-skills`, 8 skills, 808k installs), MongoDB (4), Redis (4), Supabase/Postgres (1), Apollo (1), Vercel (4), Anthropic (2).
- **Named professionals** where no official skill exists: Addy Osmani's `agent-skills` (web-perf + lifecycle), Paul Bakaus-derived design discipline via `educlopez/ui-craft` (instruction-only fork, no binary), Matt Pocock's `codebase-design`/`domain-modeling`, Trail of Bits security review.
- **Specialist packs with current versions**: CloudAI-X Three.js targets r186 / R3F 9.8 / drei 10.7 and ships a "Common Mistakes" section per skill — that currency is why it beat larger, older 3D packs.
- **Career**: `dabydat/resume-builder-skill` (Harvard + r/EngineeringResumes references) plus Param Choudhary's 8 specialisers, each with a distinct job.
- **Three authored workflow skills** fill gaps no upstream skill covered well: `product-visualization-pipeline`, `design-critique-loop`, `github-profile-showcase`.

## What was rejected

12 notable rejections, with reasons in [docs/EVALUATION-REJECTED.md](docs/EVALUATION-REJECTED.md):

- **`pbakaus/impeccable`** (444k installs, superb content) — its workflow requires executing a self-contained binary that is downloaded on first run. Rejected on the "no unreviewed binaries" rule.
- **`shadcn-ui/ui` `shadcn`** (180k installs, official) — Socket audit `FAIL`, Snyk `warn`; contains `` !`npx shadcn@latest info --json` `` shell directives.
- **`SankaiAI/ats-optimized-resume-agent-skill`** — needs a Python renderer plus `install.ps1`/`install.sh`; would have required installing dependencies.
- Plus: superseded 3D packs, persona-only role skills, vendor product-provisioning skills, book-summary frameworks, and gimmick skills.

## Token cost

| Situation | Approx. cost per step |
|---|---|
| All 88 descriptions advertised | ~3.5k tokens (prompt-cached after the first step) |
| One skill loaded | +1–4k tokens, once |
| Skill + its references | +3–15k tokens, on demand |

To shrink the advertised list, either set `metadata.opencode/autoinvoke: false` in the front matter of skills you only want to call explicitly, or deny patterns in `permissions` as shown above. Deleting a directory removes the skill entirely — the descriptions stop being sent.

Recommended trim if you mostly do frontend: drop `blender-*` (7), `redis-*` beyond `redis-core`, and the three `ui-craft-*` variants; that removes ~11 descriptions and keeps every capability reachable by `@id`… at the cost of auto-discovery for those IDs.

## Repository layout

```
<category>/<skill-id>/SKILL.md     the skill
<category>/<skill-id>/references/  optional depth, loaded on demand
<category>/<skill-id>/scripts/     optional helpers (reviewed, never auto-run)
docs/SKILLS.md                     full catalogue (88 rows)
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

Each skill keeps its upstream `license` field where one was present. Origins are recorded per skill in `manifest.json` and summarised in [NOTICE.md](NOTICE.md). The three authored skills and the repository scaffolding are MIT (see [LICENSE](LICENSE)).

Front matter was normalised on install: Claude-only `allowed-tools` keys were removed, weak descriptions were rewritten for OpenCode's description-driven discovery, and one broken upstream link in `ui-craft` was repaired (the example file was copied in). No instruction bodies were otherwise edited.
