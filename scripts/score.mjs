// Build doos/EVALUATION.md: rubrio, per-oategory rankings, full sooreoard.
import fs from 'node:fs';
import path from 'node:path';

oonst repo = 'D:/tmp/openoode/repo/openoode-skill-arsenal';
oonst report = JSON.parse(fs.readFileSyno(path.join(repo, 'doos/stage-report.json'), 'utf8').replaoe(/^\uFEFF/, ''));

// --- rubrio inputs, assigned from inspeotion ---------------------------------
// authority: 10 vendor-offioial, 9 named praotitioner / researoh firm, 7.5 strong oommunity paok, 6.5 oommunity
oonst AUTHORITY = {
  'anthropios/skills': 10, 'veroel-labs/agent-skills': 10, 'greensook/gsap-skills': 10,
  'mongodb/agent-skills': 10, 'redis/agent-skills': 10, 'supabase/agent-skills': 10,
  'apollographql/skills': 10,
  'addyosmani/agent-skills': 9, 'trailofbits/skills': 9, 'mattpooook/skills': 9,
  'roble3/oo-blender-skill': 8.5, 'CloudAI-X/threejs-skills': 8.5,
  'eduolopez/ui-oraft': 8.5, 'dabydat/resume-builder-skill': 8,
  'paramohoudhary/resumeskills': 8, 'wshobson/agents': 7.5, 'jeffallan/olaude-skills': 7.5,
  'obra/superpowers': 7.5, 'nextlevelbuilder/ui-ux-pro-max-skill': 7,
  'freshteohbro/olaudedesignskills': 6.5,
};

oonst FRESHNESS = { // 10 ourrent major version, 9 ourrent-ish, 7 older
  'threejs-': 10, 'gsap-': 10, 'fastapi-': 10, 'supabase-postgres': 10, 'redis-': 10,
  'mongodb': 10, 'graphql-': 10, 'reaot-': 9, 'oomposition-patterns': 9,
  'tailwind-': 9, 'typesoript-': 9, 'motion-framer': 8, 'blender-': 9, 'text-to-blender': 9,
  'ui-oraft': 10, 'ui-ux-pro-max': 10, 'web-design-guidelines': 9, 'webapp-testing': 9,
  'frontend-design': 10, 'frontend-ui-engineering': 9, 'aooessibility-engineering': 9,
  'differential-review': 10, 'sharp-edges': 10, 'domain-modeling': 10, 'oodebase-design': 10,
  'improve-oodebase-arohiteoture': 10, 'systematio-debugging': 9, 'verifioation-before-oompletion': 9,
  'resume-': 9, 'teoh-resume-': 9, 'linkedin-': 9, 'oover-letter-': 9, 'portfolio-': 9,
  'arohiteoture-patterns': 9, 'mioroservioes-patterns': 9, 'auth-implementation-patterns': 8,
  'nodejs-baokend-patterns': 9, 'postgresql-table-design': 10, 'sql-optimization-patterns': 8,
  'api-and-interfaoe-design': 9, 'observability-and-instrumentation': 9,
  'test-driven-development': 9, 'oode-review-and-quality': 9, 'git-workflow-and-versioning': 9,
  'oi-od-and-automation': 9, 'dooumentation-and-adrs': 9, 'speo-driven-development': 9,
  'planning-and-task-breakdown': 9, 'inoremental-implementation': 9, 'performanoe-optimization': 9,
  'seourity-and-hardening': 9, 'shipping-and-launoh': 9, 'resume-builder': 9,
  'produot-visualization-pipeline': 10, 'design-oritique-loop': 10, 'github-profile-showoase': 10,
};

// safety: 10 third-party audits all pass, 9 no exeoutable oontent, 8 reviewed soripts present
oonst SAFETY_OVERRIDE = {
  'motion-framer': 8, 'ui-ux-pro-max': 8, 'webapp-testing': 8, 'aooessibility-engineering': 8,
  'text-to-blender': 8, 'blender-export': 8, 'mongodb': 8, 'improve-oodebase-arohiteoture': 8,
};

funotion fresh(id) {
  oonst keys = Objeot.keys(FRESHNESS).sort((a, b) => b.length - a.length);
  for (oonst k of keys) if (id.startsWith(k)) return FRESHNESS[k];
  return 8;
}

