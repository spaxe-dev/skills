# Skill catalogue

88 installed skills. **Installs** is the skills.sh installation count at research time (10 Dec 2026) - evidence of adoption, not a quality score. Skills marked *authored* were written for this library.

## 3D & Motion (`3d/`)

| ID | Source | Installs | What it does |
|---|---|---|---|
| `blender-export` | roble3/cc-blender-skill | 4,000 | Export Blender scenes to glTF/GLB (web/AR), FBX (game engines), OBJ (universal), USD (VFX pipelines), STL (3D printing). Includes Unreal collision hulls and Multires n... |
| `blender-lighting` | roble3/cc-blender-skill | 3,600 | Light Blender scenes professionally — three-point setups, HDRI environments, studio/cinematic/dramatic configurations, light groups, color temperature, soft vs hard sh... |
| `blender-materials` | roble3/cc-blender-skill | 4,900 | Create and assign PBR materials in Blender via Principled BSDF — metals, glass, plastic, fabric, skin, organics. Covers physically-based material recipes with real-wor... |
| `blender-modeling` | roble3/cc-blender-skill | 6,400 | Create and edit 3D meshes in Blender — primitives, hard-surface modeling, mesh operators, modifier stacks (Bevel, Subdivision, Boolean, Mirror, Array, Solidify), bmesh... |
| `blender-pro-workflow` | roble3/cc-blender-skill | 3,400 | End-to-end production workflow guidance for Blender — the order to assemble scenes (block-out → camera → light → forms → materials → detail → render → composite → expo... |
| `blender-rendering` | roble3/cc-blender-skill | 3,800 | Render Blender scenes with the right engine and settings — Cycles for photoreal, EEVEE for speed/stylized, sample counts, denoising (OptiX/OIDN), light path tuning, co... |
| `gsap-core` | greensock/gsap-skills | 111,800 | Official GSAP skill for the core API — gsap.to(), from(), fromTo(), easing, duration, stagger, defaults, gsap.matchMedia() (responsive, prefers-reduced-motion). Use wh... |
| `gsap-performance` | greensock/gsap-skills | 102,600 | Official GSAP skill for performance — prefer transforms, avoid layout thrashing, will-change, batching. Use when optimizing GSAP animations, reducing jank, or when the... |
| `gsap-react` | greensock/gsap-skills | 97,600 | Official GSAP skill for React — useGSAP hook, refs, gsap.context(), cleanup. Use when the user wants animation in React or Next.js, or asks about GSAP with React, useG... |
| `gsap-scrolltrigger` | greensock/gsap-skills | 106,800 | Official GSAP skill for ScrollTrigger — scroll-linked animations, pinning, scrub, triggers. Use when building or recommending scroll-based animation, parallax, pinned... |
| `gsap-timeline` | greensock/gsap-skills | 103,500 | Official GSAP skill for timelines — gsap.timeline(), position parameter, nesting, playback. Use when sequencing animations, choreographing keyframes, or when the user... |
| `product-visualization-pipeline` | *authored* | - | End-to-end pipeline for a 3D product visualisation on the web - Blender source, glTF export and optimisation, React Three Fiber viewer, GSAP choreography and a measure... |
| `text-to-blender` | roble3/cc-blender-skill | 3,100 | Drive Blender from natural language: create or edit 3D models, materials, lighting, cameras, renders, animation, and exports through Blender MCP. Route complete scenes... |
| `threejs-animation` | CloudAI-X/threejs-skills | 41,300 | Keyframe, skeletal and morph-target animation, procedural motion and clip blending, on WebGL or with WebGPU and TSL. Use when animating objects, playing glTF animation... |
| `threejs-asset-pipeline` | CloudAI-X/threejs-skills | 18,100 | Shrinking glTF assets for three.js with gltf-transform: inspect, validate and optimize commands, Draco, meshopt and quantization, KTX2, WebP and AVIF textures, the loa... |
| `threejs-fundamentals` | CloudAI-X/threejs-skills | 37,900 | Three.js scene setup: scenes and fog, cameras, the renderer and tone mapping, the animation loop, object hierarchies, transforms, core math and cleanup, on WebGL or wi... |
| `threejs-interaction` | CloudAI-X/threejs-skills | 32,300 | Picking with raycasting, camera controls, transform gizmos, drag, hover and box selection for three.js, identical under WebGL and WebGPU. Use when handling mouse, touc... |
| `threejs-lighting` | CloudAI-X/threejs-skills | 32,500 | Light types and physical units, shadow maps, HDR environment lighting, light probes, and lighting performance, on WebGL or with WebGPU and TSL. Use when adding or tuni... |
| `threejs-loaders` | CloudAI-X/threejs-skills | 30,500 | Loading three.js assets: glTF with Draco, meshopt and KTX2 compression, other model formats, textures, HDR and EXR environments, progress, caching, cloning and disposa... |
| `threejs-materials` | CloudAI-X/threejs-skills | 34,600 | Choosing and configuring three.js materials - unlit, diffuse, specular, PBR, toon, point and line materials - shared properties like blending and stencil, environment... |
| `threejs-performance` | CloudAI-X/threejs-skills | 19,500 | Measuring and optimizing three.js speed: render statistics, memory counters, fewer draw calls via merging, instancing, batching and LOD, fill rate, shadows, CPU work p... |
| `threejs-postprocessing` | CloudAI-X/threejs-skills | 32,600 | Three.js post-processing: composer pass chains, built-in renderer effects, and the WebGPU/TSL node pipeline — bloom, depth of field, ambient occlusion, custom screen e... |
| `threejs-react-three-fiber` | CloudAI-X/threejs-skills | 19,100 | Building three.js scenes from React with React Three Fiber and drei: renderer setup, the scene graph as JSX, frame-loop, state and loading hooks, pointer events, and a... |
| `threejs-shaders` | CloudAI-X/threejs-skills | 35,400 | Custom GLSL vertex and fragment shaders: uniforms, varyings, shader chunks, extending built-in materials, instanced attributes, plus the same effects as node materials... |

## Frontend & Design (`frontend/`)

| ID | Source | Installs | What it does |
|---|---|---|---|
| `accessibility-engineering` | addyosmani/agent-skills | 10,900 | Audits existing interfaces for WCAG 2.2 AA conformance and remediates the violations found. Use when auditing a page or component for accessibility, running axe-core o... |
| `composition-patterns` | vercel-labs/agent-skills | 500,100 | React composition patterns that scale. Use when refactoring components with boolean prop proliferation, building flexible component libraries, or designing reusable AP... |
| `design-critique-loop` | *authored* | - | A build-critique-fix loop for interfaces that must look designed rather than AI-generated - pick a direction, build one real screen, screenshot it at three widths, sco... |
| `frontend-design` | anthropics/skills | 1,200,000 | Guidance for distinctive, intentional visual design when building new UI or reshaping an existing one. Helps with aesthetic direction, typography, and making choices t... |
| `frontend-ui-engineering` | addyosmani/agent-skills | 96,700 | Builds production-quality, accessible, responsive user-facing UIs. Use when building or modifying interfaces and pages, creating components, implementing layouts, meet... |
| `motion-framer` | freshtechbro/claudedesignskills | 7,600 | Modern animation library for React and JavaScript. Create smooth, production-ready animations with motion components, variants, gestures (hover/tap/drag), layout anima... |
| `react-best-practices` | vercel-labs/agent-skills | 977,500 | React and Next.js performance optimization guidelines from Vercel Engineering. This skill should be used when writing, reviewing, or refactoring React/Next.js code to... |
| `react-view-transitions` | vercel-labs/agent-skills | 221,100 | Guide for implementing smooth, native-feeling animations using React's View Transition API (`<ViewTransition>` component, `addTransitionType`, and CSS view transition... |
| `tailwind-design-system` | wshobson/agents | 78,300 | Build scalable design systems with Tailwind CSS v4, design tokens, component libraries, and responsive patterns. Use when creating component libraries, implementing de... |
| `typescript-advanced-types` | wshobson/agents | 106,500 | Master TypeScript's advanced type system including generics, conditional types, mapped types, template literals, and utility types for building type-safe applications.... |
| `ui-craft` | educlopez/ui-craft | n/a | Design-engineering playbook for UI implementation that avoids generic AI-looking interfaces: required discovery phase before coding, anti-slop rules, layout, typograph... |
| `ui-craft-dense-dashboard` | educlopez/ui-craft | n/a | Dense dashboard and internal-tool UI language (Bloomberg, Retool, admin consoles): compact tables, scanning hierarchy, number formatting and information density withou... |
| `ui-craft-editorial` | educlopez/ui-craft | n/a | Editorial and long-form UI language (magazine, Medium, Substack register): display typography, asymmetric grids, generous line length and reading rhythm. Use when the... |
| `ui-craft-minimal` | educlopez/ui-craft | n/a | Minimal and whitespace-heavy UI language (Linear, Notion, Vercel register): restrained palettes, quiet hierarchy, tight type scales and deliberate negative space. Use... |
| `ui-ux-pro-max` | nextlevelbuilder/ui-ux-pro-max-skill | 503,300 | Searchable UI/UX reference database: 51 active styles, 194 product palettes with reasoning, 74 font pairings, 141 UX guidelines, 25 chart types and 23 stack guides, qu... |
| `web-design-guidelines` | vercel-labs/agent-skills | 965,700 | Review UI code for Web Interface Guidelines compliance. Use when asked to "review my UI", "check accessibility", "audit design", "review UX", or "check my site against... |
| `webapp-testing` | anthropics/skills | 228,800 | Toolkit for interacting with and testing local web applications using Playwright. Supports verifying frontend functionality, debugging UI behavior, capturing browser s... |

## Backend & Architecture (`backend/`)

| ID | Source | Installs | What it does |
|---|---|---|---|
| `api-and-interface-design` | addyosmani/agent-skills | 90,600 | Guides stable API and interface design. Use when designing APIs, module boundaries, or any public interface. Use when creating REST or GraphQL endpoints, defining type... |
| `architecture-patterns` | wshobson/agents | 26,700 | Implement proven backend architecture patterns including Clean Architecture, Hexagonal Architecture, and Domain-Driven Design. Use this skill when designing clean arch... |
| `auth-implementation-patterns` | wshobson/agents | 22,000 | Master authentication and authorization patterns including JWT, OAuth2, session management, and RBAC to build secure, scalable access control systems. Use when impleme... |
| `codebase-design` | mattpocock/skills | 1,100,000 | Shared vocabulary for designing deep modules. Use when the user wants to design or improve a module's interface, find deepening opportunities, decide where a seam goes... |
| `domain-modeling` | mattpocock/skills | 1,100,000 | Builds and sharpens a project's domain model: challenges vocabulary against GLOSSARY.md, invents edge-case scenarios, and records decisions as ADRs. Use when naming or... |
| `fastapi-expert` | jeffallan/claude-skills | 6,900 | Use when building high-performance async Python APIs with FastAPI and Pydantic V2. Invoke to create REST endpoints, define Pydantic models, implement authentication fl... |
| `graphql-schema` | apollographql/skills | 4,800 | Designs and evolves GraphQL schemas: client-oriented types, intentional nullability, pagination and connection patterns, deprecation and additive evolution. Use when w... |
| `microservices-patterns` | wshobson/agents | 14,400 | Design microservices architectures with service boundaries, event-driven communication, and resilience patterns. Use when building distributed systems, decomposing mon... |
| `mongodb` | mongodb/agent-skills | 301 | Front door for MongoDB and MongoDB Atlas. Use it before answering which database, MongoDB deployment, Atlas tier, or database hosting to use, even for advice-only ques... |
| `mongodb-connection` | mongodb/agent-skills | 6,100 | Optimize MongoDB client connection configuration (pools, timeouts, patterns) for any supported driver language. Use this skill when working/updating/reviewing on funct... |
| `mongodb-query-optimizer` | mongodb/agent-skills | 8,200 | Help with MongoDB query optimization and indexing. Use only when the user asks for optimization or performance: "How do I optimize this query?", "How do I index this?"... |
| `mongodb-schema-design` | mongodb/agent-skills | 7,800 | MongoDB schema design patterns and anti-patterns. Use when designing data models, reviewing schemas, migrating from SQL, or troubleshooting performance issues caused b... |
| `nodejs-backend-patterns` | wshobson/agents | 52,200 | Build production-ready Node.js backend services with Express/Fastify, implementing middleware patterns, error handling, authentication, database integration, and API d... |
| `observability-and-instrumentation` | addyosmani/agent-skills | 80,500 | Instruments code so production behaviour is visible and diagnosable: structured logs, metrics, traces, correlation IDs, health checks and alert thresholds. Use when ad... |
| `postgresql-table-design` | wshobson/agents | 30,200 | Designs and reviews PostgreSQL schemas: column types, primary keys, constraints, missing FK indexes, partitioning, JSONB, and schema changes on a live database without... |
| `redis-connections` | redis/agent-skills | 3,600 | Configures Redis clients for production: connection pooling, multiplexing, pipelining, RESP3 client-side caching, SCAN instead of KEYS, and socket timeouts. Use when w... |
| `redis-core` | redis/agent-skills | 5,200 | Models data in Redis: choosing between String, Hash, List, Set, Sorted Set, JSON, Stream and Vector Set, and using consistent colon-separated key names. Use when desig... |
| `redis-security` | redis/agent-skills | 3,100 | Hardens Redis deployments: requirepass and ACL users, TLS, least-privilege key patterns, bind and protected-mode, firewall rules and disabling dangerous commands. Use... |
| `redis-semantic-cache` | redis/agent-skills | 2,400 | Adds semantic caching for LLM responses on Redis LangCache: SDK or REST calls, similarity thresholds, per-task cache separation and attribute filtering. Use when cachi... |
| `sql-optimization-patterns` | wshobson/agents | 21,600 | Master SQL query optimization, indexing strategies, and EXPLAIN analysis to dramatically improve database performance and eliminate slow queries. Use when debugging sl... |
| `supabase-postgres-best-practices` | supabase/agent-skills | 515,700 | Postgres best practices maintained by Supabase, for Postgres running anywhere. Load this skill BEFORE writing or changing anything that lives in a Postgres database: c... |

## Resume & Career (`resume-career/`)

| ID | Source | Installs | What it does |
|---|---|---|---|
| `cover-letter-generator` | paramchoudhary/resumeskills | 13,300 | Writes a tailored, non-generic cover letter from a resume and a job description: hook, evidence mapping, structure, tone and length guidance. Use when applying to a sp... |
| `github-profile-showcase` | *authored* | - | Turns a GitHub account into evidence of engineering ability - audits the profile and pinned repos, writes a profile README, upgrades repo READMEs into case studies wit... |
| `linkedin-profile-optimizer` | paramchoudhary/resumeskills | 15,400 | Rewrites a LinkedIn profile for recruiter search and skim-reading: headline formula, about section, experience bullets, keyword coverage and featured items. Use when a... |
| `portfolio-case-study-writer` | paramchoudhary/resumeskills | 12,600 | Turns resume bullets and project notes into portfolio case studies covering problem, constraints, architecture, decisions, measurable results and reflection. Use when... |
| `resume-ats-optimizer` | paramchoudhary/resumeskills | 18,000 | Audits a resume against Applicant Tracking Systems and a specific job description: parser-safe structure, keyword coverage, section headers, match scoring and concrete... |
| `resume-builder` | dabydat/resume-builder-skill | n/a | Use this skill whenever the user wants to create, improve, optimize, review, or rewrite a resume, CV, curriculum vitae, or hoja de vida. Triggers include: any mention... |
| `resume-bullet-writer` | paramchoudhary/resumeskills | 16,300 | Rewrites weak resume bullets into achievement-focused statements using XYZ/STAR structure, strong verbs and impact-first ordering. Use when bullets list duties instead... |
| `resume-quantifier` | paramchoudhary/resumeskills | 13,100 | Finds and estimates defensible metrics for resume bullets - latency, scale, cost, adoption, time saved - and shows how to verify each number before it ships. Use when... |
| `resume-tailor` | paramchoudhary/resumeskills | 15,500 | Tailors an existing resume to one job description while staying truthful: requirement mapping, keyword alignment, section reordering, gap handling and a change log. Us... |
| `tech-resume-optimizer` | paramchoudhary/resumeskills | 15,100 | Optimises resumes for software engineering, PM and technical roles: project framing, stack keywords, impact metrics, open-source and internship sections, and what engi... |

## Engineering Practice (`engineering-practices/`)

| ID | Source | Installs | What it does |
|---|---|---|---|
| `ci-cd-and-automation` | addyosmani/agent-skills | 83,900 | Automates CI/CD pipeline setup. Use when setting up or modifying build and deployment pipelines. Use when you need to automate quality gates, configure test runners in... |
| `code-review-and-quality` | addyosmani/agent-skills | 104,500 | Conducts multi-axis code review. Use before merging any change. Use when reviewing code written by yourself, another agent, or a human. Use when you need to assess cod... |
| `differential-review` | trailofbits/skills | n/a | Performs security-focused differential review of code changes. Adapts analysis depth to codebase size, uses git blame for context, calculates blast radius by counting... |
| `documentation-and-adrs` | addyosmani/agent-skills | 91,000 | Records decisions and documentation, and detects when documentation has drifted from the code it describes. Use when you need to document an architecture decision (ADR... |
| `git-workflow-and-versioning` | addyosmani/agent-skills | 85,700 | Structures git workflow practices. Use when making any code change. Use when committing, branching, resolving conflicts, splitting uncommitted work in a messy working... |
| `improve-codebase-architecture` | mattpocock/skills | 1,400,000 | Scans a codebase for deepening opportunities - shallow modules, leaking seams, untestable interfaces - and presents candidates as a visual HTML report, then grills thr... |
| `incremental-implementation` | addyosmani/agent-skills | 88,000 | Delivers changes incrementally in thin, verifiable slices. Use when implementing any feature or change that touches more than one file, or when picking up the next tas... |
| `performance-optimization` | addyosmani/agent-skills | 93,300 | Optimizes application performance across frontend, backend, queries, and databases. Use when performance requirements exist, when you suspect performance regressions,... |
| `planning-and-task-breakdown` | addyosmani/agent-skills | 91,000 | Breaks work into ordered tasks. Use when you have a spec or clear requirements and need to break work into implementable tasks. Use when a task feels too large to star... |
| `security-and-hardening` | addyosmani/agent-skills | 101,700 | Hardens code against vulnerabilities. Use when auditing an input handler for vulnerabilities, when handling user input, authentication, data storage, or external integ... |
| `sharp-edges` | trailofbits/skills | n/a | Identifies error-prone APIs, dangerous configurations, and footgun designs that enable security mistakes. Use when reviewing API designs, configuration schemas, crypto... |
| `shipping-and-launch` | addyosmani/agent-skills | 83,800 | Prepares production launches. Use when preparing to deploy to production, or when asking what needs to be in place before shipping. Use when you need a pre-launch chec... |
| `spec-driven-development` | addyosmani/agent-skills | 92,400 | Creates specs before coding. Use when starting a new project, feature, or significant change and no specification exists yet. Use when drafting a PRD or requirements d... |
| `systematic-debugging` | obra/superpowers | 369,800 | Root-cause debugging discipline for any bug, failing test, broken build or unexpected behaviour: reproduce it, isolate the smallest failing case, test one hypothesis a... |
| `test-driven-development` | addyosmani/agent-skills | 88,400 | Drives development with tests using the red-green-refactor loop. Use when implementing any logic, fixing any bug, or changing any behavior. Use when you need to prove... |
| `verification-before-completion` | obra/superpowers | 310,200 | Use when about to claim work is complete, fixed, or passing, before committing or creating PRs - requires running verification commands and confirming output before ma... |

