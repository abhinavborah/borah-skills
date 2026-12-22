#!/usr/bin/env node
// Measured layout checks L1 to L6 for one page. How to run and read it: references/checks.md.
// Exit 0 when all pass, 1 on any finding, 2 on a usage or browser error.
import { createRequire } from 'node:module';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const USAGE = `usage: node check_layout.mjs <url-or-file> [--widths 1440,390] [--words 60] [--scheme light|dark|both] [--json]
       node check_layout.mjs --self-test`;

class UsageError extends Error {}

function parseArgs(argv) {
  const out = { target: null, widths: [1440, 390], words: 60, schemes: ['light', 'dark'], json: false, selfTest: false };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--json') out.json = true;
    else if (a === '--self-test') out.selfTest = true;
    else if (a === '--widths' || a.startsWith('--widths=')) {
      const v = a === '--widths' ? argv[++i] : a.slice('--widths='.length);
      const ws = String(v ?? '').split(',').map(Number);
      if (!ws.length || ws.some((w) => !Number.isInteger(w) || w < 200 || w > 4000)) throw new UsageError(`bad --widths '${v ?? ''}': give whole numbers from 200 to 4000, comma separated`);
      out.widths = ws;
    } else if (a === '--words' || a.startsWith('--words=')) {
      const v = a === '--words' ? argv[++i] : a.slice('--words='.length);
      const n = Number(v);
      if (!Number.isInteger(n) || n < 1) throw new UsageError(`bad --words '${v ?? ''}': give a whole number of 1 or more`);
      out.words = n;
    } else if (a === '--scheme' || a.startsWith('--scheme=')) {
      const v = a === '--scheme' ? argv[++i] : a.slice('--scheme='.length);
      if (!['light', 'dark', 'both'].includes(v)) throw new UsageError(`bad --scheme '${v ?? ''}': give light, dark or both`);
      out.schemes = v === 'both' ? ['light', 'dark'] : [v];
    } else if (a.startsWith('-')) throw new UsageError(`unknown option ${a}`);
    else if (out.target) throw new UsageError('give one url or file');
    else out.target = a;
  }
  if (!out.target && !out.selfTest) throw new UsageError('missing url or file');
  return out;
}

function toUrl(target) {
  if (/^(https?|file):/i.test(target)) return target;
  if (existsSync(target)) return pathToFileURL(resolve(target)).href;
  throw new UsageError(`not a url and no such file: ${target}`);
}

// Playwright comes from the environment: PW_DIR (a node_modules folder), then NODE_PATH or a parent node_modules.
function loadPlaywright() {
  const req = createRequire(import.meta.url);
  const names = [];
  if (process.env.PW_DIR) names.push(join(resolve(process.env.PW_DIR), 'playwright'), join(resolve(process.env.PW_DIR), 'playwright-core'));
  names.push('playwright', 'playwright-core');
  for (const n of names) {
    try { return req(n); } catch { /* try the next name */ }
  }
  return null;
}

async function launch(pw) {
  try { return await pw.chromium.launch(); } catch {
    // No downloaded Chromium: use the installed Chrome.
    return await pw.chromium.launch({ channel: 'chrome' });
  }
}

