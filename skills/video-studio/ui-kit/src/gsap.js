// GSAP scene, 4 s, 1080x1920: words rise from behind a line, a play button turns into a tick, a card flies along a curve. One paused timeline, moved by seek(t).
import './fonts.css'
import { gsap } from 'gsap'
import { SplitText } from 'gsap/SplitText'
import { MorphSVGPlugin } from 'gsap/MorphSVGPlugin'
import { DrawSVGPlugin } from 'gsap/DrawSVGPlugin'
import { MotionPathPlugin } from 'gsap/MotionPathPlugin'
gsap.registerPlugin(SplitText, MorphSVGPlugin, DrawSVGPlugin, MotionPathPlugin)
gsap.config({ force3D: false })      // no 3D layers: letters are drawn the same way in every frame

document.head.append(Object.assign(document.createElement('style'), { textContent: `
*{box-sizing:border-box;margin:0}body{width:1080px;height:1920px;overflow:hidden;background:#10131c;color:#fff;font-family:'General Sans',sans-serif}
h1{position:absolute;left:80px;top:220px;width:920px;font:600 150px/1.08 'Clash Display'}h1 em{font-style:normal;color:#ffc629}
svg{position:absolute;inset:0;width:1080px;height:1920px;overflow:visible}
.card{position:absolute;left:0;top:0;width:300px;height:180px;margin:-90px 0 0 -150px;border-radius:40px;background:#4f7cff;display:grid;place-items:center;font-size:56px;font-weight:700}` }))
document.body.insertAdjacentHTML('beforeend', `<h1>Code in. <em>Video out.</em></h1>
<svg><path id="way" d="M200 1500 C200 1050 880 1650 880 1180 S540 760 540 1100" fill="none" stroke="#3a4156" stroke-width="12" stroke-linecap="round"/>
<circle id="ring" cx="540" cy="1100" r="210" fill="#1d2230" stroke="#ffc629" stroke-width="16"/>
<path id="play" d="M480 990 L660 1100 L480 1210 Z" fill="#fff"/><path id="tick" d="M430 1105 L470 1065 L520 1115 L625 1005 L665 1045 L520 1195 Z" visibility="hidden"/></svg>
<div class="card">MP4</div>`)

window.DURATION = 4
Promise.all(['600 10px "Clash Display"', '700 10px "General Sans"'].map(f => document.fonts.load(f))).then(() => {
  const words = new SplitText('h1', { type: 'words,chars', mask: 'words' })
  const tl = gsap.timeline({ paused: true, defaults: { ease: 'expo.out' } })
    .from(words.chars, { yPercent: 110, rotation: 8, duration: .7, stagger: .025 }, .05)
    .from('#way', { drawSVG: '0%', duration: 1, ease: 'power2.inOut' }, .5)
    .from('.card', { scale: 0, duration: .5, ease: 'back.out(2)' }, .6)
    .to('.card', { motionPath: { path: '#way', align: '#way', alignOrigin: [.5, .5] }, duration: 1.3, ease: 'power2.inOut' }, 1)
    .to('.card', { scale: 0, duration: .25, ease: 'back.in(2)' }, 2.2)
    .from('#ring', { scale: 0, transformOrigin: '50% 50%', duration: .7, ease: 'elastic.out(1,.55)' }, 2.05)
    .from('#play', { scale: 0, transformOrigin: '50% 50%', duration: .5, ease: 'back.out(2)' }, 2.4)
    .to('#play', { morphSVG: '#tick', fill: '#34c98e', duration: .55, ease: 'power3.inOut' }, 2.9)
  tl.progress(1).progress(0)      // record every start value first, so any frame can be drawn in any order
  window.seek = t => tl.time(t)
  window.seek(0); window.READY = true
})
