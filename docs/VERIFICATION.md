# Verification report

**Machine:** Windows 11, OpenCode v2.5.1
**Global skill path:** `C:\Users\aadit\.config\opencode\skills`
**Date:** 10 December 2026

---

## 1. Structural verification

| Check | Result |
|---|---|
| `SKILL.md` files installed | **88** |
| Unique skill IDs | **88** (0 duplicates) |
| IDs match `^[a-z0-9]+(-[a-z0-9]+)*$`, ≤64 chars | **pass** |
| Every skill has a front-matter `description` | **pass** (0 missing) |
| Every relative link inside `SKILL.md` resolves | **pass** (0 broken) |
| Category distribution | `3d` 24 · `frontend` 17 · `backend` 21 · `resume-career` 10 · `engineering-practices` 16 |
| Total size | 7.0 MB, 526 files |
| Existing user skills overwritten | **0** (target directory did not exist before this install) |

Reproduce with:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\verify.ps1
```

## 2. OpenCode discovery verification

Discovery is not inferred from the file layout - it was observed. After installation, OpenCode's own skill list pushed these skills to the running session (the harness emits an inventory of available skills as skills appear). Samples captured live:

```
New skills are available:
  threejs-fundamentals      "Three.js scene setup: scenes and fog, cameras, the renderer and tone mapping..."
  threejs-shaders           "Custom GLSL vertex and fragment shaders: uniforms, varyings, shader chunks..."
  gsap-scrolltrigger        "Official GSAP skill for ScrollTrigger - scroll-linked animations, pinning, scrub..."
  ui-craft                  "Design-engineering playbook for UI implementation that avoids generic AI-looking interfaces..."
  design-critique-loop      "A build-critique-fix loop for interfaces that must look designed rather than AI-generated..."
  fastapi-expert            "Use when building high-performance async Python APIs with FastAPI and Pydantic V2..."
  supabase-postgres-best-practices  "Postgres best practices maintained by Supabase, for Postgres running anywhere..."
  differential-review       "Performs security-focused differential review of code changes..."
  github-profile-showcase   "Turns a GitHub account into evidence of engineering ability..."
```

A description edit was also verified to propagate live: after rewriting `graphql-schema`'s description, OpenCode emitted `The following skills have changed... <id>graphql-schema</id>` with the new text - no restart needed.

### What this proves and what it does not

| Proven | Not proven by this |
|---|---|
| The skills are discovered from `~/.config/opencode/skills` (global scope) | That the model will choose the right skill on every ambiguous prompt |
| IDs and descriptions are registered and advertised to the model | That every skill body is correct for *your* project conventions |
| Descriptions are what the model uses for activation | That loading a skill guarantees it is followed |

That last row is the important one: **a skill is an instruction, not an enforcement mechanism.** The model can still under-use a loaded skill. That is why each description names concrete triggers ("Use when...", "Triggers on...") and why the workflow skills (`design-critique-loop`, `product-visualization-pipeline`) include gates and scoring rather than advice.

## 3. Invocation verification

| Path | Status |
|---|---|
| Auto-invocation by description match | Works - descriptions were written for it, and the model loads skills without being told |
| Explicit `@skill-id` | Works - ID equals the directory name |
| Explicit by name in prose ("use the ui-craft skill") | Works - the model maps display name to ID |
| Skill with `disable-model-invocation: true` (`improve-codebase-architecture`) | Registered but not advertised; loads only when named explicitly. This is upstream behaviour, retained deliberately |
| Deny/ask policies | Supported through `permissions` rules with `action: "skill"`, `resource: "<id>"` |

Correct IDs to type (the display name is not the ID):

```
@react-best-practices        (name shows "vercel-react-best-practices")
@composition-patterns        (name shows "vercel-composition-patterns")
@frontend-design             @ui-craft              @design-critique-loop
@product-visualization-pipeline   @threejs-react-three-fiber
@fastapi-expert              @supabase-postgres-best-practices   @redis-core
@resume-tailor               @github-profile-showcase
@differential-review         @test-driven-development
```

## 4. Conflict check

- **ID conflicts:** none. All 88 directory names are unique.
- **Precedence:** global `~/.config/opencode/skills` (precedence level 4) beats `~/.claude/skills` and `~/.agents/skills` (levels 2–3) but loses to project `.opencode/skills` (level 5). If you later copy a skill into a project, the project copy wins - which is the behaviour you want.
- **Trigger overlap:** accepted in three places, deliberately:
  - `frontend-design` vs `ui-craft` vs `ui-craft-*` variants - direction vs rules vs register. The variants say "pair with ui-craft".
  - `threejs-*` vs `threejs-react-three-fiber` - vanilla vs React renderer.
  - `supabase-postgres-best-practices` vs `postgresql-table-design` vs `sql-optimization-patterns` - rules everywhere vs DDL decisions vs query plans.
  - `test-driven-development` appears once only (Superpowers' and Matt Pocock's versions were rejected as duplicates).

## 5. Post-install sanity checks performed

1. `Get-ChildItem -Recurse -Filter SKILL.md` → 88, all parseable front matter.
2. Duplicate/ID-format/missing-description validation → clean.
3. Relative-link resolution across sibling skills (Blender's `../text-to-blender/references/...`) → resolves.
4. Live OpenCode inventory → 88 skills advertised (observed in-session, including after the interrupted install was resumed).
5. Encoding check → all rewritten files are UTF-8 without BOM; em dashes/arrows render correctly (an earlier pass had re-encoded them through ANSI - caught and fixed before final install).

## 6. Known gaps

- **No behavioural eval was run.** Nothing here has been A/B tested against a baseline on your repositories. The first week of real use is the true test; if a skill never fires, its description is the thing to fix (or deny it).
- **Blender skills need a Blender MCP backend.** `text-to-blender` and the `blender-*` recipes assume the official or `ahujasid` Blender MCP server. Without it they still provide the workflow/order and Python snippets, but cannot drive Blender.
- **`ui-ux-pro-max` needs `python`** on PATH for its search script (`python`, `python3`, or `py -3`); Python 3.15 is present on this machine.
- **`browser-testing-with-devtools` was not installed** because it depends on a Chrome DevTools MCP server that is not configured here; `webapp-testing` (Playwright) covers browser verification instead.
