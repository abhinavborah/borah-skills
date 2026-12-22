#!/usr/bin/env node
// Build the new-direction moodboard PDF from a data file.
//
// Usage:
//   node moodboard_pdf.mjs <data.json> <out.pdf> [--allow-tracked]
//                                                     validate, fill the template, print A4 landscape;
//                                                     stops when other sites' screenshots or the PDF
//                                                     could be committed, unless --allow-tracked
//   node moodboard_pdf.mjs --shot <page.html|url> <out.png> [width] [height]
//                                                     render one sample screen (default 1440 x 900)
//   node moodboard_pdf.mjs --self-test                check the validator (no browser)
//
// Exit: 0 ok, 1 invalid data or screenshots in a committable folder, 2 usage, playwright or browser error.
// Playwright comes from the environment: NODE_PATH, or PW_DIR pointing at a node_modules folder.
// The page may load only file: and data: URLs (and, for --shot, the target's own origin);
// every other request is aborted and reported.
import { readFileSync, existsSync, statSync } from 'node:fs';
import { dirname, resolve, extname, join } from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { execFileSync } from 'node:child_process';

const HERE = dirname(fileURLToPath(import.meta.url));
const TEMPLATE = resolve(HERE, '../assets/moodboard/moodboard.html');
const MIME = { '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml' };
const HEX = /^#[0-9a-fA-F]{6}$/;
const DATE = /^\d{4}-\d{2}-\d{2}$/;
const ID = /^[a-z0-9]+(-[a-z0-9]+)*$/;
const PRESET_KEYS = ['id', 'name', 'modes', 'fits', 'does_not_fit', 'origin'];
const PRESET_SECTIONS = ['Look in one line', 'Tokens', 'Type', 'Layout', 'Motion', 'Signature move', 'Bans', 'Checks'];
const LIMITS = { refs: [6, 8], directions: [2, 3], swatches: [3, 6], type: [1, 3], compare: 3 };

const text = v => typeof v === 'string' && v.trim() !== '' && !v.includes('\n');

