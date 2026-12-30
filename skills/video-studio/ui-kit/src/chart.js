// Chart scene, 6 s, 1080x1920. Replace TITLE, NOTE and DATA with your own; keep the source and date on screen.
import './fonts.css'
import { springAt, tween, raceAt, clamp, mix } from './kit.js'

const TITLE = ['6 free UI', 'libraries.'], NOTE = 'GitHub stars, 30 Dec 2026'
const DATA = [['React Bits', 55566], ['Motion', 37896], ['Magic UI', 24931], ['coss ui', 11413], ['Evil Charts', 3397], ['beUI', 2334]]
const RACE = { start: 1.1, seconds: 2.6 }, WIDTH = 920

const css = `
*{box-sizing:border-box;margin:0}body{width:1080px;height:1920px;overflow:hidden;background:#10131c;color:#fff;font-family:'General Sans',sans-serif}
h1{position:absolute;left:80px;top:170px;letter-spacing:-.02em;font:600 158px/1.1 'Clash Display'}h1 span{display:block}
#note{position:absolute;left:80px;top:610px;font-size:38px;color:#a9b0c2}
.row{position:absolute;left:80px;width:${WIDTH}px;height:150px}.row p{display:flex;justify-content:space-between;align-items:baseline;font-size:44px;font-weight:700;letter-spacing:-.02em}
.row b{font-variant-numeric:tabular-nums;font-weight:700}.bar{height:52px;margin-top:14px;border-radius:0 12px 12px 0;background:#5b6785}`
document.head.append(Object.assign(document.createElement('style'), { textContent: css }))
document.body.insertAdjacentHTML('beforeend', `<h1>${TITLE.map(l => `<span>${l}</span>`).join('')}</h1><div id="note">${NOTE}</div>` +
  DATA.map(([n], i) => `<div class="row" style="top:${720 + i * 158}px"><p><span>${n}</span><b></b></p><div class="bar"></div></div>`).join(''))
const lines = [...document.querySelectorAll('h1 span')], rows = [...document.querySelectorAll('.row')], values = DATA.map(d => d[1]), max = Math.max(...values)
const rgb = (a, b, p) => `rgb(${a.map((x, i) => Math.round(mix(x, b[i], p)))})`

window.DURATION = 6
window.seek = t => {
  lines.forEach((l, i) => { const p = springAt(t, .1 + i * .16); l.style.transform = `translateY(${(1 - p) * 90}px)`; l.style.opacity = clamp(p * 2) })
  document.getElementById('note').style.opacity = tween(t, .6, .4)
  const now = raceAt(t, values, RACE), win = tween(t, RACE.start + RACE.seconds - .1, .35)
  rows.forEach((r, i) => {
    const p = springAt(t, .55 + i * .06, { stiffness: 220, damping: 20 }), bar = r.querySelector('.bar'), top = values[i] === max
    r.style.transform = `translateX(${(1 - p) * 1080}px)`
    r.querySelector('b').textContent = Math.round(now[i]).toLocaleString('en-US')
    bar.style.width = now[i] / max * WIDTH + 'px'
    if (top) { bar.style.background = rgb([91, 103, 133], [255, 198, 41], win); bar.style.transform = `scaleY(${1 + .28 * Math.sin(win * Math.PI)})` }
  })
}
Promise.all(['600 10px "Clash Display"', '500 10px "General Sans"', '700 10px "General Sans"'].map(f => document.fonts.load(f))).then(() => { window.seek(0); window.READY = true })