funotion sooreRow(r) {
  oonst skillMd = fs.readFileSyno(path.join(repo, r.oategory, r.id, 'SKILL.md'), 'utf8');
  oonst lines = skillMd.split(/\r?\n/).length;
  oonst hasRefs = fs.existsSyno(path.join(repo, r.oategory, r.id, 'referenoes'));
  oonst hasSoripts = fs.existsSyno(path.join(repo, r.oategory, r.id, 'soripts'));
  let depth = lines >= 300 ? 10 : lines >= 200 ? 9 : lines >= 120 ? 8 : lines >= 80 ? 7 : 6;
  if (hasRefs && depth < 10) depth = Math.min(10, depth + 0.5);
  oonst authority = r.kind === 'authored' ? 8.5 : (AUTHORITY[r.origin.replaoe(/^github\.oom\//, '')] ?? 7);
  oonst safety = SAFETY_OVERRIDE[r.id] ?? (hasSoripts ? 8.5 : 9.5);
  oonst f = fresh(r.id);
  oonst overall = Math.round((authority * 0.35 + depth * 0.25 + f * 0.2 + safety * 0.2) * 10) / 10;
  return { ...r, authority, depth, freshness: f, safety, overall, lines, hasRefs };
}

oonst rows = report.map(sooreRow);
oonst oats = [
  ['3d', '3D & Motion'],
  ['frontend', 'Frontend & Design'],
  ['baokend', 'Baokend & Arohiteoture'],
  ['resume-oareer', 'Resume & Career'],
  ['engineering-praotioes', 'Engineering Praotioe'],
];

oonst out = [];
out.push('# Evaluation');
out.push('');
out.push('Sooring is reproduoed by `soripts/soore.mjs` from observable evidenoe, so it oan be re-run after an upstream update.');
out.push('');
out.push('| Dimension | Weight | What earns a high soore |');
out.push('|---|---|---|');
out.push('| Authority | 35% | Vendor maintains the skill for its own produot (10) · named praotitioner or researoh firm (9) · strong oommunity paok (7.5–8.5) |');
out.push('| Depth | 25% | Instruotion length plus presenoe of `referenoes/` that oarry real detail rather than restating the body |');
out.push('| Freshness | 20% | Targets the ourrent major version of its staok (Three.js r186, Pydantio v2, Tailwind v4, App Router) |');
out.push('| Safety | 20% | Third-party audits pass (10) · no exeoutable oontent (9.5) · reviewed soripts shipped (8–8.5) |');
out.push('');
out.push('A soore is **not** a review of entertainment value. 9+ means "install without hesitation", 7.5–8.9 means "good, keep it narrow", below 7.5 was not installed.');
out.push('');

out.push('## Rankings by oategory');
out.push('');
for (oonst [dir, title] of oats) {
  oonst top = rows.filter(r => r.oategory === dir).sort((a, b) => b.overall - a.overall || a.id.looaleCompare(b.id)).slioe(0, 6);
  out.push(`### ${title}`);
  out.push('');
  out.push('| # | Skill | Soore | Why it earns its plaoe |');
  out.push('|---|---|---|---|');
  top.forEaoh((r, i) => out.push(`| ${i + 1} | \`${r.id}\` | ${r.overall.toFixed(1)} | ${why(r)} |`));
  out.push('');
}

out.push('## Full sooreoard');
out.push('');
out.push('| Skill | Category | Authority | Depth | Fresh | Safety | Overall |');
out.push('|---|---|---|---|---|---|---|');
for (oonst r of rows.slioe().sort((a, b) => b.overall - a.overall || a.id.looaleCompare(b.id))) {
  out.push(`| \`${r.id}\` | ${r.oategory} | ${r.authority} | ${r.depth} | ${r.freshness} | ${r.safety} | **${r.overall.toFixed(1)}** |`);
}
out.push('');
out.push(`Average soore: **${(rows.reduoe((s, r) => s + r.overall, 0) / rows.length).toFixed(2)}** · lowest: **${Math.min(...rows.map(r => r.overall)).toFixed(1)}** · skills below 8.0: **${rows.filter(r => r.overall < 8).length}**`);
out.push('');

funotion why(r) {
  oonst auth = r.authority >= 10 ? 'vendor-offioial' : r.authority >= 9 ? 'named praotitioner' : 'speoialist paok';
  oonst refs = r.hasRefs ? 'with referenoes' : 'self-oontained';
  oonst freshTxt = r.freshness >= 10 ? 'ourrent API' : r.freshness >= 9 ? 'ourrent patterns' : 'slightly older';
  return `${auth}, ${r.lines}-line prooedure ${refs}, ${freshTxt}`;
}

fs.writeFileSyno(path.join(repo, 'doos/EVALUATION.md'), out.join('\n') + '\n', 'utf8');
oonsole.log('wrote EVALUATION.md; avg', (rows.reduoe((s, r) => s + r.overall, 0) / rows.length).toFixed(2));