// Returns a list of problems with a preset file's text; empty when it follows the plan schema.
export function checkPreset(src, id) {
  const errs = [];
  const m = src.match(/^---\n([\s\S]*?)\n---\n/);
  if (!m) return ['no frontmatter'];
  const fm = Object.fromEntries(m[1].split('\n').map(l => l.split(/:(.*)/s)).filter(p => p.length > 1).map(([k, v]) => [k.trim(), v.trim()]));
  for (const k of PRESET_KEYS) if (!fm[k]) errs.push(`frontmatter key "${k}" missing`);
  if (id && fm.id && fm.id !== id) errs.push(`frontmatter id "${fm.id}" is not "${id}"`);
  const found = [...src.matchAll(/^## (.+)$/gm)].map(x => x[1].trim());
  const order = found.filter(h => PRESET_SECTIONS.includes(h));
  if (order.join('|') !== PRESET_SECTIONS.join('|')) errs.push(`sections must be, in order: ${PRESET_SECTIONS.join(', ')}; found: ${found.join(', ')}`);
  return errs;
}

// Returns a list of problems; empty when the data can build a moodboard.
export function validate(d, base) {
  const errs = [];
  const file = (p, where) => {
    if (!text(p) || /^[a-z]+:/i.test(p)) return errs.push(`${where}: must be a local file path`);
    const abs = resolve(base, p);
    if (!existsSync(abs)) return errs.push(`${where}: file not found: ${p}`);
    if (where.endsWith('image') || where.endsWith('screen')) {
      if (!MIME[extname(abs).toLowerCase()]) errs.push(`${where}: use png, jpg, webp or svg`);
    }
  };
  const count = (arr, [lo, hi], where) => {
    if (!Array.isArray(arr) || arr.length < lo || arr.length > hi) errs.push(`${where}: need ${lo} to ${hi}, got ${Array.isArray(arr) ? arr.length : 'none'}`);
    return Array.isArray(arr) ? arr : [];
  };
  for (const k of ['title', 'brief', 'by']) if (!text(d[k])) errs.push(`${k}: one line of text required`);
  if (text(d.brief) && d.brief.length > 160) errs.push('brief: keep it to one line of 160 characters or fewer');
  if (!DATE.test(d.date || '')) errs.push('date: use YYYY-MM-DD');

  count(d.refs, LIMITS.refs, 'refs').forEach((r, i) => {
    const w = `refs[${i}]`;
    for (const k of ['title', 'kind', 'seen', 'why']) if (!text(r[k])) errs.push(`${w}.${k}: one line of text required`);
    for (const k of ['seen', 'why']) if (text(r[k]) && r[k].length > 120) errs.push(`${w}.${k}: keep it to 120 characters or fewer`);
    if (!/^https?:\/\/\S+$/.test(r.url || '')) errs.push(`${w}.url: an http or https link required`);
    if (!DATE.test(r.date || '')) errs.push(`${w}.date: the date it was opened, YYYY-MM-DD`);
    file(r.image, `${w}.image`);
  });

  const dirs = count(d.directions, LIMITS.directions, 'directions');
  const ids = new Set();
  dirs.forEach((x, i) => {
    const w = `directions[${i}]`;
    if (!ID.test(x.id || '')) errs.push(`${w}.id: lowercase words joined by hyphens`);
    else if (ids.has(x.id)) errs.push(`${w}.id: "${x.id}" used twice`);
    ids.add(x.id);
    for (const k of ['name', 'look', 'layout', 'fits', 'does_not_fit', 'checks']) if (!text(x[k])) errs.push(`${w}.${k}: one line of text required`);
    count(x.swatches, LIMITS.swatches, `${w}.swatches`).forEach((s, j) => {
      if (!text(s.name)) errs.push(`${w}.swatches[${j}].name: required`);
      if (!HEX.test(s.hex || '')) errs.push(`${w}.swatches[${j}].hex: use #RRGGBB`);
    });
    count(x.type, LIMITS.type, `${w}.type`).forEach((t, j) => {
      for (const k of ['role', 'name', 'family', 'license', 'sample']) if (!text(t[k])) errs.push(`${w}.type[${j}].${k}: required`);
    });
    file(x.screen, `${w}.screen`);
    file(x.preset, `${w}.preset`);
    if (text(x.preset) && existsSync(resolve(base, x.preset))) {
      for (const e of checkPreset(readFileSync(resolve(base, x.preset), 'utf8'), x.id)) errs.push(`${w}.preset: ${e}`);
    }
  });
  // A recolour keeps the faces and the layout of another direction and changes only colour. This catches
  // only the plain case: the same face names and the same layout line (case and outer spaces ignored).
  const key = x => JSON.stringify([(x.type || []).map(t => t.name).sort(), String(x.layout || '').trim().toLowerCase()]);
  for (let i = 0; i < dirs.length; i++) for (let j = i + 1; j < dirs.length; j++) {
    if (key(dirs[i]) === key(dirs[j])) errs.push(`directions[${j}]: same face names and layout line as directions[${i}]; a recolour is not a new direction`);
  }

  if (!Array.isArray(d.compare) || d.compare.length < LIMITS.compare) errs.push(`compare: need at least ${LIMITS.compare} rows`);
  (Array.isArray(d.compare) ? d.compare : []).forEach((r, i) => {
    if (!text(r.label)) errs.push(`compare[${i}].label: required`);
    if (!Array.isArray(r.values) || r.values.length !== dirs.length || !r.values.every(text)) errs.push(`compare[${i}].values: one line per direction (${dirs.length})`);
  });
  (d.fonts || []).forEach((f, i) => {
    if (!text(f.family)) errs.push(`fonts[${i}].family: required`);
    file(f.file, `fonts[${i}].file`);
  });
  return errs;
}

function dataUri(abs) {
  return `data:${MIME[extname(abs).toLowerCase()]};base64,${readFileSync(abs).toString('base64')}`;
}

// True when the path is inside a git work tree and not ignored, so it could be committed.
function committable(abs) {
  try { execFileSync('git', ['-C', dirname(abs), 'check-ignore', '-q', abs], { stdio: 'ignore' }); return false; }
  catch (e) { return e.status === 1; }
}

// Paths that would put other sites' screenshots where git can commit them: each real reference
// image, and the PDF when it holds at least one. Placeholders are the agent's own drawings.
export function riskyPaths(d, base, outAbs, isCommittable = committable) {
  const shots = d.refs.filter(r => !r.placeholder).map(r => resolve(base, r.image));
  return (shots.length ? [outAbs, ...shots] : []).filter(isCommittable);
}

function loadPlaywright() {
  const req = createRequire(import.meta.url);
  for (const name of ['playwright', 'playwright-core']) {
    const tries = process.env.PW_DIR ? [join(resolve(process.env.PW_DIR), name), name] : [name];
    for (const t of tries) { try { return req(t); } catch { /* try the next */ } }
  }
  console.error('moodboard_pdf: playwright not found. Set NODE_PATH or PW_DIR to a node_modules folder that has playwright or playwright-core.');
  process.exit(2);
}

async function withPage(fn, origin = null) {
  const pw = loadPlaywright();
  let browser;
  // Playwright's own chromium first, then an installed Chrome when its browser download is missing.
  const fails = [];
  for (const opts of [{}, { channel: 'chrome' }]) {
    try { browser = await pw.chromium.launch(opts); break; }
    catch (e) { fails.push(`cannot start ${opts.channel || 'chromium'}: ${e.message.split('\n')[0]}`); }
  }
  if (!browser) { console.error(fails.map(f => `moodboard_pdf: ${f}`).join('\n')); process.exit(2); }
  const blocked = [];
  try {
    const page = await browser.newPage();
    await page.route('**/*', r => {
      const u = r.request().url();
      if (u.startsWith('file:') || u.startsWith('data:') || (origin && u.startsWith(origin))) return r.continue();
      blocked.push(u);
      return r.abort();
    });
    await fn(page);
  } finally { await browser.close(); }
  if (blocked.length) console.error(`moodboard_pdf: blocked ${blocked.length} outside request(s), first: ${blocked[0]}`);
}

async function build(dataPath, out, allowTracked = false) {
  const base = dirname(resolve(dataPath));
  let d;
  try { d = JSON.parse(readFileSync(dataPath, 'utf8')); }
  catch (e) { console.error(`moodboard_pdf: cannot read ${dataPath}: ${e.message}`); process.exit(2); }
  const errs = validate(d, base);
  if (errs.length) { console.error(errs.map(e => `invalid: ${e}`).join('\n')); process.exit(1); }
  const outAbs = resolve(out);
  const risky = riskyPaths(d, base, outAbs);
  if (risky.length && !allowTracked) {
    console.error(`moodboard_pdf: stop: ${risky.length} path(s) with other sites' screenshots are in a git work tree and not ignored. Add the folder to .gitignore, or pass --allow-tracked. Paths:\n${risky.join('\n')}`);
    process.exit(1);
  }

  const payload = {
    ...d,
    refs: d.refs.map(r => ({ ...r, image: dataUri(resolve(base, r.image)) })),
    directions: d.directions.map(x => ({ ...x, screen: dataUri(resolve(base, x.screen)) })),
    fonts: (d.fonts || []).map(f => ({ family: f.family, url: pathToFileURL(resolve(base, f.file)).href })),
  };
  let pages = 0;
  await withPage(async page => {
    await page.goto(pathToFileURL(TEMPLATE).href);
    pages = await page.evaluate(data => window.fillMoodboard(data), payload);
    await page.evaluate(() => Promise.all([document.fonts.ready, ...[...document.images].map(i => i.decode().catch(() => {}))]));
    await page.pdf({ path: outAbs, preferCSSPageSize: true, printBackground: true });
  });
  const mb = statSync(outAbs).size / 1e6;
  console.log(`moodboard_pdf: wrote ${outAbs} (${pages} pages, ${mb.toFixed(2)} MB)`);
  if (mb > 3) console.error('moodboard_pdf: over 3 MB; use smaller or JPEG screenshots');
  if (risky.length) console.error(`moodboard_pdf: warning: --allow-tracked given; ${risky.length} path(s) with other sites' screenshots can be committed, first: ${risky[0]}`);
}

async function shot(target, out, width = 1440, height = 900) {
  const url = /^https?:|^file:/.test(target) ? target : pathToFileURL(resolve(target)).href;
  await withPage(async page => {
    await page.setViewportSize({ width: Number(width), height: Number(height) });
    await page.goto(url, { waitUntil: 'load' });
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: resolve(out) });
  }, /^https?:/.test(url) ? new URL(url).origin + '/' : null);
  console.log(`moodboard_pdf: wrote ${resolve(out)} at ${width} x ${height}`);
}

