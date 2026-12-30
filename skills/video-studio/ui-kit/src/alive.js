// anime.js scene, 5 s, 1080x1920: a grey, static screen comes alive. One timeline, moved by seek(t).
import './fonts.css'
import { createTimeline, createDrawable, morphTo, splitText, stagger } from 'animejs'

document.head.append(Object.assign(document.createElement('style'), { textContent: `
*{box-sizing:border-box;margin:0}body{width:1080px;height:1920px;overflow:hidden;background:#10131c;color:#fff;font-family:'General Sans',sans-serif}
h1{position:absolute;left:80px;top:190px;font:600 176px/1.1 'Clash Display';white-space:nowrap}#b{color:#ffc629}
#phone{position:absolute;left:80px;top:560px;width:920px;height:960px;border-radius:64px;background:#1d2230;padding:56px}
#phone svg{position:absolute;left:0;top:0;width:920px;height:960px;overflow:visible}
path,line,circle{fill:none;stroke-width:14;stroke-linecap:round;stroke-linejoin:round}
#val{position:absolute;left:64px;top:52px;font-size:104px;font-weight:700;letter-spacing:-.04em}#sub{position:absolute;left:68px;top:184px;font-size:36px;color:#a9b0c2}
.btn{position:absolute;left:64px;bottom:60px;width:792px;height:148px;border-radius:44px;background:#3a4156;display:grid;place-items:center;font-size:54px;font-weight:700}` }))
const BARS = [150, 240, 190, 320, 270, 390], x = i => 118 + i * 137
document.body.insertAdjacentHTML('beforeend', `<h1 id="a">Static UI.</h1><h1 id="b">Alive.</h1><div id="phone"><div id="val">0</div><div id="sub">followers this week</div>
<svg>${BARS.map((_, i) => `<line class="base" x1="${x(i)}" y1="690" x2="${x(i)}" y2="640" stroke="#3a4156" style="stroke-width:78;stroke-linecap:butt"/><rect class="bar" x="${x(i) - 39}" y="690" width="78" height="0" rx="14" fill="#4f7cff"/>`).join('')}
<path id="line" d="M118 500 C190 430 210 400 255 410 S340 470 392 455 S480 310 529 325 S620 390 666 370 S760 240 803 245" stroke="#ffc629"/></svg>
<svg id="heart" viewBox="0 0 100 100" style="left:732px;top:44px;width:130px;height:130px"><path id="h1" d="M50 14 C74 14 86 32 86 50 C86 72 70 86 50 86 C30 86 14 72 14 50 C14 30 28 14 50 14Z" style="fill:#3a4156"/><path id="h2" d="M50 30 C60 10 92 14 90 44 C88 66 66 78 50 90 C34 78 12 66 10 44 C8 14 40 10 50 30Z" style="opacity:0"/></svg>
<div class="btn"><span id="lbl">Follow</span></div></div>`)

const count = { n: 0 }, val = document.getElementById('val')
function build() {
  const a = splitText('#a', { chars: true }).chars, b = splitText('#b', { chars: true }).chars, spring = 'outBack(2.2)'
  const tl = createTimeline({ autoplay: false, defaults: { ease: 'outExpo' } })
  tl.add(a, { y: [0, -260], opacity: [1, 0], duration: 380, ease: 'inQuad', delay: stagger(26) }, 1000)
    .add(b, { y: [260, 0], scale: [.4, 1], opacity: [0, 1], duration: 620, ease: spring, delay: stagger(55) }, 1300)
    .add('#phone', { scale: [{ to: .955, duration: 170, ease: 'outQuad' }, { to: 1, duration: 620, ease: 'outElastic(1,.45)' }] }, 1180)
    .add('.base', { opacity: [1, 0], duration: 200 }, 1300)
    .add('.bar', { height: (_, i) => [50, BARS[i]], y: (_, i) => [640, 690 - BARS[i]], opacity: { from: 0, to: 1, duration: 60 }, duration: 760, ease: spring, delay: stagger(75) }, 1300)
    .add(createDrawable('#line'), { draw: ['0 0', '0 1'], duration: 1000, ease: 'inOutQuart' }, 1750)
    .add(count, { n: [0, 12480], duration: 1500, ease: 'outExpo' }, 1350)
    .add('#h1', { d: morphTo('#h2'), fill: ['#3a4156', '#ff4d6d'], duration: 420, ease: 'inOutQuad' }, 2350)
    .add('#heart', { scale: [{ to: 1.45, duration: 180, ease: 'outQuad' }, { to: 1, duration: 700, ease: 'outElastic(1,.4)' }] }, 2560)
    .add('.btn', { backgroundColor: ['#3a4156', '#36c98f'], scale: [{ to: .92, duration: 110, ease: 'outQuad' }, { to: 1, duration: 560, ease: 'outElastic(1,.45)' }] }, 3150)
  return tl
}
window.DURATION = 5
Promise.all(['600 10px "Clash Display"', '500 10px "General Sans"', '700 10px "General Sans"'].map(f => document.fonts.load(f))).then(() => {
  const tl = build(), lbl = document.getElementById('lbl')
  window.seek = t => { tl.seek(t * 1000); val.textContent = Math.round(count.n).toLocaleString('en-US'); lbl.textContent = t < 3.27 ? 'Follow' : 'Following ✓' }
  window.seek(0); window.READY = true
})