// Runs inside the page. One pass per scheme and width. Returns {findings, skipped}. With layout
// false (every scheme after the first) only L5 findings are kept, so layout ids are not repeated.
function measure({ width, scheme, words: maxWords, layout }) {
  scrollTo(0, 0);
  const findings = [];
  const vw = document.documentElement.clientWidth;
  const vh = document.documentElement.clientHeight;
  const cs = (el) => getComputedStyle(el);
  const rect = (el) => el.getBoundingClientRect();
  const visible = (el) => el.checkVisibility({ checkOpacity: true, checkVisibilityCSS: true, opacityProperty: true, visibilityProperty: true });
  const inSvg = (el) => el.localName !== 'svg' && !!el.closest('svg');
  const all = [...document.body.querySelectorAll('*')].filter((el) => !inSvg(el) && !el.closest('script, style, noscript, template, head'));
  const root = document.querySelector('main') || document.body;

  function sel(el) {
    if (typeof el === 'string') return el;
    const parts = [];
    for (let e = el; e && e !== document.body && e !== document.documentElement && parts.length < 5; e = e.parentElement) {
      // Generated ids (base-ui, radix, React useId) change between builds: skip them.
      if (e.id && !/^(:|base-ui|radix|react|headlessui)|_R_|\d{3,}/.test(e.id)) { parts.unshift('#' + CSS.escape(e.id)); break; }
      let s = e.localName + [...e.classList].slice(0, 2).map((c) => '.' + CSS.escape(c)).join('');
      const same = e.parentElement ? [...e.parentElement.children].filter((c) => c.localName === e.localName) : [];
      if (same.length > 1) s += `:nth-of-type(${same.indexOf(e) + 1})`;
      parts.unshift(s);
    }
    return parts.join(' > ') || 'body';
  }
  const round = (n) => Math.round(n * 100) / 100;
  const add = (id, el, measured, limit) => findings.push({ id, width, scheme, selector: sel(el), measured: round(measured), limit: round(limit) });

  // Colours: any CSS colour (oklch included) read back as sRGB bytes through a 1 px canvas.
  const ctx = Object.assign(document.createElement('canvas'), { width: 1, height: 1 }).getContext('2d', { willReadFrequently: true });
  const colours = new Map();
  function rgba(c) {
    if (!colours.has(c)) {
      ctx.clearRect(0, 0, 1, 1);
      ctx.fillStyle = 'rgba(0,0,0,0)';
      ctx.fillStyle = c;
      ctx.fillRect(0, 0, 1, 1);
      const d = ctx.getImageData(0, 0, 1, 1).data;
      colours.set(c, [d[0], d[1], d[2], d[3] / 255]);
    }
    return colours.get(c);
  }
  const over = (top, under) => [0, 1, 2].map((i) => top[i] * top[3] + under[i] * (1 - top[3])).concat(1);
  const painted = (el) => {
    const s = cs(el);
    if (rgba(s.backgroundColor)[3] > 0 || s.backgroundImage !== 'none' || s.boxShadow !== 'none') return true;
    return ['Top', 'Right', 'Bottom', 'Left'].some((x) => parseFloat(s[`border${x}Width`]) > 0 && s[`border${x}Style`] !== 'none' && rgba(s[`border${x}Color`])[3] > 0);
  };
  const REPLACED = new Set(['img', 'svg', 'video', 'canvas', 'picture', 'iframe', 'object', 'embed', 'input', 'select', 'textarea', 'button']);
  const textRect = (n) => { const r = document.createRange(); r.selectNodeContents(n); return r.getBoundingClientRect(); };

  // L1: compare stacked blocks that share one parent, from main (or body) down 4 levels.
  // A block's visible edge is its border box when painted (background, border or shadow), else its
  // content box. It fires when its border box is more than 2 px narrower than the widest sibling's
  // border box (it is capped or inset) and its visible edge is more than 2 px narrower than the widest
  // content box among its stacked siblings, and only when the edge shows: it is painted, or its text
  // wraps to two or more lines. So padding on one sibling and margin on another still align, and
  // full-bleed bands with different padding pass. Stacked means no two siblings
  // overlap vertically. A parent that sets children side by side (a flex row or a grid with two or
  // more columns) is a row (L2), so its children are not compared. Only text and container blocks
  // count, so headings, header, footer, nav, aside, pictures, buttons and inline boxes never fire,
  // and a lone capped child (a centred container) passes.
  const lines = (el) => {
    const bottoms = new Set();
    const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    for (let n; (n = w.nextNode()) && bottoms.size < 2;) {
      if (!n.textContent.trim()) continue;
      const r = document.createRange();
      r.selectNodeContents(n);
      for (const x of r.getClientRects()) if (x.width > 0) bottoms.add(Math.round(x.bottom));
    }
    return bottoms.size;
  };
  const inner = (el) => { const s = cs(el); return rect(el).width - ['borderLeftWidth', 'borderRightWidth', 'paddingLeft', 'paddingRight'].reduce((t, k) => t + parseFloat(s[k]), 0); };
  const outer = (el) => (painted(el) ? rect(el).width : inner(el));
  const BLOCKS = new Set(['P', 'TABLE', 'UL', 'OL', 'DL', 'BLOCKQUOTE', 'PRE', 'FORM', 'FIGURE', 'DIV', 'SECTION', 'ARTICLE', 'HGROUP', 'FIELDSET']);
  const CONTAINERS = new Set(['DIV', 'SECTION', 'ARTICLE', 'HGROUP', 'FORM', 'FIELDSET']);
  const inFlow = (s) => !['absolute', 'fixed'].includes(s.position) && s.float === 'none' && !s.display.startsWith('inline') && !['contents', 'none'].includes(s.display);
  const laysRow = (s) => (/flex$/.test(s.display) && s.flexDirection.startsWith('row')) || (/grid$/.test(s.display) && s.gridTemplateColumns.trim().split(/\s+/).length > 1);
  (function l1(parent, depth) {
    const kids = [...parent.children].filter((k) => BLOCKS.has(k.tagName) && visible(k) && inFlow(cs(k)) && rect(k).height > 0);
    const rs = kids.map(rect);
    const row = laysRow(cs(parent)) || rs.some((a, i) => rs.some((b, j) => j > i && a.top < b.bottom - 1 && b.top < a.bottom - 1));
    if (kids.length >= 2 && !row) {
      const widest = Math.max(...kids.map(inner)), widestBox = Math.max(...rs.map((r) => r.width));
      kids.forEach((k, i) => { const w = outer(k); if (rs[i].width < widestBox - 2 && w < widest - 2 && (painted(k) || lines(k) > 1)) add('L1', k, w, widest - 2); });
    }
    if (depth < 4) kids.forEach((k) => { if (CONTAINERS.has(k.tagName)) l1(k, depth + 1); });
  })(root, 0);

  // L2: a row is two or more visible block children of one parent whose visible tops are within 8 px
  // and that sit side by side. Each member is at least 80 px wide and 40 px tall. At least one member
  // must be a painted panel (background, border or shadow), so plain text columns pass. A painted
  // member ends at its box; an unpainted one ends at its lowest visible content. Bottoms more than
  // 8 px apart fire. Table parts, sticky members and fixed descendants (an app sidebar) are skipped.
  const extents = new Map();
  function extent(el) {
    if (extents.has(el)) return extents.get(el);
    let e = null;
    if (visible(el)) {
      const r = rect(el);
      if (painted(el) || REPLACED.has(el.localName)) e = r.width > 0 && r.height > 0 ? [r.top, r.bottom] : null;
      else {
        let top = Infinity, bottom = -Infinity;
        for (const n of el.childNodes) {
          let x = null;
          if (n.nodeType === 3 && n.textContent.trim()) { const t = textRect(n); if (t.height > 0) x = [t.top, t.bottom]; }
          else if (n.nodeType === 1 && cs(n).position !== 'fixed') x = extent(n);
          if (x) { top = Math.min(top, x[0]); bottom = Math.max(bottom, x[1]); }
        }
        if (top < Infinity) e = [top, bottom];
      }
    }
    extents.set(el, e);
    return e;
  }
  for (const parent of all) {
    if (parent.children.length < 2 || cs(parent).display.startsWith('table') || !visible(parent)) continue;
    const members = [];
    for (const k of parent.children) {
      const s = cs(k);
      if (s.display === 'none' || s.display === 'contents' || s.display.startsWith('inline') || s.display.startsWith('table') || ['absolute', 'fixed', 'sticky'].includes(s.position)) continue;
      const r = rect(k);
      const e = extent(k);
      if (!e || r.width < 80 || e[1] - e[0] < 40) continue;
      members.push({ r, top: e[0], bottom: e[1], painted: painted(k) });
    }
    members.sort((a, b) => a.top - b.top);
    for (let i = 0; i < members.length;) {
      let j = i;
      while (j + 1 < members.length && members[j + 1].top - members[i].top <= 8) j++;
      const g = members.slice(i, j + 1).sort((a, b) => a.r.left - b.r.left);
      const side = g.length >= 2 && g.every((m, n) => n === 0 || g[n - 1].r.right <= m.r.left + 1);
      if (side && g.some((m) => m.painted)) {
        const gap = Math.max(...g.map((m) => m.bottom)) - Math.min(...g.map((m) => m.bottom));
        if (gap > 8) add('L2', parent, gap, 8);
      }
      i = j + 1;
    }
  }

  // L3: the page scrolls sideways (document scrollWidth over clientWidth). The selector names the
  // element that reaches furthest right outside any clipping box; ties go to the deepest element.
  const se = document.scrollingElement;
  if (se.scrollWidth > se.clientWidth + 1) {
    let worst = 'html', far = se.clientWidth + 1;
    for (const el of all) {
      const r = rect(el), s = cs(el);
      const right = Math.max(r.right, s.overflowX === 'visible' ? r.left + el.scrollWidth : r.right);
      if (right < far || !visible(el)) continue;
      let clipped = false;
      for (let a = el.parentElement; a && a !== document.body; a = a.parentElement) if (cs(a).overflowX !== 'visible') { clipped = true; break; }
      if (!clipped) { far = right; worst = el; }
    }
    add('L3', worst, se.scrollWidth, se.clientWidth);
  }

  // L4 (1440 px and wider): an uneven empty band. On one line of the page, the band on one side is
  // wider than 15% of the viewport and more than 10% of the viewport wider than the band on the other
  // side, so a centred column passes. Content boxes are the block that holds each visible text, plus
  // painted boxes, pictures or controls, and rows (a flex row or a grid with two or more columns and
  // two or more visible children, so a short column in a row leaves no band), each narrower than the
  // viewport: a wrapper with no text and no paint, or a full-bleed band, does not set an edge. The page is cut into lines 16 px tall,
  // and each line takes its edges from the content boxes that cross it, so a nav link at the far edge
  // sets the edge of the header lines only. It fires when uneven lines are a quarter or more of the
  // lines with content, or half or more of those in the first screen. Fixed, off-screen and tiny
  // (under 2 px) boxes are skipped. Measured is the widest band on an uneven line; limit is the
  // larger of the two thresholds on that line.
  if (width >= 1440) {
    const holders = new Set(all.filter((el) => REPLACED.has(el.localName) || painted(el) || (laysRow(cs(el)) && [...el.children].filter(visible).length >= 2)));
    const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    for (let n; (n = tw.nextNode());) {
      let b = n.parentElement;
      if (!n.textContent.trim() || !b || inSvg(b) || b.closest('script, style, noscript, template')) continue;
      while (b && b !== document.body && ['inline', 'contents'].includes(cs(b).display)) b = b.parentElement;
      if (b && b !== document.body) holders.add(b);
    }
    const boxes = [];
    for (const el of holders) {
      const s = cs(el);
      if (s.position === 'fixed') continue;
      const r = rect(el);
      if (r.width < 2 || r.height < 2 || r.width >= vw - 2 || r.right <= 0 || r.left >= vw || !visible(el)) continue;
      boxes.push({ top: r.top, bottom: r.bottom, left: Math.max(0, r.left), right: Math.min(vw, r.right) });
    }
    let lines = 0, uneven = 0, firstLines = 0, firstUneven = 0, worst = null;
    for (let y = 8; y < se.scrollHeight; y += 16) {
      let left = vw, right = 0;
      for (const b of boxes) if (b.top <= y && b.bottom > y) { left = Math.min(left, b.left); right = Math.max(right, b.right); }
      if (right <= left) continue;
      const wide = Math.max(left, vw - right), narrow = Math.min(left, vw - right);
      const limit = Math.max(0.15 * vw, narrow + 0.1 * vw);
      const bad = wide > limit;
      lines++; uneven += bad;
      if (y < vh) { firstLines++; firstUneven += bad; }
      if (bad && (!worst || wide > worst[0])) worst = [wide, limit];
    }
    if (worst && (uneven >= 0.25 * lines || (firstLines && firstUneven >= 0.5 * firstLines))) add('L4', root, worst[0], worst[1]);
  }

  // L5: contrast of each element's visible text against the nearest opaque background, composited
  // from computed colours (white under the root). Limit 4.5:1, or 3:1 for large text (24 px, or
  // 18.66 px at weight 700 or more). Text with a background image or gradient behind it is skipped
  // and counted. Partial opacity and text over a positioned picture are not seen.
  const lin = (c) => { c /= 255; return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; };
  const lum = (c) => 0.2126 * lin(c[0]) + 0.7152 * lin(c[1]) + 0.0722 * lin(c[2]);
  function ground(el) {
    const layers = [];
    for (let e = el; e; e = e.parentElement) {
      const s = cs(e);
      if (s.backgroundImage !== 'none') return null;
      const c = rgba(s.backgroundColor);
      if (c[3] > 0) { layers.push(c); if (c[3] >= 1) break; }
    }
    return layers.reduceRight((g, c) => over(c, g), [255, 255, 255, 1]);
  }
  const texts = [];
  const rated = new Set();
  let skipped = 0;
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n; (n = walker.nextNode());) {
    const el = n.parentElement;
    if (!n.textContent.trim() || !el || inSvg(el) || el.closest('script, style, noscript, template') || !visible(el)) continue;
    const tr = textRect(n);
    if (tr.width < 2 || tr.height < 2) continue;
    texts.push({ n, el, r: tr });
    if (rated.has(el)) continue;
    rated.add(el);
    const g = ground(el);
    if (!g) { skipped++; continue; }
    const s = cs(el);
    const fg = over(rgba(s.color), g);
    const [hi, lo] = [lum(fg), lum(g)].sort((a, b) => b - a);
    const ratio = (hi + 0.05) / (lo + 0.05);
    const size = parseFloat(s.fontSize);
    const limit = size >= 24 || (parseInt(s.fontWeight, 10) >= 700 && size >= 18.66) ? 3 : 4.5;
    if (ratio < limit) add('L5', el, ratio, limit);
  }

  // L6: words visible in the first viewport, limit 60 or --words. A text node counts when its box starts above
  // the fold. Nodes that touch on one line (split-letter spans) join into one word. The first
  // viewport also needs one picture at least 80 x 80 px in view: img, svg, video, canvas, picture,
  // object, embed or a background image. A product picture built from HTML (a subtree marked inert,
  // aria-hidden="true" or role="img") counts as a picture, and its text is not counted as words.
  const PICTURE_TREE = '[inert], [aria-hidden="true"], [role="img"]';
  let words = 0, prev = null;
  for (const t of texts) {
    if (t.r.top >= vh || t.r.bottom <= 0 || t.r.left >= vw || t.r.right <= 0 || t.el.closest(PICTURE_TREE)) continue;
    const joins = prev && Math.abs(prev.r.top - t.r.top) < 2 && Math.abs(t.r.left - prev.r.right) < 2 && !/\s$/.test(prev.n.textContent) && !/^\s/.test(t.n.textContent);
    words += t.n.textContent.split(/\s+/).filter((w) => /[\p{L}\p{N}]/u.test(w)).length - (joins ? 1 : 0);
    prev = t;
  }
  if (words > maxWords) add('L6', 'body', words, maxWords);
  const PICTURES = new Set(['img', 'svg', 'video', 'canvas', 'picture', 'object', 'embed']);
  const picture = all.some((el) => {
    if (!PICTURES.has(el.localName) && !el.matches(PICTURE_TREE) && !cs(el).backgroundImage.includes('url(')) return false;
    const r = rect(el);
    const w = Math.min(r.right, vw) - Math.max(r.left, 0), h = Math.min(r.bottom, vh) - Math.max(r.top, 0);
    return w >= 80 && h >= 80 && visible(el);
  });
  if (!picture) add('L6', 'body', 0, 1);

  return { findings: layout ? findings : findings.filter((f) => f.id === 'L5'), skipped };
}

