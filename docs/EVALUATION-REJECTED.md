# Rejected candidates

Everything below was found, inspected, and rejected. "Rejected" means not installed into the global skill directory - several are excellent work that failed one specific test.

## Rejected on security

### `pbakaus/impeccable` — 444k installs, ~119k stars, Apache-2.0
The strongest design skill found. 24 commands, 50+ reference playbooks, a design vocabulary that genuinely raises output quality. **Rejected because its workflow depends on executing a self-contained binary** (`scripts/impeccable`, a Rust engine shipped/downloaded on first run) for context loading and screenshots. That is a downloaded binary with local execution rights, which this project's rules forbid installing unreviewed. Its instruction-only parts are partially represented in the installed set by `frontend-design`, `ui-craft`, `web-design-guidelines` and `design-critique-loop`.
*If you want it anyway:* install it yourself, review `scripts/impeccable.cmd`, and read its `reference/craft-floor.md` first.

**Status 12 Dec 2026: reinstated as `unslop/impeccable` at the owner's request.** The rejection above still describes the risk accurately; the skill and its launcher are vendored unmodified, so the engine download happens on first run exactly as before. Read `unslop/impeccable/scripts/impeccable` before invoking it, or delete `scripts/` and use the reference playbooks only.

### `shadcn-ui/ui` → `shadcn` — 180k installs, official
Uses `!`npx shadcn@latest info --json`` dynamic shell directives, which execute at load time. `skills.sh` shows **Socket: FAIL** and **Snyk: warn**. The underlying CLI is fine, but a skill that runs commands as a side effect of being loaded is not something to install silently. Rejected; shadcn patterns are covered by `tailwind-design-system` and `ui-craft`.

### `SankaiAI/ats-optimized-resume-agent-skill`
Requires a Python document renderer plus `bin/resume-skill(.cmd)` wrappers and ships `install.ps1` / `install.sh`. Installing it means running an installer and adding Python dependencies (`python-docx` etc.). Overlaps `dabydat/resume-builder-skill` and `resume-tailor` without enough marginal value to justify the install surface. Rejected.

### `lackeyjb/playwright-skill`
45 matches for suspicious patterns (shell helpers, `/tmp` script writing, inline executors), last release v3.0.1, and it duplicates Anthropic's official `webapp-testing`, which is smaller and audited. Rejected.

## Rejected as superseded or overlapping

| Candidate | Installs / stars | Reason |
|---|---|---|
| `freshtechbro/claudedesignskills` → `threejs-webgl`, `react-three-fiber`, `gsap-scrolltrigger` | 5.9k / 4.8k / 3.5k | Older Three.js/R3F API coverage than CloudAI-X's r186 set; GSAP superseded by GreenSock's own skills. Only `motion-framer` kept, because no better Framer Motion skill exists and it is instruction-only. |
| `Impertio-Studio/Three.js-Claude-Skill-Package` | 24 skills | No root `SKILL.md`; skills buried under `skills/source/<group>/<skill>/`; same domain as a fresher pack. |
| `emalorenzo/three-agent-skills` | 2 skills | Two broad "best practices" files vs CloudAI-X's 13 current, topic-scoped skills. |
| `nextlevelbuilder/ui-ux-pro-max` → `design`, `ui-styling`, `brand`, `banner-design`, `slides`, `design-system` | 32–69k each | All read the same data files as the router skill; installing them multiplies descriptions for the same database. Kept `ui-ux-pro-max` only. |
| `supabase/agent-skills` → `supabase` | 387k | Supabase-platform skill (Edge Functions, Realtime, Storage, RLS). The stack here is FastAPI/Postgres/Mongo; kept only `supabase-postgres-best-practices`, which explicitly applies to Postgres anywhere. |
| `cloudflare/skills` (25 skills) | official | Workers/D1/R2/Durable Objects platform guidance. Only `web-perf` was plausible and is covered by `performance-optimization` + `react-best-practices`. |
| `wondelai/skills` → `clean-architecture`, `domain-driven-design`, `system-design`, `ddia-systems` | 6–9k each | Well-written book distillations with self-scoring rubrics. Conceptual checklists rather than executable workflow; overlaps `architecture-patterns`, `microservices-patterns`, `codebase-design`, `domain-modeling`. |
| `jeffallan/claude-skills` → `postgres-pro`, `code-reviewer`, `security-reviewer`, `architecture-designer`, `debugging-wizard`, etc. | 5–24k each | Role-persona skills with thin references. `fastapi-expert` kept because its Pydantic v2/async SQLAlchemy references are concrete; the rest duplicate stronger specialists. |
| `artificialguybr/resume-ats-linkedin-optimizer` | — | Single 180-line skill covering resume + ATS + LinkedIn; the Param Choudhary specialisers are deeper per task. |
| `kesslerio/ultimate-frontend-design-skill`, `joker-of-gotham/chika-frontend-design-skills` | low | Re-implementations of Anthropic's `frontend-design` idea with less authority. |
| `dirnbauer/webconsulting-skills` | 152 skills, 6.3k | Large aggregator containing copies of other packs (vercel, shadcn, mattpocock, gsap) plus TYPO3-specific work. Fork-heavy, no clear ownership of the copied content. |
| `VoltAgent/awesome-agent-skills`, `sickn33/agentic-awesome-skills`, `kodustech/awesome-agent-skills` | 1k–3k skills | Indexes, not skills. Used for discovery only. |

