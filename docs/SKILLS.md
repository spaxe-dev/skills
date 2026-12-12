# Skill catalogue

134 installed skills. **Installs** is the skills.sh installation count at research time (10 Dec 2026) - evidence of adoption, not a quality score. Skills marked *authored* were written for this library.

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

## Anti-Slop (`unslop/`)

| ID | Source | Installs | What it does |
|---|---|---|---|
| `afk` | jakubkrehel/skills | 9,700 | Works through a project while you're away, finding improvements and new ideas, building the best of them on a local branch and leaving a report for when you're back. |
| `animate` | emilkowalski/skills | 293,200 | Build an animation from scratch, making the decisions in the order that determines whether it feels right — should it animate at all, what purpose, which tool, which properties, which curve and durati... |
| `animate-expo` | emilkowalski/skills | 239,200 | Build animations in React Native and Expo, making the decisions in the order that determines whether they feel right — should it animate, which thread it runs on, which properties, spring or timing, h... |
| `animation-performance` | emilkowalski/skills | 148,500 | Keep web animations inside the frame budget — animate composite-only properties, keep motion off the main thread when the page is busy, and find the cause when an animation drops frames. Use when an a... |
| `animation-vocabulary` | emilkowalski/skills | 349,100 | Reverse-lookup glossary that turns a vague description of a web animation or motion effect into its exact term ("the bouncy thing when a popover opens" → Pop in; "the iOS rubber-band scroll" → Rubber-... |
| `apple-design` | emilkowalski/skills | 373,900 | Apple's approach to interface design and fluid, physical motion, translated for the web. Use when building or reviewing gesture-driven UI, spring animations, drag/swipe/sheet interactions, momentum an... |
| `ask-emil` | emilkowalski/skills | 55,900 | Ask which skill or flow fits your situation. A router over the skills in this repo. |
| `ask-sonner` | emilkowalski/skills | 241,200 | Guide to Sonner, the React toast library — install and wire up the Toaster, pick the right toast() call, promise and loading toasts, updating, dismissing and persisting toasts, styling, theming and ic... |
| `better-accessibility` | jakubkrehel/skills | 47,000 | Reviews and fixes keyboard and focus behavior, ARIA, accessible names, forms, screen-reader announcements, motion and zoom against WCAG 2.2. |
| `better-colors` | jakubkrehel/skills | 50,500 | Builds and checks color systems by generating palettes, naming semantic tokens, converting between formats and measuring contrast. |
| `better-interface` | jakubkrehel/skills | 47,200 | Reviews a screen, flow or whole interface across accessibility, layout, writing, typography, color, UI polish and motion, and returns one ranked report. |
| `better-layout` | jakubkrehel/skills | 48,600 | Sets grouping, alignment, reading order, responsive structure and room for translated text, so a layout holds up when it is resized, translated or mirrored. |
| `better-motion` | jakubkrehel/skills | 8,100 | Decides what should animate and builds it, with exact values for duration, easing, scale and distance and recipes for enters, exits, icon swaps, shared layout animation and drag. |
| `better-typography` | jakubkrehel/skills | 54,600 | Sets and reviews how text renders, from the type scale and spacing to font features, wrapping, truncation and punctuation. |
| `better-ui` | jakubkrehel/skills | 59,400 | Polishes surfaces and icons with exact values for border radius, optical alignment, shadows and icon states. |
| `better-writing` | jakubkrehel/skills | 45,400 | Writes and reviews interface copy, from labels and errors to empty states and confirmations, so it matches the product's voice and tells people what to do next. |
| `break` | jakubkrehel/skills | 27,400 | Renders a component you choose under every scenario that can reach it on a temporary page and stress tests it. |
| `break-ui` | emilkowalski/skills | 175,500 | Try to break a piece of UI by feeding it worst-case data — long names, unbreakable emails, one-letter names, missing fields, huge counts, zero items, long labels, non-Latin text, emoji, extreme number... |
| `build-design` | jakubkrehel/skills | 17,300 | Builds UI from a Figma file or a design image so it matches the design, using the project's existing tokens and components. |
| `choreograph` | emilkowalski/skills | 86,500 | Coordinate several elements that animate together — decide what moves, in what order, how much they overlap, and what stays still — so a group reads as one intentional motion instead of a pile of sepa... |
| `create-verification-skill` | cursor/plugins | 8,300 | Generate a project-local verification skill that drives your app the way a user does — any language, framework, or platform. Use for /create-verification-skill, \"make a control skill for this repo\",... |
| `deslop` | cursor/plugins | 14,000 | Remove AI-generated code slop and clean up code style |
| `emil-design-eng` | emilkowalski/skills | 530,700 | Emil Kowalski's design-engineering philosophy for UI polish, component design, animation decisions, and the invisible details that make software feel great. Use when building or reviewing a UI compone... |
| `explain-interface` | jakubkrehel/skills | 27,900 | Explains how a website, a visual effect or an animation was built, from a live URL or a screenshot. |
| `find-animation-opportunities` | emilkowalski/skills | 319,800 | Search a codebase or UI for places that don't animate but should, and reject everything that shouldn't. Read-only; it proposes motion with exact values, it does not implement it. Use when the user ask... |
| `fix-layout-shift` | emilkowalski/skills | 21,400 | Find and fix every layout shift in an app — content that jumps when fonts, images, or data arrive, buttons that move right before you click them, text that changes width when a number updates, and shi... |
| `gestures` | emilkowalski/skills | 75,900 | Build drag, swipe, and sheet interactions that track the finger 1:1 and stay interruptible. Use when building or fixing anything the user drags, swipes, flings, holds, or dismisses with a gesture — dr... |
| `grill-me` | mattpocock/skills | 1,700,000 | A relentless interview to sharpen a plan or design. |
| `grilling` | mattpocock/skills | 1,300,000 | Grill the user relentlessly about a plan, decision, or idea. Use when the user wants to stress-test their thinking, or uses any 'grill' trigger phrases. |
| `impeccable` | pbakaus/impeccable | 125,000 | Use when the user wants to design, redesign, shape, critique, audit, polish, simplify, harden, animate, or otherwise improve a frontend interface: websites, landing pages, dashboards, product UI, comp... |
| `improve-animations` | emilkowalski/skills | 339,900 | Survey a codebase's animation and motion code as a senior motion advisor, then produce a prioritized audit and self-contained implementation plans for other agents (or cheaper models) to execute. Read... |
| `interface-review` | jakubkrehel/skills | 33,600 | Reviews a branch, pull request or uncommitted change for the interface problems it introduced or regressed, across accessibility, layout, writing, typography, color, UI and motion. |
| `interrupt-ui` | emilkowalski/skills | 7,000 | Make every animation interruptible — interrupt each one halfway, find the ones that jump, restart, ignore clicks, or block the page, and fix the cause. Use when an animation jumps or restarts when tri... |
| `learn-taste` | emilkowalski/skills | 65,600 | Turn a session's design corrections into rules, with their why, in DESIGN.md, a project skill, or a lint check. |
| `migrate-oxlint-config` | cloudflare/oxlint-config | 917 | Migrate an existing JavaScript or TypeScript project to @cloudflare/oxlint-config with a passing baseline and one reviewable commit per rule. |
| `mobile-native` | emilkowalski/skills | 195,700 | Make a web app feel native on a phone — the small CSS and meta-tag fixes that separate "a website in a browser" from something that feels installed. Covers sticky hover states, tap highlight flashes, ... |
| `pick-ui-library` | emilkowalski/skills | 291,800 | Pick the library for a frontend task from a curated list — primitives, toasts, drawers, command menus, OTP, numbers, charts, virtualization, drag and drop, state, styling. |
| `prototype` | emilkowalski/skills | 279,500 | Build multiple genuinely different versions of a UI piece you describe, rendered behind a visual picker so you can flip through them live and promote the one that feels right. |
| `remove-animations` | emilkowalski/skills | 98,100 | Find the animations an interface doesn't need and remove them — motion on keyboard actions, high-frequency surfaces, functional data, and decoration with no purpose — then clean up what they leave beh... |
| `review-animations` | emilkowalski/skills | 378,000 | Reviews animation and motion code against a high craft bar derived from Emil Kowalski's design engineering philosophy. Default to flagging; approval is earned. |
| `state-machine` | jakubkrehel/skills | 17,500 | Renders every state of a component you choose on a throwaway page, with mock data and a switcher, so you can work on each state. |
| `thermo-nuclear-code-quality-review` | cursor/plugins | 28,500 | Run an extremely strict maintainability review for abstraction quality, giant files, and spaghetti-condition growth. Use for a thermo-nuclear code quality review, thermonuclear review, deep code quali... |
| `upskill` | jakubkrehel/skills | 6,900 | Studies a project and your past agent sessions on it, proposes the skills, hooks and automations that would have saved you the most time, then builds the ones you pick. |
| `variant` | jakubkrehel/skills | 28,600 | Builds multiple variants of a component you're working on and helps you iterate and pick one. |
| `viewport-audit` | jakubkrehel/skills | 1,300 | Audits your app at every width from phone to desktop, fixes what breaks or looks awkward and saves annotated before and after screenshots to your desktop. |
| `write-swift` | emilkowalski/skills | 218,000 | How to write modern Swift well — modeling with value types, Swift 6 data-race safety and approachable concurrency (@concurrent, main-actor-by-default, actors, task groups), protocols and generics (som... |
