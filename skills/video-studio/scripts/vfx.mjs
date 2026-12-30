// node vfx.mjs EFFECT OUT_DIR [seconds] [overlay.html] - turns one GameDev-AI effect into a page render.cjs can record.
// overlay.html is added on top; if it defines window.overlay(t), that runs on every frame.
// Install first: setup.sh vfx. Effects without a draw(t) function run on a fake clock that seek(t) moves forward.
import { readFile, mkdir, writeFile, readdir, access } from 'node:fs/promises'
import { homedir } from 'node:os'
import { join, resolve } from 'node:path'
import { createRequire } from 'node:module'
import { pathToFileURL } from 'node:url'

const home = join(process.env.VIDEO_STUDIO_HOME ?? join(homedir(), '.cache/video-studio'), 'vfx')
const [name, out = '.', seconds = '6', overlay] = process.argv.slice(2)
if (!name) { console.log((await readdir(join(home, 'skills'))).join('\n')); process.exit() }
const dir = join(home, 'skills', name, 'examples'), entry = join(dir, 'main.ts')
await access(entry).catch(() => { console.error(`no effect called ${name}; run without a name to list them`); process.exit(1) })
const { build } = await import(pathToFileURL(createRequire(join(home, 'package.json')).resolve('vite')).href)
const result = await build({ configFile: false, logLevel: 'error', root: dir, publicDir: false,
  build: { write: false, minify: true, assetsInlineLimit: 1e9, lib: { entry, formats: ['iife'], name: 'VFX' } } })
const { output } = [result].flat()[0], code = output.find(f => f.type === 'chunk' && f.isEntry), exact = code.exports.includes('draw')
if (/models\/\w+\.glb/.test(code.code)) console.error('note: this effect shows a character model that is not included, and its licence is not checked')
const css = output.filter(f => f.fileName.endsWith('.css')).map(f => f.source).join('\n')
const before = exact ? '' : `window.SERIAL = true; window.realFrame = requestAnimationFrame.bind(window)
  let now = 0, id = 0, queue = new Map(); const base = 1.7e12
  performance.now = () => now; Date.now = () => base + now
  window.requestAnimationFrame = f => (queue.set(++id, f), id); window.cancelAnimationFrame = i => queue.delete(i)
  window.seek = t => { while (now < t * 1000 - .01) { now += Math.min(1000 / 60, t * 1000 - now); const q = queue; queue = new Map(); q.forEach(f => f(now)) } }`
const after = exact ? 'window.seek = t => VFX.draw(t); setTimeout(() => { window.seek(0); window.READY = true }, 1500)' : 'setTimeout(() => { window.READY = true }, 1500)'
const top = overlay ? await readFile(overlay, 'utf8') : ''
const page = (await readFile(join(dir, 'index.html'), 'utf8')).replace(/<script [^>]+><\/script>/, () =>
  `<style>${css} body>*{visibility:hidden} canvas,#scene,#scene *,#overlay,#overlay *{visibility:visible} #scene{position:fixed!important;inset:0;width:100vw!important;height:100vh!important}</style><script>window.DURATION = ${Number(seconds)}\n${before}</script><script>${code.code.replaceAll('</script', '<\\/script')}</script><script>${after}</script>${top}<script>if (window.overlay) { const s = window.seek ?? (t => VFX.draw(t)); window.seek = t => { s(t); overlay(t) } }</script>`)
await mkdir(out, { recursive: true }); await writeFile(join(out, name + '.html'), page)
console.log(resolve(out, name + '.html') + (exact ? '  exact frames' : '  fake clock'))
