# Third-party notice

This repository redistributes skills written by other people. Each skill directory keeps its upstream `license` field when one existed. Origins and upstream paths are recorded per skill in [`manifest.json`](manifest.json) (fields: `origin`, `upstream_path`, `installs`).

Nothing here is relicensed. If an upstream licence is stricter than MIT, that skill's own licence governs its directory.

## Upstream sources

| Source | Skills used | Licence (as published) |
|---|---|---|
| github.com/anthropics/skills | `frontend-design`, `webapp-testing` | see upstream `LICENSE.txt` per skill |
| github.com/vercel-labs/agent-skills | `react-best-practices`, `composition-patterns`, `react-view-transitions`, `web-design-guidelines` | MIT |
| github.com/addyosmani/agent-skills | 13 engineering-practice skills | MIT |
| github.com/obra/superpowers | `systematic-debugging`, `verification-before-completion` | MIT |
| github.com/Steve-McKinnon / via skills.sh `mattpocock/skills` | `codebase-design`, `domain-modeling`, `improve-codebase-architecture` | MIT |
| github.com/greensock/gsap-skills | `gsap-core`, `-timeline`, `-scrolltrigger`, `-react`, `-performance` | MIT |
| github.com/CloudAI-X/threejs-skills | 11 Three.js skills | MIT (see upstream) |
| github.com/roble3/cc-blender-skill | 7 Blender skills | see upstream |
| github.com/mongodb/agent-skills | `mongodb`, `-schema-design`, `-query-optimizer`, `-connection` | see upstream |
| github.com/redis/agent-skills | `redis-core`, `-connections`, `-semantic-cache`, `-security` | see upstream |
| github.com/supabase/agent-skills | `supabase-postgres-best-practices` | see upstream |
| github.com/apollographql/skills | `graphql-schema` | MIT (see upstream) |
| github.com/wshobson/agents | `postgresql-table-design`, `sql-optimization-patterns`, `architecture-patterns`, `microservices-patterns`, `auth-implementation-patterns`, `nodejs-backend-patterns`, `tailwind-design-system`, `typescript-advanced-types` | see upstream |
| github.com/jeffallan/claude-skills | `fastapi-expert` | MIT |
| github.com/trailofbits/skills | `differential-review`, `sharp-edges` | see upstream (AGPL/MIT mix per plugin) |
| github.com/educlopez/ui-craft | `ui-craft`, `ui-craft-minimal`, `-editorial`, `-dense-dashboard` | see upstream |
| github.com/nextlevelbuilder/ui-ux-pro-max-skill | `ui-ux-pro-max` (+ data files) | see upstream |
| github.com/freshtechbro/claudedesignskills | `motion-framer` | MIT |
| github.com/paramchoudhary/resumeskills | 8 resume/career skills | see upstream |
| github.com/dabydat/resume-builder-skill | `resume-builder` | see upstream |
| github.com/cursor/plugins | `deslop`, `thermo-nuclear-code-quality-review`, `create-verification-skill` | MIT (per plugin) |
| github.com/cloudflare/oxlint-config | `migrate-oxlint-config` | Apache-2.0 |
| github.com/mattpocock/skills | `grill-me`, `grilling` | MIT |
| github.com/jakubkrehel/skills | 17 interface skills (`better-*`, `interface-review`, `break`, `variant`, …) | MIT |
| github.com/emilkowalski/skills | 22 interface and motion skills (`animate`, `review-animations`, `apple-design`, …) | MIT |
| github.com/pbakaus/impeccable | `impeccable` (+ `reference/`, `scripts/`) | Apache-2.0 |

## Original work in this repository

MIT, © 2026 (see [LICENSE](LICENSE)):

- `3d/product-visualization-pipeline`
- `frontend/design-critique-loop`
- `resume-career/github-profile-showcase`
- `video/bw-swap-editing` (added 22 Dec 2026)
- repository scaffolding: `README.md`, `docs/`, `scripts/`, `manifest.json`

## Modifications made to upstream skills

To make foreign skills behave correctly under OpenCode's discovery model, the following non-content changes were applied at install time (documented in `docs/VERIFICATION.md`):

1. Removed Claude-only `allowed-tools` front-matter keys (OpenCode does not consume them; leaving them invites the agent to believe it has permissions it does not have).
2. Rewrote 20 descriptions that were too short to trigger reliably (e.g. `resume-tailor` was 73 characters). Instruction bodies were not touched.
3. Repaired one broken upstream link in `ui-craft` (`../../examples/animation-storyboard.md` → `examples/animation-storyboard.md`, with the example file copied in).
4. Dropped demo applications and test suites that shipped inside two skills (`motion-framer`, `ui-ux-pro-max`) to keep the install lean.
5. `unslop/` additions (12 Dec 2026): removed `allowed-tools` from `impeccable`, rewrote its hard-coded `.opencode/skills/impeccable/` paths to `<skill-base-dir>/` so the skill works from any install location, copied the `claude-code.md` adapter into `create-verification-skill/reference/` (its upstream link pointed outside the skill), and repaired one upstream `U+FFFD` in `break-ui`. No instruction bodies were otherwise edited.

`unslop/impeccable` is included at the owner's request even though the library's own rule rejected it for shipping a launcher that downloads a Rust engine on first run (see `docs/EVALUATION-REJECTED.md`). Its `scripts/` directory is vendored unmodified; review `scripts/impeccable` (`scripts/impeccable.cmd` on Windows) before first use, or delete `scripts/` and use the skill for its `reference/` playbooks only.

If you re-pull upstream, expect to re-apply these. `scripts/verify.ps1` catches broken links and missing descriptions after an update.

| github.com/backnotprop/pstack | 59 portable pstack engineering skills; the existing `create-verification-skill` entry is shared (upstream revision `94ebba6275c36a116d99b2057deb94ae8123bcd4`) | MIT (see `pstack/LICENSE`) |
