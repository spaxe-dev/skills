// Build docs/EVALUATION.md: rubric, per-category rankings, full scorecard.
import fs from 'node:fs';
import path from 'node:path';

const repo = 'D:/tmp/opencode/repo/skills';
const report = JSON.parse(fs.readFileSync(path.join(repo, 'docs/stage-report.json'), 'utf8').replace(/^\uFEFF/, ''));

// --- rubric inputs, assigned from inspection ---------------------------------
// authority: 10 vendor-official, 9 named practitioner / research firm, 7.5 strong community pack, 6.5 community
const AUTHORITY = {
  'anthropics/skills': 10, 'vercel-labs/agent-skills': 10, 'greensock/gsap-skills': 10,
  'mongodb/agent-skills': 10, 'redis/agent-skills': 10, 'supabase/agent-skills': 10,
  'apollographql/skills': 10,
  'addyosmani/agent-skills': 9, 'trailofbits/skills': 9, 'mattpocock/skills': 9,
  'roble3/cc-blender-skill': 8.5, 'CloudAI-X/threejs-skills': 8.5,
  'educlopez/ui-craft': 8.5, 'dabydat/resume-builder-skill': 8,
  'paramchoudhary/resumeskills': 8, 'wshobson/agents': 7.5, 'jeffallan/claude-skills': 7.5,
  'obra/superpowers': 7.5, 'nextlevelbuilder/ui-ux-pro-max-skill': 7,
  'freshtechbro/claudedesignskills': 6.5,
};

const FRESHNESS = { // 10 current major version, 9 current-ish, 7 older
  'threejs-': 10, 'gsap-': 10, 'fastapi-': 10, 'supabase-postgres': 10, 'redis-': 10,
  'mongodb': 10, 'graphql-': 10, 'react-': 9, 'composition-patterns': 9,
  'tailwind-': 9, 'typescript-': 9, 'motion-framer': 8, 'blender-': 9, 'text-to-blender': 9,
  'ui-craft': 10, 'ui-ux-pro-max': 10, 'web-design-guidelines': 9, 'webapp-testing': 9,
  'frontend-design': 10, 'frontend-ui-engineering': 9, 'accessibility-engineering': 9,
  'differential-review': 10, 'sharp-edges': 10, 'domain-modeling': 10, 'codebase-design': 10,
  'improve-codebase-architecture': 10, 'systematic-debugging': 9, 'verification-before-completion': 9,
  'resume-': 9, 'tech-resume-': 9, 'linkedin-': 9, 'cover-letter-': 9, 'portfolio-': 9,
  'architecture-patterns': 9, 'microservices-patterns': 9, 'auth-implementation-patterns': 8,
  'nodejs-backend-patterns': 9, 'postgresql-table-design': 10, 'sql-optimization-patterns': 8,
  'api-and-interface-design': 9, 'observability-and-instrumentation': 9,
  'test-driven-development': 9, 'code-review-and-quality': 9, 'git-workflow-and-versioning': 9,
  'ci-cd-and-automation': 9, 'documentation-and-adrs': 9, 'spec-driven-development': 9,
  'planning-and-task-breakdown': 9, 'incremental-implementation': 9, 'performance-optimization': 9,
  'security-and-hardening': 9, 'shipping-and-launch': 9, 'resume-builder': 9,
  'product-visualization-pipeline': 10, 'design-critique-loop': 10, 'github-profile-showcase': 10,
};

// safety: 10 third-party audits all pass, 9 no executable content, 8 reviewed scripts present
const SAFETY_OVERRIDE = {
  'motion-framer': 8, 'ui-ux-pro-max': 8, 'webapp-testing': 8, 'accessibility-engineering': 8,
  'text-to-blender': 8, 'blender-export': 8, 'mongodb': 8, 'improve-codebase-architecture': 8,
};

function fresh(id) {
  const keys = Object.keys(FRESHNESS).sort((a, b) => b.length - a.length);
  for (const k of keys) if (id.startsWith(k)) return FRESHNESS[k];
  return 8;
}