async function check(browser, url, widths, schemes, words) {
  const findings = [];
  const skipped = {};
  for (const scheme of schemes) {
    skipped[scheme] = {};
    for (const width of widths) {
      const phone = width < 768;
      const context = await browser.newContext({ viewport: { width, height: phone ? 844 : 900 }, isMobile: phone, hasTouch: phone, deviceScaleFactor: phone ? 2 : 1, reducedMotion: 'reduce', colorScheme: scheme });
      try {
        const page = await context.newPage();
        await page.goto(url, { waitUntil: 'load', timeout: 30000 });
        await page.evaluate(() => document.fonts.ready);
        await page.waitForTimeout(300);
        const r = await page.evaluate(measure, { width, scheme, words, layout: scheme === schemes[0] });
        findings.push(...r.findings);
        skipped[scheme][width] = r.skipped;
      } finally {
        await context.close();
      }
    }
  }
  return { findings, skipped };
}

function report(target, widths, schemes, r) {
  const lines = [`check_layout ${target} at ${widths.join(', ')} px, ${schemes.join(' and ')}`];
  for (const f of r.findings) lines.push(`${f.id}  ${f.width}  ${f.scheme}  ${f.selector}  measured ${f.measured}  limit ${f.limit}`);
  lines.push(`L5 skipped ${schemes.flatMap((s) => widths.map((w) => `${r.skipped[s][w]} at ${w} ${s}`)).join(', ')} (text over a background image)`);
  lines.push(r.findings.length ? `FAIL ${r.findings.length} finding(s)` : 'ok 0 findings');
  return lines.join('\n');
}