function selfTest() {
  const samplePath = resolve(HERE, '../assets/moodboard/sample.json');
  const base = dirname(samplePath);
  const sample = JSON.parse(readFileSync(samplePath, 'utf8'));
  const copy = () => JSON.parse(JSON.stringify(sample));
  const expect = (name, d, needle) => {
    const errs = validate(d, base);
    const ok = needle === null ? errs.length === 0 : errs.some(e => e.includes(needle));
    if (!ok) { console.error(`self-test failed: ${name}\n${errs.join('\n') || '(no errors)'}`); process.exit(1); }
  };
  expect('sample is valid', copy(), null);
  let d = copy(); d.refs = d.refs.slice(0, 5); expect('5 refs rejected', d, 'refs: need 6 to 8');
  d = copy(); d.directions.push({ ...d.directions[0], id: 'four' }); d.compare.forEach(r => r.values.push('x'));
  expect('4 directions rejected', d, 'directions: need 2 to 3');
  d = copy(); d.directions[1] = { ...d.directions[0], id: 'recolour', swatches: d.directions[1].swatches };
  expect('recolour rejected', d, 'a recolour is not a new direction');
  d = copy(); d.refs[0].date = 'yesterday'; expect('undated ref rejected', d, 'refs[0].date');
  d = copy(); d.refs[3].seen = 'x'.repeat(121); expect('long seen rejected', d, 'refs[3].seen');
  d = copy(); d.refs[1].url = 'example.com'; expect('bare url rejected', d, 'refs[1].url');
  d = copy(); d.refs[2].image = 'https://example.com/a.png'; expect('remote image rejected', d, 'must be a local file path');
  d = copy(); d.directions[0].swatches[0].hex = 'red'; expect('bad hex rejected', d, 'use #RRGGBB');
  d = copy(); d.compare[0].values.pop(); expect('short compare row rejected', d, 'compare[0].values');
  const preset = readFileSync(resolve(base, sample.directions[0].preset), 'utf8');
  if (checkPreset(preset, 'rule-sheet').length) { console.error('self-test failed: sample preset'); process.exit(1); }
  if (!checkPreset(preset.replace('## Motion', '## Movement'), 'rule-sheet').some(e => e.includes('sections'))) { console.error('self-test failed: missing section not found'); process.exit(1); }
  if (!checkPreset(preset.replace('origin:', 'source:'), 'rule-sheet').some(e => e.includes('origin'))) { console.error('self-test failed: missing key not found'); process.exit(1); }
  const out = resolve(base, 'out.pdf');
  if (riskyPaths(copy(), base, out, () => true).length) { console.error('self-test failed: placeholders only, nothing is risky'); process.exit(1); }
  d = copy(); delete d.refs[2].placeholder;
  const risky = riskyPaths(d, base, out, () => true);
  if (risky.length !== 2 || risky[0] !== out || risky[1] !== resolve(base, d.refs[2].image)) { console.error(`self-test failed: real screenshot in a committable folder not found: ${risky}`); process.exit(1); }
  if (riskyPaths(d, base, out, () => false).length) { console.error('self-test failed: ignored folder flagged'); process.exit(1); }
  console.log('self-test ok (16 cases)');
}

const argv = process.argv.slice(2);
const allowTracked = argv.includes('--allow-tracked');
const [a, b, c, ...rest] = argv.filter(x => x !== '--allow-tracked');
if (a === '--self-test') selfTest();
else if (a === '--shot' && b && c) await shot(b, c, ...rest);
else if (a && b && !a.startsWith('--')) await build(a, b, allowTracked);
else { console.error('usage: moodboard_pdf.mjs <data.json> <out.pdf> [--allow-tracked] | --shot <page.html|url> <out.png> [width] [height] | --self-test'); process.exit(2); }
