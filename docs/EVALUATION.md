# Evaluation

Scoring is reproduced by `scripts/score.mjs` from observable evidence, so it can be re-run after an upstream update.

> The 46 skills in `unslop/` (added 12 Dec 2026) were not part of this scoring round; they are catalogued in [SKILLS.md](SKILLS.md) with install counts and provenance only.

| Dimension | Weight | What earns a high score |
|---|---|---|
| Authority | 35% | Vendor maintains the skill for its own product (10) · named practitioner or research firm (9) · strong community pack (7.5–8.5) |
| Depth | 25% | Instruction length plus presence of `references/` that carry real detail rather than restating the body |
| Freshness | 20% | Targets the current major version of its stack (Three.js r186, Pydantic v2, Tailwind v4, App Router) |
| Safety | 20% | Third-party audits pass (10) · no executable content (9.5) · reviewed scripts shipped (8–8.5) |

A score is **not** a review of entertainment value. 9+ means "install without hesitation", 7.5–8.9 means "good, keep it narrow", below 7.5 was not installed.

## Rankings by category

### 3D & Motion

| # | Skill | Score | Why it earns its place |
|---|---|---|---|
| 1 | `gsap-core` | 9.7 | vendor-official, 255-line procedure self-contained, current API |
| 2 | `gsap-scrolltrigger` | 9.7 | vendor-official, 297-line procedure self-contained, current API |
| 3 | `gsap-react` | 9.4 | vendor-official, 136-line procedure self-contained, current API |
| 4 | `threejs-animation` | 9.4 | specialist pack, 501-line procedure self-contained, current API |
| 5 | `threejs-fundamentals` | 9.4 | specialist pack, 496-line procedure self-contained, current API |
| 6 | `threejs-interaction` | 9.4 | specialist pack, 501-line procedure self-contained, current API |

### Frontend & Design

| # | Skill | Score | Why it earns its place |
|---|---|---|---|
| 1 | `react-view-transitions` | 9.7 | vendor-official, 333-line procedure with references, current patterns |
| 2 | `frontend-ui-engineering` | 9.4 | named practitioner, 347-line procedure with references, current patterns |
| 3 | `ui-craft` | 9.4 | specialist pack, 394-line procedure with references, current API |
| 4 | `react-best-practices` | 9.2 | vendor-official, 150-line procedure self-contained, current patterns |
| 5 | `composition-patterns` | 9.0 | vendor-official, 90-line procedure self-contained, current patterns |
| 6 | `frontend-design` | 8.9 | vendor-official, 72-line procedure self-contained, current API |

### Backend & Architecture

| # | Skill | Score | Why it earns its place |
|---|---|---|---|
| 1 | `mongodb-connection` | 9.8 | vendor-official, 203-line procedure with references, current API |
| 2 | `graphql-schema` | 9.5 | vendor-official, 169-line procedure with references, current API |
| 3 | `mongodb` | 9.5 | vendor-official, 224-line procedure with references, current API |
| 4 | `mongodb-query-optimizer` | 9.5 | vendor-official, 151-line procedure with references, current API |
| 5 | `mongodb-schema-design` | 9.5 | vendor-official, 183-line procedure with references, current API |
| 6 | `redis-connections` | 9.5 | vendor-official, 123-line procedure with references, current API |

### Resume & Career

| # | Skill | Score | Why it earns its place |
|---|---|---|---|
| 1 | `linkedin-profile-optimizer` | 9.0 | specialist pack, 371-line procedure self-contained, current patterns |
| 2 | `portfolio-case-study-writer` | 9.0 | specialist pack, 370-line procedure self-contained, current patterns |
| 3 | `resume-ats-optimizer` | 9.0 | specialist pack, 320-line procedure self-contained, current patterns |
| 4 | `resume-bullet-writer` | 9.0 | specialist pack, 438-line procedure self-contained, current patterns |
| 5 | `resume-quantifier` | 9.0 | specialist pack, 351-line procedure self-contained, current patterns |
| 6 | `resume-tailor` | 9.0 | specialist pack, 313-line procedure self-contained, current patterns |

### Engineering Practice

| # | Skill | Score | Why it earns its place |
|---|---|---|---|
| 1 | `ci-cd-and-automation` | 9.4 | named practitioner, 396-line procedure self-contained, current patterns |
| 2 | `code-review-and-quality` | 9.4 | named practitioner, 404-line procedure with references, current patterns |
| 3 | `documentation-and-adrs` | 9.4 | named practitioner, 325-line procedure self-contained, current patterns |
| 4 | `git-workflow-and-versioning` | 9.4 | named practitioner, 361-line procedure with references, current patterns |
| 5 | `sharp-edges` | 9.4 | named practitioner, 293-line procedure with references, current API |
| 6 | `shipping-and-launch` | 9.4 | named practitioner, 339-line procedure with references, current patterns |

