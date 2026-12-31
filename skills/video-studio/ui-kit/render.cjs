// node render.cjs out.mp4 [--fps 30] [--at 1,2.5 (PNG frames instead)] [--audio mix.wav] [--page file.html] [--frames DIR (keep frames, and continue there after a stop)]
// Draws a page that has window.seek(t), window.DURATION and window.READY. Needs Playwright with Chromium, and ffmpeg.
const { spawn } = require('child_process'), fs = require('fs'), os = require('os'), path = require('path'), { pathToFileURL } = require('url')
let pw; try { pw = require('playwright') } catch { pw = require(path.join(require('child_process').execSync('npm root -g').toString().trim(), 'playwright')) }
const a = process.argv.slice(2), opt = (k, d) => { const i = a.indexOf('--' + k); return i < 0 ? d : a[i + 1] }
const out = a[0], fps = +opt('fps', 30), at = opt('at'), W = 1080, H = 1920
if (!out || out.startsWith('--')) { console.error('usage: node render.cjs out.mp4 [--fps 30] [--at 1,2.5] [--audio mix.wav] [--page file.html]'); process.exit(1) }
if (opt('audio') && !(fs.existsSync(opt('audio')) && fs.statSync(opt('audio')).isFile())) { console.error('audio file not found: ' + opt('audio')); process.exit(1) } // before the slow part
;(async () => {
  const browsers = [], errors = []
  // one browser per page: pages in one browser share a single drawing process, so 3D scenes would use one core
  const open = async () => {
    const b = await pw.chromium.launch(); browsers.push(b); const p = await b.newPage({ viewport: { width: W, height: H } })
    p.on('pageerror', e => errors.push(String(e)))
    await p.goto(pathToFileURL(path.resolve(opt('page', path.join(__dirname, 'index.html')))).href)
    await p.waitForFunction('window.READY === true', null, { timeout: 90000, polling: 100 }); return p
  }
  const draw = async (p, t, file) => { await p.evaluate(t => { window.seek(t); return new Promise(r => { const f = window.realFrame ?? requestAnimationFrame; f(() => f(r)) }) }, t); return p.screenshot(file.endsWith('.png') ? { path: file } : { path: file, type: 'jpeg', quality: 95 }) }
  if (at) { const p = await open(); for (const t of at.split(',')) await draw(p, +t, `${out.replace(/\.\w+$/, '')}-${t}.png`) }
  else {
    const keep = opt('frames'), dir = keep ?? fs.mkdtempSync(path.join(os.tmpdir(), 'uikit-')); fs.mkdirSync(dir, { recursive: true }); const first = await open(), serial = await first.evaluate('!!window.SERIAL')
    const pages = [first, ...await Promise.all(Array.from({ length: serial ? 0 : Math.min(4, os.cpus().length) - 1 }, open))]
    const n = Math.round(await pages[0].evaluate('window.DURATION') * fps); let next = 0
    await Promise.all(pages.map(async p => { for (let i; (i = next++) < n;) { const f = path.join(dir, String(i).padStart(5, '0') + '.jpg'); if (keep && fs.existsSync(f)) continue; await draw(p, i / fps, f + '.part'); fs.renameSync(f + '.part', f) } }))
    const audio = opt('audio') ? ['-i', opt('audio'), '-c:a', 'aac', '-b:a', '256k', '-shortest'] : []
    const code = await new Promise(r => spawn('ffmpeg', ['-y', '-v', 'error', '-framerate', fps, '-i', path.join(dir, '%05d.jpg'), ...audio, '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], { stdio: 'inherit' }).on('close', r))
    if (code) { process.exitCode = code; console.error('ffmpeg failed. Frames are still in ' + dir + ': run again with --frames ' + dir) } else { if (!keep) fs.rmSync(dir, { recursive: true }); console.log(`${out}: ${n} frames at ${fps} fps`) }
  }
  await Promise.all(browsers.map(b => b.close())); if (errors.length) { console.error('page errors:\n' + [...new Set(errors)].join('\n')); process.exitCode = 1 }
})()