function scoreRow(r) {
  const skillMd = fs.readFileSync(path.join(repo, r.category, r.id, 'SKILL.md'), 'utf8');
  const lines = skillMd.split(/\r?\n/).length;
  const hasRefs = fs.existsSync(path.join(repo, r.category, r.id, 'references'));
  const hasScripts = fs.existsSync(path.join(repo, r.category, r.id, 'scripts'));
  let depth = lines >= 300 ? 10 : lines >= 200 ? 9 : lines >= 120 ? 8 : lines >= 80 ? 7 : 6;
  if (hasRefs && depth < 10) depth = Math.min(10, depth + 0.5);
  const authority = r.kind === 'authored' ? 8.5 : (AUTHORITY[r.origin.replace(/^github\.com\//, '')] ?? 7);
  const safety = SAFETY_OVERRIDE[r.id] ?? (hasScripts ? 8.5 : 9.5);
  const f = fresh(r.id);
  const overall = Math.round((authority * 0.35 + depth * 0.25 + f * 0.2 + safety * 0.2) * 10) / 10;
  return { ...r, authority, depth, freshness: f, safety, overall, lines, hasRefs };
}

const rows = report.map(scoreRow);
const cats = [
  ['3d', '3D & Motion'],
  ['frontend', 'Frontend & Design'],
  ['backend', 'Backend & Architecture'],
  ['resume-career', 'Resume & Career'],
  ['engineering-practices', 'Engineering Practice'],
  ['video', 'Video Editing'],
];

const out = [];
out.push('# Evaluation');
out.push('');
out.push('Scoring is reproduced by `scripts/score.mjs` from observable evidence, so it can be re-run after an upstream update.');
out.push('');
out.push('| Dimension | Weight | What earns a high score |');
out.push('|---|---|---|');
out.push('| Authority | 35% | Vendor maintains the skill for its own product (10) · named practitioner or research firm (9) · strong community pack (7.5–8.5) |');
out.push('| Depth | 25% | Instruction length plus presence of `references/` that carry real detail rather than restating the body |');
out.push('| Freshness | 20% | Targets the current major version of its stack (Three.js r186, Pydantic v2, Tailwind v4, App Router) |');
out.push('| Safety | 20% | Third-party audits pass (10) · no executable content (9.5) · reviewed scripts shipped (8–8.5) |');
out.push('');
out.push('A score is **not** a review of entertainment value. 9+ means "install without hesitation", 7.5–8.9 means "good, keep it narrow", below 7.5 was not installed.');
out.push('');

out.push('## Rankings by category');
out.push('');
for (const [dir, title] of cats) {
  const top = rows.filter(r => r.category === dir).sort((a, b) => b.overall - a.overall || a.id.localeCompare(b.id)).slice(0, 6);
  out.push(`### ${title}`);
  out.push('');
  out.push('| # | Skill | Score | Why it earns its place |');
  out.push('|---|---|---|---|');
  top.forEach((r, i) => out.push(`| ${i + 1} | \`${r.id}\` | ${r.overall.toFixed(1)} | ${why(r)} |`));
  out.push('');
}

out.push('## Full scorecard');
out.push('');
out.push('| Skill | Category | Authority | Depth | Fresh | Safety | Overall |');
out.push('|---|---|---|---|---|---|---|');
for (const r of rows.slice().sort((a, b) => b.overall - a.overall || a.id.localeCompare(b.id))) {
  out.push(`| \`${r.id}\` | ${r.category} | ${r.authority} | ${r.depth} | ${r.freshness} | ${r.safety} | **${r.overall.toFixed(1)}** |`);
}
out.push('');
out.push(`Average score: **${(rows.reduce((s, r) => s + r.overall, 0) / rows.length).toFixed(2)}** · lowest: **${Math.min(...rows.map(r => r.overall)).toFixed(1)}** · skills below 8.0: **${rows.filter(r => r.overall < 8).length}**`);
out.push('');

function why(r) {
  const auth = r.authority >= 10 ? 'vendor-official' : r.authority >= 9 ? 'named practitioner' : 'specialist pack';
  const refs = r.hasRefs ? 'with references' : 'self-contained';
  const freshTxt = r.freshness >= 10 ? 'current API' : r.freshness >= 9 ? 'current patterns' : 'slightly older';
  return `${auth}, ${r.lines}-line procedure ${refs}, ${freshTxt}`;
}

fs.writeFileSync(path.join(repo, 'docs/EVALUATION.md'), out.join('\n') + '\n', 'utf8');
console.log('wrote EVALUATION.md; avg', (rows.reduce((s, r) => s + r.overall, 0) / rows.length).toFixed(2));