## Full scorecard

| Skill | Category | Authority | Depth | Fresh | Safety | Overall |
|---|---|---|---|---|---|---|
| `mongodb-connection` | backend | 10 | 9.5 | 10 | 9.5 | **9.8** |
| `gsap-core` | 3d | 10 | 9 | 10 | 9.5 | **9.7** |
| `gsap-scrolltrigger` | 3d | 10 | 9 | 10 | 9.5 | **9.7** |
| `react-view-transitions` | frontend | 10 | 10 | 9 | 9.5 | **9.7** |
| `graphql-schema` | backend | 10 | 8.5 | 10 | 9.5 | **9.5** |
| `mongodb` | backend | 10 | 9.5 | 10 | 8 | **9.5** |
| `mongodb-query-optimizer` | backend | 10 | 8.5 | 10 | 9.5 | **9.5** |
| `mongodb-schema-design` | backend | 10 | 8.5 | 10 | 9.5 | **9.5** |
| `redis-connections` | backend | 10 | 8.5 | 10 | 9.5 | **9.5** |
| `api-and-interface-design` | backend | 9 | 10 | 9 | 9.5 | **9.4** |
| `ci-cd-and-automation` | engineering-practices | 9 | 10 | 9 | 9.5 | **9.4** |
| `code-review-and-quality` | engineering-practices | 9 | 10 | 9 | 9.5 | **9.4** |
| `documentation-and-adrs` | engineering-practices | 9 | 10 | 9 | 9.5 | **9.4** |
| `frontend-ui-engineering` | frontend | 9 | 10 | 9 | 9.5 | **9.4** |
| `git-workflow-and-versioning` | engineering-practices | 9 | 10 | 9 | 9.5 | **9.4** |
| `gsap-react` | 3d | 10 | 8 | 10 | 9.5 | **9.4** |
| `sharp-edges` | engineering-practices | 9 | 9.5 | 10 | 9.5 | **9.4** |
| `shipping-and-launch` | engineering-practices | 9 | 10 | 9 | 9.5 | **9.4** |
| `spec-driven-development` | engineering-practices | 9 | 10 | 9 | 9.5 | **9.4** |
| `test-driven-development` | engineering-practices | 9 | 10 | 9 | 9.5 | **9.4** |
| `threejs-animation` | 3d | 8.5 | 10 | 10 | 9.5 | **9.4** |
| `threejs-fundamentals` | 3d | 8.5 | 10 | 10 | 9.5 | **9.4** |
| `threejs-interaction` | 3d | 8.5 | 10 | 10 | 9.5 | **9.4** |
| `threejs-lighting` | 3d | 8.5 | 10 | 10 | 9.5 | **9.4** |
| `threejs-loaders` | 3d | 8.5 | 10 | 10 | 9.5 | **9.4** |
| `threejs-materials` | 3d | 8.5 | 10 | 10 | 9.5 | **9.4** |
| `threejs-performance` | 3d | 8.5 | 10 | 10 | 9.5 | **9.4** |
| `threejs-postprocessing` | 3d | 8.5 | 10 | 10 | 9.5 | **9.4** |
| `threejs-react-three-fiber` | 3d | 8.5 | 10 | 10 | 9.5 | **9.4** |
| `threejs-shaders` | 3d | 8.5 | 10 | 10 | 9.5 | **9.4** |
| `ui-craft` | frontend | 8.5 | 10 | 10 | 9.5 | **9.4** |
| `differential-review` | engineering-practices | 9 | 9 | 10 | 9.5 | **9.3** |
| `redis-security` | backend | 10 | 7.5 | 10 | 9.5 | **9.3** |
| `redis-semantic-cache` | backend | 10 | 7.5 | 10 | 9.5 | **9.3** |
| `blender-lighting` | 3d | 8.5 | 10 | 9 | 9.5 | **9.2** |
| `blender-materials` | 3d | 8.5 | 10 | 9 | 9.5 | **9.2** |
| `blender-modeling` | 3d | 8.5 | 10 | 9 | 9.5 | **9.2** |
| `blender-rendering` | 3d | 8.5 | 10 | 9 | 9.5 | **9.2** |
| `gsap-performance` | 3d | 10 | 7 | 10 | 9.5 | **9.2** |
| `gsap-timeline` | 3d | 10 | 7 | 10 | 9.5 | **9.2** |
| `incremental-implementation` | engineering-practices | 9 | 9.5 | 9 | 9.5 | **9.2** |
| `observability-and-instrumentation` | backend | 9 | 9.5 | 9 | 9.5 | **9.2** |
| `performance-optimization` | engineering-practices | 9 | 9.5 | 9 | 9.5 | **9.2** |
| `planning-and-task-breakdown` | engineering-practices | 9 | 9.5 | 9 | 9.5 | **9.2** |
| `react-best-practices` | frontend | 10 | 8 | 9 | 9.5 | **9.2** |
| `security-and-hardening` | engineering-practices | 9 | 9.5 | 9 | 9.5 | **9.2** |
| `threejs-asset-pipeline` | 3d | 8.5 | 9 | 10 | 9.5 | **9.1** |
| `blender-pro-workflow` | 3d | 8.5 | 9.5 | 9 | 9.5 | **9.0** |
| `composition-patterns` | frontend | 10 | 7 | 9 | 9.5 | **9.0** |
| `linkedin-profile-optimizer` | resume-career | 8 | 10 | 9 | 9.5 | **9.0** |
| `portfolio-case-study-writer` | resume-career | 8 | 10 | 9 | 9.5 | **9.0** |
| `redis-core` | backend | 10 | 6.5 | 10 | 9.5 | **9.0** |
| `resume-ats-optimizer` | resume-career | 8 | 10 | 9 | 9.5 | **9.0** |
| `resume-bullet-writer` | resume-career | 8 | 10 | 9 | 9.5 | **9.0** |
| `resume-quantifier` | resume-career | 8 | 10 | 9 | 9.5 | **9.0** |
| `resume-tailor` | resume-career | 8 | 10 | 9 | 9.5 | **9.0** |
| `supabase-postgres-best-practices` | backend | 10 | 6.5 | 10 | 9.5 | **9.0** |
| `tech-resume-optimizer` | resume-career | 8 | 10 | 9 | 9.5 | **9.0** |
| `blender-export` | 3d | 8.5 | 10 | 9 | 8 | **8.9** |
| `frontend-design` | frontend | 10 | 6 | 10 | 9.5 | **8.9** |
| `github-profile-showcase` | resume-career | 8.5 | 8 | 10 | 9.5 | **8.9** |
| `product-visualization-pipeline` | 3d | 8.5 | 8 | 10 | 9.5 | **8.9** |
| `codebase-design` | backend | 9 | 7 | 10 | 9.5 | **8.8** |
| `cover-letter-generator` | resume-career | 8 | 9 | 9 | 9.5 | **8.8** |
| `text-to-blender` | 3d | 8.5 | 9.5 | 9 | 8 | **8.8** |
| `typescript-advanced-types` | frontend | 7.5 | 10 | 9 | 9.5 | **8.8** |
| `web-design-guidelines` | frontend | 10 | 6.5 | 9 | 9.5 | **8.8** |
| `accessibility-engineering` | frontend | 9 | 8.5 | 9 | 8 | **8.7** |
| `fastapi-expert` | backend | 7.5 | 8.5 | 10 | 9.5 | **8.7** |
| `postgresql-table-design` | backend | 7.5 | 8.5 | 10 | 9.5 | **8.7** |
| `webapp-testing` | frontend | 10 | 7 | 9 | 8 | **8.7** |
| `design-critique-loop` | frontend | 8.5 | 7 | 10 | 9.5 | **8.6** |
| `domain-modeling` | backend | 9 | 6 | 10 | 9.5 | **8.6** |
| `resume-builder` | resume-career | 8 | 8.5 | 9 | 9.5 | **8.6** |
| `systematic-debugging` | engineering-practices | 7.5 | 9 | 9 | 9.5 | **8.6** |
| `ui-craft-dense-dashboard` | frontend | 8.5 | 7 | 10 | 9.5 | **8.6** |
| `ui-craft-editorial` | frontend | 8.5 | 7 | 10 | 9.5 | **8.6** |
| `ui-craft-minimal` | frontend | 8.5 | 7 | 10 | 9.5 | **8.6** |
| `architecture-patterns` | backend | 7.5 | 8.5 | 9 | 9.5 | **8.5** |
| `sql-optimization-patterns` | backend | 7.5 | 9.5 | 8 | 9.5 | **8.5** |
| `tailwind-design-system` | frontend | 7.5 | 8.5 | 9 | 9.5 | **8.5** |
| `ui-ux-pro-max` | frontend | 7 | 9.5 | 10 | 8 | **8.4** |
| `improve-codebase-architecture` | engineering-practices | 9 | 6 | 10 | 8 | **8.3** |
| `verification-before-completion` | engineering-practices | 7.5 | 8 | 9 | 9.5 | **8.3** |
| `microservices-patterns` | backend | 7.5 | 7.5 | 9 | 9.5 | **8.2** |
| `auth-implementation-patterns` | backend | 7.5 | 7.5 | 8 | 9.5 | **8.0** |
| `motion-framer` | frontend | 6.5 | 10 | 8 | 8 | **8.0** |
| `nodejs-backend-patterns` | backend | 7.5 | 6.5 | 9 | 9.5 | **8.0** |

Average score: **9.06** · lowest: **8.0** · skills below 8.0: **0**

