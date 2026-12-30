// Demo scene, 7.6 s, 1080x1920: every element is driven by window.seek(t).
import { createRoot } from 'react-dom/client'
import { flushSync } from 'react-dom'
import '@fontsource/anton/400.css'
import '@fontsource-variable/inter/wght.css'
import { tween, springAt, flowAt, reorder, bendLens, mix, clamp, EASE } from './kit.js'

const $ = id => document.getElementById(id)
const CARDS = [
  ['study', 'Study', 'Rea Video', '#FF6B4A'], ['voice', 'Voice', 'Cartesia', '#FFC629'],
  ['animate', 'Animate', 'Explainer Video', '#4F7CFF'], ['music', 'Music', 'Own sound', '#36C98F'], ['export', 'Export', 'FFmpeg', '#B18CFF'],
]
const ORDER = CARDS.map(c => c[0]), ROW = 172
const DRAG = { card: 'animate', to: 1, pick: 2.55, drop: 3.3 }
const TOOLS = ['Papercraft', 'Three.js', 'Manim', 'Line Art', 'Remotion', 'ComfyUI', 'Voicebox', 'Motion']
const DONE = { study: 2.2, animate: 3.35, voice: 3.65, music: 4.2, export: 4.9 }   // on the spoken words
const words = s => s.split(' ').map((w, i) => <span key={i} className="w">{w}&nbsp;</span>)

const Names = () => [0, 1].map(k => <div className={'row' + k} key={k}>{TOOLS.map((n, i) => <span key={n} style={{ color: CARDS[(i + k * 2) % 5][3] }}>{n}</span>)}</div>)

const Scene = () => <>
  <div id="count"><div id="num" /><div id="lead">{words('free tools.')}</div><div id="lead2">{words('One studio.')}</div></div>
  <div id="board">{CARDS.map(([id, name, tool, color], i) =>
    <div key={id} id={id} className="card">
      <i style={{ background: color }}><b id={id + '-n'}>{i + 1}</b></i>
      <div><h3>{name}</h3><p>{tool}</p></div>
      <div className="toggle" id={id + '-t'}><span /></div>
    </div>)}
    <svg id="cursor" viewBox="0 0 24 24"><path d="M4 2l15 11-7 1-4 7z" fill="#fff" stroke="#10131c" strokeWidth="1.6" strokeLinejoin="round" /></svg>
  </div>
  <div id="ring"><svg viewBox="0 0 200 200"><circle cx="100" cy="100" r="84" /><circle id="arc" cx="100" cy="100" r="84" pathLength="1" /></svg><div id="pct" /><svg id="tick" viewBox="0 0 100 100"><path pathLength="1" d="M24 52l18 18 36-40" /></svg></div>
  <div id="names"><Names /></div>
  <div id="glass"><div id="lens"><div id="behind"><Names /></div></div><div id="cta">Comment&nbsp;<b>STUDIO</b></div></div>
</>

const css = `
*{box-sizing:border-box;margin:0}body{width:1080px;height:1920px;overflow:hidden;background:#10131c;color:#fff;font-family:'Inter Variable',sans-serif}
#count{position:absolute;left:80px;top:130px;transform-origin:0 0;will-change:transform}
#num{font:400 620px/1 Anton;height:640px;--number-flow-char-height:1em;font-variant-numeric:tabular-nums;color:#FFC629}
#lead{padding-top:130px}#lead,#lead2{font-weight:800;font-size:110px;letter-spacing:-.04em;line-height:1.12}.w{display:inline-block}
#board{position:absolute;left:80px;top:620px;width:920px}
.card{position:absolute;left:0;top:0;width:920px;height:148px;border-radius:36px;background:#1d2230;display:flex;align-items:center;gap:34px;padding:0 40px 0 28px}
.card i{width:96px;height:96px;border-radius:26px;display:grid;place-items:center;font-style:normal}.card i b{font:400 52px/1 Anton;color:#10131c}
.card h3{font-size:46px;letter-spacing:-.02em}.card p{font-size:31px;color:#a9b0c2;margin-top:2px}
.toggle{margin-left:auto;width:112px;height:64px;border-radius:32px;position:relative}.toggle span{position:absolute;top:8px;left:8px;width:48px;height:48px;border-radius:24px;background:#fff}
#cursor{position:absolute;width:88px;height:88px;z-index:9;left:0;top:0}
#ring{position:absolute;right:80px;top:170px;width:260px;height:260px}#ring svg{position:absolute;inset:0}
circle{fill:none;stroke:#1d2230;stroke-width:22}#arc{stroke:#36C98F;stroke-linecap:round;stroke-dasharray:1;transform:rotate(-90deg);transform-origin:center}
#pct{position:absolute;inset:0;display:grid;place-items:center;font-weight:800;font-size:64px;letter-spacing:-.03em}#tick{padding:60px}#tick path{fill:none;stroke:#fff;stroke-width:12;stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:1}
 #names{position:absolute;left:0;top:1520px;width:1080px;height:330px;overflow:hidden}.row0,.row1{display:flex;gap:56px;font:400 128px/1.25 Anton;white-space:nowrap}
#glass{position:absolute;left:190px;top:1602px;width:700px;height:156px;border-radius:78px;box-shadow:0 26px 60px rgba(0,0,0,.5)}
#lens{position:absolute;inset:0;background:#10131c}#behind{position:absolute;left:0;top:0;width:1080px;height:330px;opacity:.6}
#cta{position:absolute;inset:0;border-radius:78px;border:3px solid rgba(255,255,255,.55);display:flex;align-items:center;justify-content:center;font-size:66px;font-weight:800;letter-spacing:-.03em;text-shadow:0 2px 14px rgba(0,0,0,.65)}#cta b{color:#FFC629}`
document.head.append(Object.assign(document.createElement('style'), { textContent: css }))
const root = document.body.appendChild(document.createElement('div'))
flushSync(() => createRoot(root).render(<Scene />))

