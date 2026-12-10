# Research report

**Date:** 10 December 2026
**Target:** OpenCode v2.5.1 on Windows 11, global skills at `C:\Users\aadit\.config\opencode\skills`
**Outcome:** 88 skills installed from 18 upstream repositories + 3 authored skills.

---

## 1. Method

1. **Confirm the harness.** Read the OpenCode skills documentation (`https://opencode.ai/docs/skills`) rather than assuming Claude's paths: global discovery is `~/.config/opencode/skills` with `~/.claude/skills` and `~/.agents/skills` as compatibility sources; a directory containing `SKILL.md` is one skill; the ID is the directory name.
2. **Discover.** 81 search queries across Tavily (web, `skills.sh`-scoped, X/Twitter, Reddit), plus direct reads of `skills.sh` pack pages and GitHub repos.
3. **Clone, don't trust.** 25 repositories cloned shallow. Every candidate was read from disk: `SKILL.md` front matter, instruction bodies, reference files, and scripts.
4. **Quantify adoption.** Install counts from `skills.sh` (the Vercel-run registry that aggregates installs across Claude Code, Cursor, Codex, Gemini CLI and others) plus GitHub stars and last-push dates.
5. **Audit.** Pattern scan of all text and scripts (see [SECURITY.md](SECURITY.md)), file-type inventory, link integrity check.
6. **Stage → validate → install.** A build script (`manifest.json` + `build.ps1`) copied each skill, normalised front matter, and failed the build on a missing description, duplicate ID or broken relative link. Only a fully green build was installed.

## 2. Sources consulted

| Source | Use |
|---|---|
| `skills.sh` (+ `/official`, `/audits`, per-pack pages) | install counts, pack composition, third-party security audit verdicts (Gen Agent Trust Hub, Socket, Snyk) |
| `github.com/anthropics/skills` | official reference skills (`frontend-design`, `webapp-testing`) |
| `github.com/vercel-labs/agent-skills` | React/Next performance, composition, view transitions, web interface guidelines |
| `github.com/addyosmani/agent-skills` | lifecycle engineering practice (26 skills, anti-rationalisation tables) |
| `github.com/obra/superpowers` | debugging/verification discipline (via `skills.sh`, 4.3M installs) |
| `github.com/mattpocock/skills` | deep-module design vocabulary, domain modelling |
| `github.com/greensock/gsap-skills` | official GSAP |
| `github.com/CloudAI-X/threejs-skills` | current Three.js r186 set |
| `github.com/roble3/cc-blender-skill` | Blender production workflow |
| `github.com/mongodb/agent-skills`, `redis/agent-skills`, `supabase/agent-skills`, `apollographql/skills` | official data-layer skills |
| `github.com/wshobson/agents` | Postgres table design, SQL optimisation, architecture/microservices, auth, Node, Tailwind, TypeScript |
| `github.com/jeffallan/claude-skills` | `fastapi-expert` (Pydantic v2 / async SQLAlchemy) |
| `github.com/trailofbits/skills` | differential security review, sharp-edge API analysis |
| `github.com/educlopez/ui-craft` | design-engineering playbook + 36 references (OpenCode-native variant) |
| `github.com/nextlevelbuilder/ui-ux-pro-max-skill` | searchable style/palette/font/UX database |
| `github.com/paramchoudhary/resumeskills`, `dabydat/resume-builder-skill` | career specialisers, Harvard/EngineeringResumes base |
| X / Reddit / Hacker News commentary | qualitative signal: which skills practitioners actually keep installed |

### Signal from practitioners (not just install counts)

