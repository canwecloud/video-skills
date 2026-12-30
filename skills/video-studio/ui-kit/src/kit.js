// Motion helpers for video frames. Every value depends only on t (seconds), so frames can be drawn in any order.
import { spring } from 'motion'
import bezier from 'bezier-easing'
import NumberFlow from 'number-flow'

export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x))
export const mix = (a, b, p) => a + (b - a) * p
export const EASE = { out: bezier(.16, 1, .3, 1), inOut: bezier(.7, 0, .2, 1), snap: bezier(.2, 1.3, .3, 1) }
export const tween = (t, from, dur, ease = EASE.out) => ease(clamp((t - from) / dur))

const FPS = 480, cache = new Map()
// 0 -> 1 with Motion's spring, starting at `from`. Overshoot is kept.
export function springAt(t, from, { stiffness = 260, damping = 18, mass = 1 } = {}) {
  if (t <= from) return 0
  const key = `${stiffness}/${damping}/${mass}`
  if (!cache.has(key)) {
    const s = spring({ keyframes: [0, 100], stiffness, damping, mass, restDelta: .01, restSpeed: .01 })
    cache.set(key, Float32Array.from({ length: FPS * 3 }, (_, i) => s.next(i * 1000 / FPS).value / 100))
  }
  const c = cache.get(key), x = (t - from) * FPS, i = Math.floor(x)
  return i >= c.length - 1 ? 1 : mix(c[i], c[i + 1], x - i)
}

// NumberFlow runs on the page clock; this puts it under our control.
// steps: [[time, value], ...]. Returns a function to call with t on every frame.
export function flowAt(host, steps, { duration = .8, format, prefix, suffix } = {}) {
  let el, stage = -1, anims = []
  const all = () => el.getAnimations({ subtree: true }).concat(el.shadowRoot.getAnimations())
  const set = v => {
    el.update(v)
    anims = [...new Set(all())]
    anims.forEach(a => a.pause())
  }
  const reset = () => {
    host.replaceChildren(el = new NumberFlow())
    const timing = { duration: duration * 1000, easing: 'cubic-bezier(.16,1,.3,1)' }
    Object.assign(el, { format, numberPrefix: prefix, numberSuffix: suffix, respectMotionPreference: false,
      transformTiming: timing, spinTiming: timing, opacityTiming: { duration: 250, easing: 'ease-out' } })
    el.update(steps[0][1]); stage = 0; anims = []
  }
  return t => {
    let want = 0; while (want + 1 < steps.length && t >= steps[want + 1][0]) want++
    if (stage < 0 || want < stage) reset()
    while (stage < want) { anims.forEach(a => { a.currentTime = duration * 1000 }); set(steps[++stage][1]) }
    anims.forEach(a => { a.currentTime = clamp(t - steps[stage][0], 0, duration - .001) * 1000 })
  }
}

// Positions of cards while one is dragged to a new slot. Returns x/y offsets in slots, lift 0..1.
export function reorder(t, order, { card, to, pick, drop }) {
  const from = order.indexOf(card), p = tween(t, pick + .15, drop - pick - .15, EASE.inOut), at = mix(from, to, p)
  const dir = Math.sign(to - from)
  return Object.fromEntries(order.map((id, i) => {
    if (id === card) return [id, { slot: at, lift: tween(t, pick, .2) - tween(t, drop, .3) }]
    const between = dir > 0 ? i > from && i <= to : i < from && i >= to
    if (!between) return [id, { slot: i, lift: 0 }]
    // A neighbour moves out of the way when the dragged card is halfway over it.
    let lo = 0, hi = 1; for (let k = 0; k < 20; k++) { const m = (lo + hi) / 2; dir * (mix(from, to, EASE.inOut(m)) - i) > -.5 ? hi = m : lo = m }
    return [id, { slot: i - dir * springAt(t, pick + .15 + hi * (drop - pick - .15), { stiffness: 380, damping: 26 }), lift: 0 }]
  }))
}

// Glass that bends what is behind it at the edges. The scene draws a copy of the background inside `lens`;
// this bends that copy, so it also works in a browser without a graphics card.
export function bendLens(lens, { w, h, radius = h / 2, bezel = 34, strength = 90, id = 'bend' }) {
  const c = Object.assign(document.createElement('canvas'), { width: w, height: h }), g = c.getContext('2d'), img = g.createImageData(w, h)
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const cx = clamp(x, radius, w - radius), cy = clamp(y, radius, h - radius), dx = x - cx, dy = y - cy, len = Math.hypot(dx, dy) || 1
    const edge = radius - len, k = clamp(1 - edge / bezel) ** 2, i = (y * w + x) * 4
    img.data.set([128 - dx / len * k * 127, 128 - dy / len * k * 127, 128, 255], i)
  }
  g.putImageData(img, 0, 0)
  lens.insertAdjacentHTML('beforebegin', `<svg width="0" height="0" style="position:absolute"><filter id="${id}" x="0" y="0" width="${w}" height="${h}" filterUnits="userSpaceOnUse" color-interpolation-filters="sRGB">
    <feImage href="${c.toDataURL()}" x="0" y="0" width="${w}" height="${h}" result="map"/><feGaussianBlur in="SourceGraphic" stdDeviation="5" result="soft"/><feDisplacementMap in="soft" in2="map" scale="${strength}" xChannelSelector="R" yChannelSelector="G"/></filter></svg>`)
  Object.assign(lens.style, { width: w + 'px', height: h + 'px', borderRadius: radius + 'px', overflow: 'hidden', filter: `url(#${id})`, clipPath: `inset(0 round ${radius}px)` })
}

// Bar race: every bar grows at the same speed and stops at its own value, so the winner is shown last.
export const raceAt = (t, values, { start = 0, seconds = 2.5, ease = EASE.inOut } = {}) => {
  const front = Math.max(...values) * tween(t, start, seconds, ease)
  return values.map(v => Math.min(v, front))
}
