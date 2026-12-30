// What is drawn on the phone and on the monitor, the word times and small helpers. No 3D here.
import { THREE } from 'pbr-studio'
import WORDS from './words.json'

export { WORDS }
export const INK = '#10131c'
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k, seg = (t, a, b) => cl((t - a) / (b - a))
const io = x => (x = cl(x), x < .5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2), out = x => 1 - (1 - cl(x)) ** 3
const spring = (t, a, k = 9, w = 15) => t <= a ? 0 : 1 - Math.exp(-k * (t - a)) * Math.cos(w * (t - a))
const bump = (t, a, d = .3) => { const x = (t - a) / d; return x < 0 || x > 1 ? 0 : Math.sin(x * Math.PI) }
const rnd = i => { const s = Math.sin(i * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s) }
// time of the nth spoken word that starts with w
const at = (w, n = 1) => { const f = WORDS.filter(x => x[0].toLowerCase().replace(/[^a-z0-9']/g, '') === w)[n - 1]; if (!f) throw Error('word ' + w + ' ' + n); return f[1] }
const END = WORDS.at(-1)[2], DUR = Math.round((END + .75) * 60) / 60
const T = { desk: at('put'), wake: at('runs'), taps: at('one'), t1: at('tap'), open: at('open'), t2: at('tap', 2), mute: at('muted'), t3: at('tap', 3), macro: at('macro'), run: at('runs', 2),
  price: at('a', 2), n16: at('sixteen'), zero: at('zero'), box: at("it's"), name: at('phonebox'), stars: at('stars'), claude: at('it', 4), wid: at('you'), n172: at('hundred'), works: at('it', 3), win: at('windows'), mac: at('mac'), lin: at('linux'), ask: at('asks'), allow: at('tap', 4), done: at('allow'),
  root: at('no'), acc: at('no', 2), care: at('but'), fake: at('fake'), cta: at('so'), deck: at('deck', 2), send: at('send'), link: at('real') }
function screen(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d'), map = new THREE.CanvasTexture(c); map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 8
  return { map, mat: new THREE.MeshBasicMaterial({ map, toneMapped: false }), paint: (...a) => { draw(x, w, h, ...a); map.needsUpdate = true } } }
const still = (w, h, draw) => { const s = screen(w, h, draw); s.paint(); return s.mat }
const rr = (x, a, b, w, h, r, f) => { x.fillStyle = f; x.beginPath(); x.roundRect(a, b, w, h, r); x.fill() }
const text = (x, s, a, b, size, f, font = 'Clash', al = 'center') => { x.font = `${size}px ${font}`; x.textAlign = al; x.textBaseline = 'middle'; x.fillStyle = f; x.fillText(s, a, b) }

// ---- icons, drawn at 100 x 100 around 0,0
const ICON = {
  apps: (x, c) => { for (const [a, b] of [[-24, -24], [24, -24], [-24, 24], [24, 24]]) rr(x, a - 19, b - 19, 38, 38, 10, c) },
  mic: (x, c, off) => { rr(x, -17, -46, 34, 60, 17, c); x.strokeStyle = c; x.lineWidth = 9; x.lineCap = 'round'; x.beginPath(); x.arc(0, -4, 31, .15, Math.PI - .15); x.moveTo(0, 28); x.lineTo(0, 44); x.moveTo(-18, 45); x.lineTo(18, 45); x.stroke(); if (off) { x.lineWidth = 11; x.beginPath(); x.moveTo(-40, -42); x.lineTo(40, 42); x.stroke() } },
  bolt: (x, c) => { x.fillStyle = c; x.beginPath(); [[10, -48], [-32, 8], [-4, 8], [-12, 48], [32, -12], [4, -12]].forEach(p => x.lineTo(...p)); x.fill() },
  note: (x, c) => { x.fillStyle = c; x.beginPath(); x.arc(-20, 28, 16, 0, 7); x.arc(28, 18, 16, 0, 7); x.fill(); x.fillRect(-11, -36, 9, 64); x.fillRect(35, -46, 9, 64); x.beginPath(); [[-11, -36], [44, -46], [44, -26], [-11, -16]].forEach(p => x.lineTo(...p)); x.fill() },
  bulb: (x, c) => { x.fillStyle = c; x.beginPath(); x.arc(0, -10, 32, 0, 7); x.fill(); rr(x, -16, 18, 32, 14, 4, c); rr(x, -11, 36, 22, 10, 5, c) },
  play: (x, c) => { x.fillStyle = c; x.beginPath(); [[-26, -38], [40, 0], [-26, 38]].forEach(p => x.lineTo(...p)); x.fill() },
  code: (x, c) => { x.strokeStyle = c; x.lineWidth = 12; x.lineCap = x.lineJoin = 'round'; x.beginPath(); x.moveTo(-22, -26); x.lineTo(-46, 0); x.lineTo(-22, 26); x.moveTo(22, -26); x.lineTo(46, 0); x.lineTo(22, 26); x.moveTo(8, -36); x.lineTo(-8, 36); x.stroke() },
  mail: (x, c) => { rr(x, -44, -32, 88, 64, 10, c); x.strokeStyle = INK; x.lineWidth = 7; x.beginPath(); x.moveTo(-36, -22); x.lineTo(0, 8); x.lineTo(36, -22); x.stroke() },
}
const icon = (x, n, a, b, s, c, o) => { x.save(); x.translate(a, b); x.scale(s, s); ICON[n](x, c, o); x.restore() }

const KEYS = [['apps', 'Apps', '#4f7cff'], ['mic', 'Mic', '#36c98f'], ['bolt', 'Macro', '#ffc629'], ['note', 'Music', '#ff8a5c'], ['bulb', 'Lights', '#8a63ff'], ['play', 'Record', '#f0443a']]
const PW = 540, PH = 1100
const phoneS = screen(PW, PH, (x, w, h, t) => {
  const mode = t < T.wake ? 'off' : t < T.wid - .05 ? 'deck' : t < T.claude ? 'many' : t < T.root ? 'claude' : t < T.care ? 'deck' : t < T.cta ? 'warn' : 'dm'
  x.fillStyle = mode === 'off' ? '#232a3a' : mode === 'warn' ? '#2a0f12' : '#0d111d'; x.fillRect(0, 0, w, h)
  if (mode === 'off') { text(x, '10:24', w / 2, 210, 120, '#8b95ad'); text(x, 'last used 2 years ago', w / 2, 305, 38, '#69748f', 'Gen') }
  if (mode !== 'off') { text(x, '10:24', 60, 48, 32, '#fff', 'Gen', 'left'); rr(x, w - 100, 36, 48, 24, 7, '#36c98f') }
  if (mode === 'deck') {
    KEYS.forEach(([ic, name, c], i) => { const k = spring(t, (t < T.root ? T.wake : T.root) + i * .05, 12, 14), px = 42 + (i % 2) * 238, py = 96 + (i >> 1) * 246, hit = [T.t1, T.t2, T.t3][i], p = hit === undefined ? 0 : bump(t, hit - .02, .3), muted = i === 1 && t > T.t2 + .05 && t < T.box
      x.save(); x.translate(px + 109, py + 113); const s = Math.max(.01, k) * (1 - p * .12); x.scale(s, s); rr(x, -109, -113, 218, 226, 40, muted ? '#f0443a' : p ? '#fff' : c); const fg = i === 2 && !p ? INK : p ? c : '#fff'; icon(x, ic, 0, -24, .98, fg, muted); text(x, muted ? 'Muted' : name, 0, 72, 38, fg, 'Gen'); x.restore() })
    const cpu = .34 + .1 * Math.sin(t * 2.1) + .05 * Math.sin(t * 5.3); rr(x, 42, 842, 456, 200, 40, '#1a2134'); text(x, 'CPU', 80, 892, 34, '#9fb0d8', 'Gen', 'left'); text(x, Math.round(cpu * 100) + '%', 460, 892, 52, '#fff', 'Clash', 'right')
    for (let i = 0; i < 19; i++) { const v = .4 + .3 * Math.sin(i * .7 + t * 3) + .2 * Math.sin(i * 1.9 - t * 2); rr(x, 80 + i * 20.4, 1015 - 72 * cl(v, .1, 1), 13, 72 * cl(v, .1, 1), 5, '#36c98f') }
  }
  if (mode === 'many') { const y0 = 100 - 900 * io(seg(t, T.wid, T.claude)) - 40 * (t - T.wid); x.save(); x.beginPath(); x.rect(0, 80, w, h); x.clip()
    const C = ['#4f7cff', '#36c98f', '#ffc629', '#ff8a5c', '#8a63ff', '#f0443a', '#1f2b4a'], N = Object.keys(ICON); let y = y0
    for (let r = 0; r < 14; r++) { const wide = r % 3 === 2, hh = wide ? 190 : 146; if (y > -200 && y < h) for (let c = 0; c < (wide ? 1 : 3); c++) { const i = r * 3 + c, cw = wide ? 456 : 142, px = 42 + c * 157, col = C[(i * 5 + r) % 7]; rr(x, px, y, cw, hh, 34, col); if (!wide) icon(x, N[i % N.length], px + 71, y + 73, .8, col === '#ffc629' ? INK : '#fff'); else if (r % 2) { for (let b = 0; b < 16; b++) { const v = 24 + 110 * Math.abs(Math.sin(b * .8 + t * 4)); rr(x, px + 34 + b * 25, y + 95 - v / 2, 14, v, 7, '#fff') } } else { rr(x, px + 34, y + 120, 388, 24, 12, 'rgba(255,255,255,.35)'); rr(x, px + 34, y + 120, 388 * (.3 + .5 * seg(t, T.wid, T.claude)), 24, 12, '#fff'); rr(x, px + 34, y + 50, 210, 30, 15, '#fff') } } y += hh + 15 } x.restore() }
  if (mode === 'claude') { const k = out(seg(t, T.ask - .1, T.ask + .25)), ok = t > T.allow + .04
    text(x, 'Claude Code', 50, 140, 52, '#fff', 'Clash', 'left'); text(x, ok ? 'Working' : k ? 'Needs you' : 'Working', 50, 200, 36, ok || !k ? '#36c98f' : '#ffc629', 'Gen', 'left')
    for (let i = 0; i < 4; i++) rr(x, 50, 260 + i * 46, [420, 330, 380, 250][i] * cl(.55 + .45 * out(seg(t, T.claude + i * .12, T.claude + .5 + i * .12))), 22, 11, '#2a3450')
    x.save(); x.translate(0, (1 - k) * 700); rr(x, 28, 480, 484, 580, 46, '#f7f7fb'); text(x, 'Run this command?', w / 2, 556, 46, INK); rr(x, 62, 606, 416, 100, 22, '#e4e8f4'); text(x, 'npm test', w / 2, 657, 44, INK, 'monospace')
    const p = bump(t, T.allow - .02, .3); x.translate(w / 2, 802); x.scale(1 - p * .08, 1 - p * .08); rr(x, -208, -66, 416, 132, 34, ok ? '#1f9d6b' : '#36c98f'); text(x, ok ? 'Allowed' : 'Allow', 0, 2, 58, '#fff'); x.scale(1 / (1 - p * .08), 1 / (1 - p * .08)); rr(x, -208, 90, 416, 120, 34, '#dfe3ee'); text(x, 'Deny', 0, 151, 50, '#6b7488'); x.restore() }
  if (mode === 'warn') { const s = 1 + .05 * Math.sin(t * 14); x.save(); x.translate(w / 2, 470); x.scale(s, s); x.fillStyle = '#ffc629'; x.strokeStyle = '#ffc629'; x.lineWidth = 40; x.lineJoin = 'round'; x.beginPath(); [[0, -150], [165, 130], [-165, 130]].forEach(p => x.lineTo(...p)); x.closePath(); x.fill(); x.stroke(); rr(x, -18, -92, 36, 130, 18, INK); x.fillStyle = INK; x.beginPath(); x.arc(0, 88, 22, 0, 7); x.fill(); x.restore(); text(x, 'Check the link', w / 2, 760, 56, '#fff') }
  if (mode === 'dm') { rr(x, 0, 90, w, 110, 0, '#1a2134'); x.fillStyle = '#ffc629'; x.beginPath(); x.arc(80, 145, 36, 0, 7); x.fill(); text(x, '0', 80, 148, 44, INK); text(x, '0tech.ai', 135, 146, 44, '#fff', 'Clash', 'left')
    const a = spring(t, T.deck + .15), b = spring(t, T.send - .02); x.save(); x.translate(500, 330); x.scale(Math.max(a, .001), Math.max(a, .001)); rr(x, -250, -52, 250, 104, 40, '#4f7cff'); text(x, 'DECK', -125, 3, 52, '#fff'); x.restore()
    x.save(); x.translate(40, 520); x.scale(Math.max(b, .001), Math.max(b, .001)); rr(x, 0, -90, 430, 330, 44, '#f7f7fb'); text(x, 'The real link:', 40, -28, 42, INK, 'Gen', 'left'); rr(x, 36, 30, 358, 170, 28, '#36c98f'); text(x, 'PhoneBox', 215, 88, 54, '#fff'); text(x, 'GitHub page', 215, 148, 36, '#fff', 'Gen'); x.restore() }
  x.strokeStyle = 'rgba(255,255,255,.42)'; x.lineWidth = 3; x.beginPath(); for (const pts of [[[540, 60], [452, 104], [418, 176], [330, 212]], [[452, 104], [470, 210], [430, 262]], [[418, 176], [360, 150]]]) pts.forEach((p, i) => i ? x.lineTo(...p) : x.moveTo(...p)); if (mode === 'off') x.stroke()
})
const WIN = [['play', '#f0443a', 60, 70], ['code', '#8a63ff', 500, 50], ['note', '#ff8a5c', 90, 330], ['mail', '#36c98f', 540, 320]]
const monS = screen(1000, 600, (x, w, h, t) => {
  x.fillStyle = t < T.price ? '#14224f' : '#10182c'; x.fillRect(0, 0, w, h)
  if (t < T.price) {
    const mac = seg(t, T.t3 + .1, T.run + .25)
    WIN.forEach(([ic, c, a, b], i) => { const k = spring(t, T.t1 + .1 + i * .09, 9, 13); if (k <= 0) return; x.save(); x.translate(lerp(w / 2, a + 190, cl(k, 0, 1.2)), lerp(h, b + 110, cl(k, 0, 1.2))); x.scale(k, k); rr(x, -190, -110, 380, 220, 22, '#f7f7fb'); rr(x, -190, -110, 380, 46, 22, c); icon(x, ic, 0, 24, .95, c); x.restore() })
    if (mac > 0) { rr(x, 400, 60, 570, 340, 40, '#ffc629'); ['Save', 'Build', 'Upload'].forEach((s, i) => { const d = mac > (i + .75) / 3; rr(x, 440, 102 + i * 90, 66, 66, 20, d ? '#1f9d6b' : '#e0a500'); if (d) { x.strokeStyle = '#fff'; x.lineWidth = 11; x.lineCap = x.lineJoin = 'round'; x.beginPath(); x.moveTo(457, 135 + i * 90); x.lineTo(469, 148 + i * 90); x.lineTo(490, 122 + i * 90); x.stroke() } text(x, s, 530, 138 + i * 90, 62, INK, 'Clash', 'left'); const p = cl(mac * 3 - i); rr(x, 760, 120 + i * 90, 170, 30, 15, '#e0a500'); if (p > .18) rr(x, 760, 120 + i * 90, 170 * p, 30, 15, INK) }) }
  } else {
    rr(x, 0, 0, w, 64, 0, '#1f2b4a'); text(x, 'Claude Code', w / 2, 33, 34, '#c6d2f2', 'Gen')
    const ok = t > T.allow + .08, L = [['> fix the login bug', '#fff', T.claude], ['  edited 3 files', '#9fb0d8', T.claude + .35], ['  asking to run tests', '#ffc629', T.ask], ['  allowed from phone', '#4fe0a8', T.allow + .08], ['  42 tests passed', '#4fe0a8', T.done + .02]]
    L.forEach(([s, c, a], i) => { if (t >= a) text(x, s.slice(0, Math.floor((t - a) * 60) + 1), 400, 130 + i * 84, 46, c, 'monospace', 'left') }); if (!ok && t > T.ask && Math.floor(t * 5) % 2) rr(x, 428, 358, 28, 46, 4, '#ffc629')
  }
})

export { cl, lerp, seg, io, out, spring, bump, rnd, at, END, DUR, T, screen, still, rr, text, icon, PW, PH, phoneS, monS }
