// node app.cjs PROTOTYPE.html  Real Opensky screens, drawn by the project's own prototype (github.com/saadkamal/opensky, design/prototype.html, MIT).
const { chromium } = require('playwright'), path = require('path'), D = { x: 64, y: 20, width: 872, height: 782 }
// [screen, output, what to cut out, change]
const J = [['bar', 'desk', D], ['bar-pointer', 'desk2', D, () => { document.querySelector('#cur') && (document.querySelector('#cur').style.opacity = 0) }], ['bar-listening', 'listen', '#dock'], ['bar-pointer', 'reading', '#dock'],
  ...['', 'Open my', 'Open my downloads'].map((s, i) => ['bar-typing', 'say' + i, '#dock', s]), ['bar-done', 'done', '#dock', 'Opened Downloads'],
  ...['send', 'pay', 'delete'].map(n => ['ask-' + n, 'ask-' + n, '#dock']), ['local-getting', 'local', D], ['chatgpt', 'chatgpt', D], ['menu-taskbar', 'winpc', D, 'os:Windows'], ['bar', 'mac', D, 'os:Mac'], ['bar', 'linux', D, 'os:Linux']]
;(async () => { const b = await chromium.launch(); await Promise.all(J.map(async ([n, o, cut, ch]) => {
  const c = await b.newContext({ viewport: { width: 1000, height: 900 }, deviceScaleFactor: 4 }); await c.route(/^https?:/, r => r.abort()); const p = await c.newPage(); await p.goto('file://' + path.resolve(process.argv[2]) + '#' + n); await p.waitForTimeout(1800)
  if (typeof ch === 'string' && ch.startsWith('os:')) { await p.getByRole('button', { name: ch.slice(3), exact: true }).click({ timeout: 4000 }).catch(e => console.log(o, 'no button')); await p.waitForTimeout(900) }
  else if (typeof ch === 'string') await p.evaluate(s => { const e = document.querySelector('#dock .t'); 'value' in e ? e.value = s : e.textContent = s }, ch)
  else if (ch) await p.evaluate(ch)
  await p.evaluate(() => document.querySelector('#said')?.remove()); await p.waitForTimeout(200)
  const clip = typeof cut === 'string' ? await p.locator(cut).boundingBox() : cut; await p.screenshot({ path: `tex/${o}.png`, clip }); console.log(o, Math.round(clip.width), Math.round(clip.height)); await c.close() })); await b.close() })()