// Each fixture names the ids it must fire in <meta name="expect" content="L1 L2">; good.html names none.
// A fixture may set the L6 word limit in <meta name="words" content="25">. Both schemes run.
async function selfTest(browser) {
  const dir = join(dirname(fileURLToPath(import.meta.url)), 'fixtures');
  let failed = 0;
  for (const f of readdirSync(dir).filter((x) => x.endsWith('.html')).sort()) {
    const html = readFileSync(join(dir, f), 'utf8');
    const m = html.match(/<meta name="expect" content="([^"]*)">/);
    const words = Number(html.match(/<meta name="words" content="(\d+)">/)?.[1] ?? 60);
    if (!m) { failed++; console.log(`FAIL ${f}: no expect meta`); continue; }
    const want = [...new Set(m[1].split(/\s+/).filter(Boolean))].sort().join(' ');
    const r = await check(browser, pathToFileURL(join(dir, f)).href, [1440, 390], ['light', 'dark'], words);
    const got = [...new Set(r.findings.map((x) => x.id))].sort().join(' ');
    const ok = want === got;
    if (!ok) failed++;
    console.log(`${ok ? 'ok  ' : 'FAIL'} ${f}: expect [${want}] got [${got}]`);
  }
  console.log(failed ? `self-test FAIL ${failed}` : 'self-test ok');
  return failed ? 1 : 0;
}

