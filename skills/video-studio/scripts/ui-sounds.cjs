// node ui-sounds.cjs sounds.ts OUT_DIR - turns Bencho's interface sounds into WAV files (48 kHz mono).
// Noise comes from a fixed seed, so every run gives the same files.
const fs = require('fs'), path = require('path'), { stripTypeScriptTypes } = require('module')
let pw; try { pw = require('playwright') } catch { pw = require(path.join(require('child_process').execSync('npm root -g').toString().trim(), 'playwright')) }
const [src, out] = process.argv.slice(2), SR = 48000
;(async () => {
  const js = stripTypeScriptTypes(fs.readFileSync(src, 'utf8')).replace(/^export /gm, '')
  const browser = await pw.chromium.launch(), page = await browser.newPage()
  const all = await page.evaluate(async ({ js, SR }) => {
    const { SOUNDS, schedule } = new Function(js + '\nreturn { SOUNDS, schedule }')(), res = {}
    for (const [name, notes] of Object.entries(SOUNDS)) {
      let s = 7; Math.random = () => { s = (s * 16807) % 2147483647; return s / 2147483647 }
      const sec = Math.max(...notes.map(n => (n.at ?? 0) + n.ms)) / 1000 + .05
      const c = new OfflineAudioContext(1, Math.ceil(sec * SR), SR); schedule(c, notes, 0)
      res[name] = Array.from((await c.startRendering()).getChannelData(0))
    }
    return res
  }, { js, SR })
  await browser.close(); fs.mkdirSync(out, { recursive: true })
  for (const [name, x] of Object.entries(all)) {
    const peak = Math.max(...x.map(Math.abs)); if (!(peak > 0)) throw new Error(name + ' is silent')
    const b = Buffer.alloc(44 + x.length * 2); b.write('RIFF', 0); b.writeUInt32LE(36 + x.length * 2, 4); b.write('WAVEfmt ', 8); b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20); b.writeUInt16LE(1, 22)
    b.writeUInt32LE(SR, 24); b.writeUInt32LE(SR * 2, 28); b.writeUInt16LE(2, 32); b.writeUInt16LE(16, 34); b.write('data', 36); b.writeUInt32LE(x.length * 2, 40)
    x.forEach((v, i) => b.writeInt16LE(Math.round(v / peak * .9 * 32767), 44 + i * 2)); fs.writeFileSync(path.join(out, name + '.wav'), b)
  }
  console.log(Object.keys(all).length + ' sounds in ' + out)
})()