- Ethan Mollick and multiple frontend engineers on X singled out Anthropic's `frontend-design` for ending "purple gradient and Arial tyranny" — corroborated by 1.2M installs and three passing audits.
- r/ClaudeAI "I tested 30+ community skills for a week" and r/ClaudeCode threads converged on Superpowers for TDD/debugging, and on Addy Osmani's pack for review/verification discipline. Superpowers threads also document the main objection — heavy process overhead on small tasks — which is why only its debugging and verification skills were taken, not the full 15.
- Snyk's "Top 8 Claude Skills for 3D" and its ToxicSkills research informed both the 3D shortlist and the security criteria (they found prompt injection in a large share of sampled skills).

## 3. What was inspected (shortlist before selection)

| Candidate pack | Skills | Verdict |
|---|---|---|
| anthropics/skills | 21 | 2 kept (`frontend-design`, `webapp-testing`); document/media skills out of scope |
| vercel-labs/agent-skills | 9 | 4 kept (react-best-practices, composition-patterns, react-view-transitions, web-design-guidelines) |
| addyosmani/agent-skills | 26 | 13 kept, 1 rejected (duplicate debugging) |
| obra/superpowers | 15 | 2 kept (systematic-debugging, verification-before-completion) |
| mattpocock/skills | 57 | 3 kept |
| greensock/gsap-skills | 8 | 5 kept |
| CloudAI-X/threejs-skills | 13 | 11 kept, 2 dropped for overlap |
| Three.js-Claude-Skill-Package | 24 | rejected (structure + older API) |
| freshtechbro/claudedesignskills | 90 SKILL.md | 1 kept (`motion-framer`), rest superseded |
| emalorenzo/three-agent-skills | 2 | rejected (superseded) |
| roble3/cc-blender-skill | 31 | 7 kept |
| mongodb/agent-skills | 11 | 4 kept |
| redis/agent-skills | 19 | 4 kept |
| supabase/agent-skills | 3 | 1 kept |
| apollographql/skills | 15 | 1 kept |
| wshobson/agents | 185 | 8 kept |
| jeffallan/claude-skills | 72 | 1 kept |
| trailofbits/skills | 99 | 2 kept |
| educlopez/ui-craft | 30 | 4 kept |
| nextlevelbuilder/ui-ux-pro-max | 19 | 1 kept (router + data) |
| paramchoudhary/resumeskills | 22 | 8 kept |
| dabydat/resume-builder-skill | 1 | kept |
| SankaiAI/ats-optimized-resume-agent-skill | 2 | rejected (installer + deps) |
| pbakaus/impeccable | 1 (+50 refs) | rejected (downloads/executes a binary) |
| shadcn-ui/ui `shadcn` | 1 | rejected (Socket FAIL, dynamic shell) |
| cloudflare/skills | 25 | rejected (platform-specific, overlapping) |
| wondelai/skills | 66 | rejected (book summaries with scoring rubrics) |

## 4. Selection rule

A skill made the cut only if all four were true:

1. **It encodes a procedure**, not an aspiration. Numbered gates, checklists, decision tables, worked examples.
2. **It is current for the stack it claims.** Three.js r186 vs r150-era; Pydantic v2; Tailwind v4; Next App Router. Outdated API guidance is the single most expensive kind of bad skill.
3. **It has an owner who would notice breakage.** Vendor T&O or a named practitioner with a public profile, recent pushes.
4. **It is safe to install.** Markdown and reviewed scripts only; no dynamic shell directives, no downloaded binaries, no credential access.

Popularity alone never qualified — several 100k+ install skills were rejected, and several 3k-install skills were taken (Blender, Trail of Bits) because the instruction quality was higher.

## 5. Limitations

- Install counts measure adoption, not correctness; they are reported as evidence, never as the ranking.
- Security auditing was static (patterns + manual reading of every script). No dynamic sandboxing was performed, and no upstream script was executed.
- Freshness is a snapshot: skills targeting fast-moving APIs (Three.js, Next.js, Tailwind) will drift. Re-run `scripts/verify.ps1` monthly and re-pull upstream.
- `ui-ux-pro-max` ships ~2.4 MB of CSV/JSON data; it is the one heavy skill, installed for its palette/font/UX lookups.