## Rejected as out of scope or too narrow

| Candidate | Reason |
|---|---|
| `mongodb` → `mongodb-natural-language-querying`, `mongodb-mcp-setup`, `mongodb-atlas-stream-processing`, `mongodb-qe-size-estimation` | Require the MongoDB MCP server or Atlas credentials; narrow workflows. Kept the router + schema/query/connection trio. |
| `redis` → `add-agent-memory`, `add-context-gateway`, `add-intent-router`, `add-lens`, `add-redis-iris`, `add-agent-playbooks` | Redis Iris product provisioning: they run `iris ... service create` commands against Redis Cloud. Vendor-specific, not general engineering. |
| `trailofbits/skills` → `dwarf-expert`, `burpsuite-project-parser`, `yara-authoring`, `zeroize-audit`, `constant-time-analysis`, `c-review`, `rust-review`, smart-contract plugins | Excellent, but each needs a specialised target (binaries, Burp projects, Solidity, crypto code). Kept `differential-review` and `sharp-edges`, which apply to any web codebase. |
| `anthropics/skills` → `docx`, `pdf`, `pptx`, `xlsx`, `slack-gif-creator`, `brand-guidelines`, `internal-comms`, `theme-factory` | Document/artefact skills outside the five requested domains. Installed upstream if you need them: `npx skills add anthropics/skills --skill docx`. |
| `mattpocock/skills` → `caveman`, `grill-me`, `wizard`, `let-fate-decide`, `ask-matt`, `zoom-out` | Gimmick or personal-workflow skills. Fun, not production procedure. **`grill-me` (+ its `grilling` engine) reinstated 12 Dec 2026 as `unslop/grill-me` and `unslop/grilling` at the owner's request** — the interview does catch design drift early. |
| `gsap-plugins`, `gsap-utils`, `gsap-frameworks`; `threejs-geometry`, `threejs-textures`; `blender-cameras`, `blender-animation`, `blender-uv-texturing` | **Not** rejected for quality - excluded to keep the advertised description list near 3.5k tokens. All are available upstream and can be added with `robocopy` from a fresh clone. |

## Duplicates resolved inside the installed set

Choosing one of two overlapping skills is a rejection too:

| Kept | Dropped duplicate | Tie-breaker |
|---|---|---|
| `superpowers/systematic-debugging` | `addyosmani/debugging-and-error-recovery` | Superpowers' 4-phase discipline is more specific; Addy's was near-identical in intent |
| `addyosmani/test-driven-development` | `superpowers/test-driven-development`, `mattpocock/tdd` | Addy's includes stack discovery + anti-rationalisation table; one TDD skill is enough |
| `CloudAI-X/threejs-react-three-fiber` | `freshtechbro/react-three-fiber` | r186 / R3F 9.8 / drei 10.7 |
| `greensock/gsap-scrolltrigger` | `freshtechbro/gsap-scrolltrigger` | Official vendor skill |
| `ui-craft` (instruction-only) | `pbakaus/impeccable` | No binary execution |
| `supabase-postgres-best-practices` | `wshobson/postgresql-table-design` (kept both) | Complementary: Supabase = rules anywhere; wshobson = DDL/type decisions, so both kept |
