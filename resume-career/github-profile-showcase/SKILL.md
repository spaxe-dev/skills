---
name: GitHub Profile Showcase
description: Turns a GitHub account into evidence of engineering ability - audits the profile and pinned repos, writes a profile README, upgrades repo READMEs into case studies with measurable results, and aligns everything with the resume and target roles. Use when asked to improve a GitHub profile, make pinned repositories presentable for recruiters, write repo READMEs, or connect projects to internship and job applications.
---

# GitHub Profile Showcase

Recruiters and hiring managers look at the profile, not the Christmas-green
contribution graph. This skill converts an account into a short, credible
portfolio: what you built, why it was hard, what changed because of it.

## When to use

- "Fix my GitHub profile", "make my repos look professional".
- Preparing for internship or new-grad applications where projects carry the CV.
- Writing or repairing READMEs for pinned repositories.
- Pair with `portfolio-case-study-writer`, `resume-bullet-writer`,
  `tech-resume-optimizer` and `linkedin-profile-optimizer`.

## Step 1 - Audit before writing

Collect facts; do not invent. For the profile and each pinned repo:

```bash
gh api users/<handle> --jq '{name,bio,company,location,blog,public_repos,followers}'
gh repo list <handle> --limit 100 --json name,description,stargazersCount,pushedAt,isFork,primaryLanguage
gh api repos/<handle>/<repo>/languages
```

Then answer in `docs/github-audit.md`:

| Question | Why it matters |
|---|---|
| Which 3-6 repos actually show engineering? | Pinned slots are scarce; forks and tutorial clones must not take them |
| Does each pinned repo run in one command? | If it does not start, nothing else is read |
| Does each have a live demo or screenshots? | Most reviewers will not clone |
| What is the one hard problem in each? | This is the story; without it the repo is coursework |
| Are dead repos, secrets or half-finished forks public? | A leaked `.env` or broken repo costs more than a good one earns |

Red flags to fix first: committed secrets (rotate, then purge), repos with no
README or a one-line README, forks pinned above original work, and profiles with
no photo/name/bio.

## Step 2 - Profile README

Create a repo named exactly `<handle>` with `README.md`. Structure that survives
a 20-second skim:

```markdown
### <Name> - <one line: what you build>

<2 sentences: current focus, strongest stack, what you are looking for>

**Selected work**
| Project | What it does | Signal |
|---|---|---|
| [name](link) | one clause | users/latency/scale, or the hard part solved |

**Stack**  TypeScript · React · Three.js · FastAPI · Postgres
**Now**    <one current thing, with a link>
**Contact** email · LinkedIn · portfolio
```

Rules: no badge walls, no "Hi there 👋 I'm passionate about coding", no skill
percentage bars, no streak counters as the main content. Every line either
proves something or is a link a recruiter would click.

## Step 3 - Repo README as a case study

For each pinned repo, rewrite the README with this skeleton:

```markdown
# <Project> - <what it does in one line>

<one screenshot or GIF, above the fold>

## The problem
<2-3 sentences: who had this problem, why the obvious approach fails>

## What I built
<bullets: architecture, the 2-3 decisions that mattered, and the tradeoff>

## Results
<numbers: latency, bundle size, users, test coverage, cost - measured, or "not measured" stated honestly>

## Run it
<3 commands max, prerequisites listed>

## What I would do next
<1-2 items: shows judgement, not unfinished work>
```

Then extract 2-3 resume bullets from the "Results" section using
`resume-bullet-writer` (XYZ/STAR) and a full narrative with
`portfolio-case-study-writer`.

## Step 4 - Evidence checklist

Before declaring the profile done, verify each item by clicking, not by memory:

- [ ] Profile README renders on github.com (not just in the editor preview).
- [ ] Every pinned repo's install command copied into a clean shell works.
- [ ] Every screenshot in every README loads (no broken image links).
- [ ] Each pinned repo's description states what it does, not "my project".
- [ ] Topics set (`react`, `threejs`, `fastapi`) so search surfaces them.
- [ ] License present on repos you want reused.
- [ ] No secrets, no `.env`, no personal data in history.
- [ ] Resume, LinkedIn and GitHub agree on dates, titles and metrics.

## Consistency rule

The same project must tell the same story in three places: the repo README
(numbers and constraints), the resume bullet (impact), and the LinkedIn entry
(scope and role). Diverging numbers are the fastest way to lose credibility in
an interview.

## Anti-patterns

- Contribution-graph farming and auto-commit bots.
- A "portfolio" that is a list of tutorials with no original repo.
- Claiming metrics you cannot reconstruct in an interview.
- Pinning 6 repos that are all the same CRUD app.