async function main() {
  let args;
  try { args = parseArgs(process.argv.slice(2)); } catch (e) {
    if (e instanceof UsageError) { console.error(`check_layout: ${e.message}\n${USAGE}`); return 2; }
    throw e;
  }
  const pw = loadPlaywright();
  if (!pw) {
    console.error('check_layout: playwright or playwright-core not found. Set PW_DIR to a node_modules folder that holds one, or NODE_PATH. This script adds no dependency.');
    return 2;
  }
  let url;
  try { url = args.selfTest ? null : toUrl(args.target); } catch (e) { console.error(`check_layout: ${e.message}\n${USAGE}`); return 2; }
  let browser;
  try { browser = await launch(pw); } catch (e) {
    console.error(`check_layout: could not start Chromium or Chrome: ${String(e.message).split('\n')[0]}`);
    return 2;
  }
  try {
    if (args.selfTest) return await selfTest(browser);
    let r;
    try { r = await check(browser, url, args.widths, args.schemes, args.words); } catch (e) {
      console.error(`check_layout: could not load or measure ${args.target}: ${String(e.message).split('\n')[0]}`);
      return 2;
    }
    if (args.json) console.log(JSON.stringify({ target: args.target, widths: args.widths, schemes: args.schemes, words: args.words, findings: r.findings, l5_skipped: r.skipped }, null, 2));
    else console.log(report(args.target, args.widths, args.schemes, r));
    return r.findings.length ? 1 : 0;
  } finally {
    await browser.close();
  }
}

process.exitCode = await main();
