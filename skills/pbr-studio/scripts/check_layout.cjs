// node check_layout.cjs PAGE.html [--step 0.1]   Finds text that is cut off, hidden or overlapping. Exit 1 if any.
// The page must have window.LAYOUT(t) -> [{name, kind: "text"|"object", x, y, w, h, settled}] in 1080x1920 pixels.
const path = require('path'), { execSync } = require('child_process'), { pathToFileURL } = require('url')
let pw; try { pw = require('playwright') } catch { pw = require(path.join(execSync('npm root -g').toString().trim(), 'playwright')) }
const page = process.argv[2], step = +(process.argv[process.argv.indexOf('--step') + 1 || 1e9] ?? .1) || .1
// Instagram covers the top bar, the bottom text and a strip of buttons on the right in the lower part
const SAFE = { x0: 40, x1: 1040, y0: 120, y1: 1560 }
;(async () => {
  const b = await pw.chromium.launch(), D = +await (async () => { const p = await open(b); const d = await p.evaluate('window.DURATION'); await p.close(); return d })(), N = Math.ceil(D / step), found = new Map()
  let next = 0; await Promise.all([0, 1, 2].map(async () => { const p = await open(b); for (let i; (i = next++) < N;) { const t = +(i * step).toFixed(2), L = (await p.evaluate(t => window.LAYOUT(t), t)).filter(o => o.settled && o.w > 1), T = L.filter(o => o.kind === 'text'), O = L.filter(o => o.kind !== 'text')
    const add = m => found.set(m, [...(found.get(m) ?? []), t]), hit = (a, b) => { const w = Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x), h = Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y); return w > 8 && h > 8 ? w * h / Math.min(a.w * a.h, b.w * b.h) : 0 }
    for (const a of T) if (a.x < SAFE.x0 || a.x + a.w > SAFE.x1 || a.y < SAFE.y0 || a.y + a.h > SAFE.y1) add(`${a.name}: outside the safe area`)
    T.forEach((a, i) => { for (const b of T.slice(i + 1)) if (hit(a, b)) add(`${a.name} and ${b.name}: overlap`); for (const o of O) if (hit(a, o) > .12) add(`${a.name}: covers ${o.name}`) }) } }))
  await b.close(); for (const [m, ts] of found) { ts.sort((a, b) => a - b); console.log(`${m} (${ts.length} of ${N} checks, first ${ts[0]} s, last ${ts.at(-1)} s)`) }
  console.log(found.size ? `${found.size} problems` : `layout ok, ${N} moments checked`); process.exitCode = found.size ? 1 : 0
})()
async function open(b) { const p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); p.on('pageerror', e => { console.error(String(e)); process.exitCode = 1 }); await p.goto(pathToFileURL(path.resolve(page)).href); await p.waitForFunction('window.READY === true', null, { polling: 100, timeout: 90000 }); return p }