bendLens($('lens'), { w: 700, h: 156 })
const num = flowAt($('num'), [[0, 0], [.15, 20], [.6, 29]], { duration: .6 })
const pct = flowAt($('pct'), [[0, 0], ...Object.values(DONE).map((d, i) => [d, 20 * i + 20])], { duration: .28, suffix: '%' })
const T = (el, s) => { el.style.transform = s }
const rgb = (a, b, p) => `rgb(${a.map((x, i) => Math.round(mix(x, b[i], p)))})`

window.DURATION = 7.6
window.seek = t => {
  num(t); pct(t)
  const up = tween(t, 1.6, .5, EASE.inOut)
  T($('count'), `translate(0px,${mix(330, 0, up)}px) scale(${mix(1, .38, up)})`)
  ;[['lead', .7], ['lead2', 1.33]].forEach(([id, at]) => [...$(id).children].forEach((w, i) => {
    const p = springAt(t, at + i * .09); T(w, `translateY(${(1 - p) * 70}px) scale(${mix(.8, 1, p)})`); w.style.opacity = clamp(p * 2)
  }))
  const pos = reorder(t, ORDER, DRAG)
  const rank = [...ORDER].sort((a, b) => pos[a].slot - pos[b].slot)
  ORDER.forEach((id, i) => {
    const el = $(id), { slot, lift } = pos[id], enter = springAt(t, 1.8 + i * .06, { stiffness: 220, damping: 19 })
    T(el, `translate(${(1 - enter) * 1080 + lift * 26}px,${slot * ROW}px) scale(${1 + lift * .045}) rotate(${lift * -1.6}deg)`)
    el.style.zIndex = lift > .01 ? 5 : 1
    el.style.boxShadow = `0 ${lift * 40}px ${lift * 60}px rgba(0,0,0,${lift * .45})`
    $(id + '-n').textContent = rank.indexOf(id) + 1
    const on = springAt(t, DONE[id], { stiffness: 420, damping: 22 }), k = $(id + '-t')
    k.style.background = rgb([58, 65, 86], [54, 201, 143], clamp(on)); T(k.firstChild, `translateX(${on * 48}px) scaleX(${1 + Math.sin(clamp(on) * Math.PI) * .25})`)
  })
  const c = tween(t, 2.1, .42, EASE.inOut), away = tween(t, 3.45, .4, EASE.inOut), y = pos[DRAG.card].slot * ROW
  T($('cursor'), `translate(${mix(1040, 640, c) + away * 420}px,${mix(900, y + 84, c) + away * 260}px) scale(${1 - .16 * pos[DRAG.card].lift})`)
  $('cursor').style.opacity = clamp(c * 4) * (1 - away)
  const ring = springAt(t, 1.95), full = Object.values(DONE).reduce((a, d) => a + tween(t, d, .35) / 5, 0), ok = tween(t, 5.28, .35)
  T($('ring'), `scale(${ring * (1 + .12 * Math.sin(clamp((t - 5.28) / .35) * Math.PI))})`)
  $('arc').style.strokeDashoffset = 1 - full; $('arc').style.opacity = full > 0 ? 1 : 0
  $('pct').style.opacity = 1 - tween(t, 5.24, .1); $('tick').firstChild.style.strokeDashoffset = 1 - ok; $('tick').style.opacity = ok > 0 ? 1 : 0
  const band = tween(t, 5.3, .6)
  $('names').style.opacity = band
  ;[0, 1].forEach(k => document.querySelectorAll('.row' + k).forEach(d => T(d, `translateX(${k ? -1500 + t * 90 : -t * 90}px)`)))
  const gy = (1 - springAt(t, 5.4, { stiffness: 200, damping: 17 })) * 420 - Math.sin(Math.max(0, t - 6.3) * 3) * 6
  T($('glass'), `translateY(${gy}px)`); T($('behind'), `translate(-190px,${-82 - gy}px)`)
}
document.fonts.load('400 10px Anton').then(() => document.fonts.load('800 10px "Inter Variable"')).then(() => { window.seek(0); window.READY = true })
