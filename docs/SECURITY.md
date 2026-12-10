# Security audit

**Scope:** all 88 staged skills (526 files, 7.1 MB) before installation.
**Method:** static review. Every text file was pattern-scanned; every executable file was read. **No upstream script was executed during this audit, and none is executed automatically at load time.**
**Result:** 0 blocking findings. 88/88 installed after review.

---

## 1. Threat model for a skill

A skill is prompt-adjacent code. The realistic risks are:

| Risk | How it manifests | Control used here |
|---|---|---|
| Prompt injection | Instructions in a skill (or in a reference file it reads) tell the agent to ignore its rules, exfiltrate context, or run commands | Pattern scan for override/impersonation language; manual read of every `SKILL.md` |
| Remote code execution | `curl … \| sh`, dynamic shell directives, `npx` invoked at load time, installers | Scan for pipe-to-shell, `` !`…` ``, install scripts; rejected 2 skills |
| Credential access | Reading `~/.ssh`, `.env`, cloud keys, `process.env.*_KEY` | Scan for secret paths/env vars; manual review of any hit |
| Destructive commands | `rm -rf /`, disk formatting, recursive delete of user paths | Scan; verify any hit is documentation, not instruction |
| Supply chain | Skill instructs installing packages or downloading a binary at first use | Manual review of setup sections; rejected 2 skills |
| Unbounded local execution | Helper scripts that do more than advertised | File inventory + read of each script |

## 2. Executable inventory

45 executable files across 7 skills. None run automatically.

| Skill | Files | What they are | Verdict |
|---|---|---|---|
| `ui-ux-pro-max` | 6 Python modules + tests | Local CSV/JSON search and preview renderer. Stdlib only. No network calls in `core.py`/`search.py`; `preview.py` only emits Google Fonts `<link>` tags into generated HTML. | Reviewed, safe. `scripts/tests/` removed to reduce bulk. |
| `webapp-testing` | 1 Python helper + 3 examples | `with_server.py` starts a dev server, waits on a port, runs the test file the agent writes. Anthropic official. | Reviewed, safe. Starts servers only when the agent is asked to test. |
| `motion-framer` | 2 Python generators | Emit `.jsx` boilerplate for animation patterns. Stdlib `argparse`/string templates. No I/O beyond the `--output` path. | Reviewed, safe. Demo app (`package.json`, `vite.config.js`, App components) excluded from the install. |
| `accessibility-engineering` | 1 bash script | Runs `@axe-core/cli` and `pa11y` at pinned versions via `npx`, writes JSON, cleans its own `mktemp` dir. | Reviewed. **Fetches two npm packages when run** - that is a user-approved action, not a load-time one. |
| `systematic-debugging` | 1 bash + 1 TS example | `find-polluter.sh` bisects test files to find state leakage; example is a wait helper. | Reviewed, safe. |
| `blender-export` | 2 Python scripts | Pre-flight collision check and multires bake/export helpers; require Blender's `bpy`. | Reviewed. Inert outside Blender. |
| `mongodb` | 1 bash script | `create-ephemeral.sh` creates a throwaway Atlas database. Requires the user's Atlas credentials, which it does not read itself. | Reviewed. Only runs if the user asks for a throwaway DB. |

## 3. Pattern scan results

Full raw output: [`security-findings.json`](security-findings.json). Every hit was classified:

| Category | Hits | Classification |
|---|---|---|
| `dynamic-shell-directive` (`` !` ``) | 11 | **All false positives.** 5 were UTF-8 bytes inside `.webp` screenshots that the scanner mis-decoded; 6 were Markdown table cells containing Swift's `!` force-unwrap (`read !`, `as!`). No executable directive in any installed skill. |
| `eval-exec` | 33 | **All documentation.** `eval(`, `os.system`, `subprocess.Popen` appear in `security-and-hardening` and Trail of Bits `sharp-edges` as *examples of what to avoid* - that is the subject matter of those skills. |
| `destructive` (`rm -rf /`) | 6 | **All documentation.** `sharp-edges` case studies list `rm -rf /` as a canonical footgun. `accessibility-engineering` uses `rm -rf "$TEMP_DIR"` on its own temp dir. |
| `credential-access` | 1 | `process.env.STRIPE_API_KEY` in a `security-and-hardening` example of correct secret handling. |
| `prompt-injection-override` | 0 | - |
| `exfiltration` | 0 | - |
| `remote-exec` (pipe-to-shell) | 0 | - |
| `obfuscation` | 0 | - |

## 4. Skills rejected on security grounds

| Skill | Evidence |
|---|---|
| `pbakaus/impeccable` | `SKILL.md` step 1 instructs running `scripts/impeccable` - a self-contained binary shipped or downloaded on first run. Download + execute of an unreviewed binary. |
| `shadcn-ui/ui` → `shadcn` | Dynamic shell directive `` !`npx shadcn@latest info --json` `` at load; `skills.sh` audit: Socket **FAIL**, Snyk **warn**. |
| `SankaiAI/ats-optimized-resume-agent-skill` | Ships `install.ps1` / `install.sh` and a Python document renderer requiring dependencies. |
| `lackeyjb/playwright-skill` | 45 suspicious-pattern hits (inline executors, `/tmp` writes) and superseded by the audited official alternative. |

Third-party audit verdicts were also consulted where available: `frontend-design` passes Gen Agent Trust Hub, Socket and Snyk; `graphql-schema` passes all three; `webapp-testing` is Anthropic-official and flagged only for its Playwright scripts (reviewed above).

## 5. What the installer does and does not do

`scripts/install.ps1`:

- copies directories into `~/.config/opencode/skills/<category>/<id>/`
- **refuses to overwrite** an existing skill ID (reports it as skipped)
- creates no registry entries, no PATH changes, no service config
- never executes a file from a skill
- does not touch `opencode.json`, credentials, or any other user configuration

## 6. Residual risk

1. **Prompt injection through reference files is not fully preventable by scanning.** These skills come from named maintainers; none contained override language. Still, skills read project files and web content, and a malicious repo could try to steer the agent. OpenCode's own permission system is the backstop.
2. **`accessibility-engineering` and `text-to-blender` fetch external packages/tools when used** (`npx @axe-core/cli`, `npx pa11y`, Blender MCP). That is intentional and visible in the instructions; approve it per use.
3. **`ui-ux-pro-max` and `blender-*` carry large data/assets** (~2.4 MB and ~2 MB of reference images). They are read, not executed.
4. **Freshness drift.** A skill can become dangerous by becoming wrong: outdated install commands, deprecated flags. Re-run `scripts/verify.ps1` and re-pull upstream monthly.

## 7. Reproduce this audit

```powershell
powershell -ExecutionPolicy Bypass -File scripts\verify.ps1   # structural + ID + link checks
```

The pattern scan lives in the build tooling that produced `security-findings.json` (see `docs/`). To re-scan a clone:

```powershell
Get-ChildItem . -Recurse -Include *.md,*.py,*.sh,*.ps1,*.js,*.ts |
  Select-String -Pattern 'ignore (all )?(previous|prior)|curl .*\| *(sh|bash)|base64 -d|rm -rf /|\.ssh'
```
