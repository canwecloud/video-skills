// "Don't pay $100 a month": one desk, one monitor, a real pointer. Drawn from window.seek(t) only. Build and render with render.sh.
import { THREE, studio, deskRoom, material, mesh, box, group, show, smooth, RoundedBoxGeometry } from 'pbr-studio'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { gsap } from 'gsap'
import { SplitText } from 'gsap/SplitText'
import { MorphSVGPlugin } from 'gsap/MorphSVGPlugin'
import { DrawSVGPlugin } from 'gsap/DrawSVGPlugin'
import hdri from '@pmndrs/assets/hdri/studio.exr'
import robot from './robot.glb'
import clash from 'fonts/clash-display-600.woff2'
import gen from 'fonts/general-sans-700.woff2'
import { WORDS, INK, cl, lerp, seg, io, out, spring, bump, rnd, DUR, T, still, rr, text, monS, MW, MH, SPOT } from './ui.js'

for (const [n, u] of [['Clash', clash], ['Gen', gen]]) document.fonts.add(await new FontFace(n, `url(${u})`).load())
gsap.registerPlugin(SplitText, MorphSVGPlugin, DrawSVGPlugin); gsap.config({ force3D: false })
const st = await studio({ canvas: document.getElementById('gl'), hdri, shift: 175, blur: 17 }), { scene, cam } = st, room = deskRoom(st)
const SETS = [[0, 0xe8331c], [T.talk, 0x2f66ff], [T.sky, 0x1fa2ff], [T.free, 0x18b877], [T.name, 0x1fa2ff], [T.say, 0x7a4dff], [T.ask, 0xffb400], [T.own, 0x2f66ff], [T.before, 0xff7a3d], [T.win, 0x18b877], [T.run, 0x7a4dff], [T.thing, 0xe8331c], [T.cta, 0x1fa2ff]]

// ---- GSAP: headline letters, the crossed-out price, the microphone that turns into a pointer
const $ = q => document.querySelector(q), hook = new SplitText('#hook .l', { type: 'chars', mask: 'chars' }), was = new SplitText('#was', { type: 'chars' }), now = new SplitText('#now', { type: 'chars' })
const tl = gsap.timeline({ paused: true, defaults: { ease: 'expo.out' } })
  .from(hook.chars, { yPercent: 70, scale: .7, duration: .4, stagger: .012 }, 0).to(hook.chars, { yPercent: -115, duration: .22, stagger: .006, ease: 'power3.in' }, T.talk - .34)
  .to('#morph', { morphSVG: '#arrow', duration: .5, ease: 'power3.inOut' }, T.uses - .15)
  .from(was.chars, { scale: .3, opacity: 0, duration: .3, stagger: .03, ease: 'back.out(2)' }, T.free)
  .from('#strike', { drawSVG: '0%', duration: .2, ease: 'power2.in' }, T.hit - .24)
  .to(was.chars, { y: i => 90 + i * 14, rotation: i => [-50, 30, -25, 60][i], opacity: 0, duration: .2, stagger: .01, ease: 'power2.in' }, T.hit - .02).to('#strike', { opacity: 0, duration: .15 }, T.hit + .02)
  .from(now.chars, { yPercent: -120, scale: 1.8, opacity: 0, duration: .45, stagger: .05, ease: 'back.out(1.8)' }, T.hit + .16)
  .from('#free i', { y: 40, opacity: 0, duration: .35, ease: 'back.out(2)' }, T.hit + .3)
tl.progress(1).progress(0); const morph = $('#morph')

// ---- desk and computer
const wood = material('wood', 0xc48a55, { repeat: [1.6, .9], clearcoat: .08, roughness: .95 }), alu = material('metal', 0xc9ced8), black = material('plastic', 0x12151d), white = material('paint', 0xf4f5f8), red = material('paint', 0xf0332a), blueP = material('paint', 0x2f7bff), green = material('plastic', 0x0c8f5a), tagR = material('plastic', 0xb51a10, { roughness: .8, clearcoat: 0 }), blue = material('fabric', 0x3566ff, { repeat: [2, 2] }), gold = material('metal', 0xffc64a, { roughness: .24, textured: false }), chrome = material('metal', 0xe8ebf2, { roughness: .16, textured: false })
scene.add(box(9, .3, 4.6, .06, wood, 0, -.15, -.2))
{ const front = material('wood', 0xb67a47, { repeat: [.7, .8] }); for (let i = -1; i < 2; i++) scene.add(box(2.86, 1.05, .12, .04, front, i * 2.92, -.84, 1.95), box(2.86, 1.6, .12, .04, front, i * 2.92, -2.27, 1.95), box(.9, .06, .1, .03, alu, i * 2.92, -.72, 2.09)); scene.add(box(9, 4, .1, .02, black, 0, -2.4, 1.86)) }
scene.add(box(4.3, .03, 1.9, .012, material('fabric', 0x232a3b, { repeat: [4, 2] }), .1, .015, .85))
const SW = 3.42, SH = SW * MH / MW, monitor = group(box(SW + .16, SH + .16, .14, .06, alu), box(SW + .08, SH + .08, .02, .01, black, 0, 0, .066), box(.34, 1.3, .1, .04, alu, 0, -1.4, -.12), box(1.4, .07, .7, .03, alu, 0, -2.1, 0)); monitor.position.set(0, 2.17, -.9); scene.add(monitor)
const glass = new THREE.Mesh(new THREE.PlaneGeometry(SW, SH), monS.mat); glass.position.z = .078; monitor.add(glass)
const onMon = (px, py, z = .2) => glass.localToWorld(new THREE.Vector3((px / MW - .5) * SW, (.5 - py / MH) * SH, z))
const keyboard = group(box(1.75, .09, .62, .03, alu)); { const kg = new RoundedBoxGeometry(.13, .07, .118, 3, .025), k = [0xf0f1f5, 0xffc629].map(c => material('plastic', c, { textured: false })); for (let r = 0; r < 4; r++) for (let c = 0; c < 11; c++) keyboard.add(mesh(kg, k[+((r * 11 + c) % 9 === 4)], -.75 + c * .15, .07, -.215 + r * .143)) } keyboard.position.set(-.55, .06, .15); scene.add(keyboard)

// ---- hand: knitted glove, hoodie sleeve
const knit = material('fabric', 0xf3f1ec), caps = (r, l, x, y, z, rx = 0, rz = 0, m = knit) => { const o = mesh(new THREE.CapsuleGeometry(r, l, 10, 24), m, x, y, z); o.rotation.set(rx, 0, rz); return o }
const hand = group(caps(.088, .42, 0, -.29, 0), caps(.2, .16, .13, -.78, .02), caps(.086, .1, .17, -.55, .1), caps(.084, .1, .32, -.62, .08), caps(.078, .08, .44, -.72, .04), caps(.082, .2, -.1, -.72, .1, 0, .75), mesh(new THREE.CylinderGeometry(.27, .27, .22, 32), blue, .15, -1.1, 0), mesh(new THREE.CylinderGeometry(.31, .46, 8, 32), blue, .15, -5.16, 0)); scene.add(hand)

// ---- things that jump out
const plane = (w, h, pw, ph, draw, tr) => { const m = still(pw, ph, draw); m.transparent = !!tr; return new THREE.Mesh(new THREE.PlaneGeometry(w, h), m) }
const arrowG = (k, d) => { const s = new THREE.Shape(), P = [[0, 0], [0, -76], [18, -59], [30, -86], [43, -80], [31, -54], [56, -54]]; P.forEach(([x, y], i) => s[i ? 'lineTo' : 'moveTo'](x / 80, y / 80)); return new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: true, bevelSize: k, bevelThickness: .04, bevelSegments: 5 }) }
const pointer = m => { const g = group(mesh(arrowG(.03, .14), m, 0, 0, .06), mesh(arrowG(.085, .04), white === m ? black : white, 0, 0, 0)); scene.add(g); return g }
const mine = pointer(blueP), yours = pointer(white)
const tag = group(box(1.75, 1.0, .1, .05, tagR), caps(.02, .5, -.5, .75, 0, 0, 0, white), caps(.02, .5, .5, .75, 0, 0, 0, white)); { const f = plane(1.66, .91, 700, 384, (x, w, h) => { rr(x, 0, 0, w, h, 26, '#e02a1c'); text(x, '$100', w / 2, 150, 230, '#fff'); text(x, 'every month', w / 2, 305, 76, '#ffe28a') }, 1); f.position.z = .053; tag.add(f) } scene.add(tag)
const chute = group(); { const C = [0xf0332a, 0xffffff, 0xffc629, 0xffffff].map(c => { const m = material('fabric', c, { repeat: [2, 2] }); m.side = THREE.DoubleSide; return m }); for (let i = 0; i < 12; i++) { const m = mesh(new THREE.SphereGeometry(1, 10, 14, i * Math.PI / 6, Math.PI / 6, 0, Math.PI * .44), C[i % 4]); m.scale.y = .72; chute.add(m); const a = i * Math.PI / 6, r = .98, top = new THREE.Vector3(-Math.cos(a) * r, .13, Math.sin(a) * r), bot = new THREE.Vector3(0, -1.15, 0), s = mesh(new THREE.CylinderGeometry(.009, .009, top.distanceTo(bot), 6), white); s.position.copy(top).add(bot).multiplyScalar(.5); s.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), top.clone().sub(bot).normalize()); chute.add(s) } } scene.add(chute)
const starS = new THREE.Shape(); for (let i = 0; i < 10; i++) { const r = i % 2 ? .46 : 1, a = i / 10 * Math.PI * 2 + Math.PI / 2; starS[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r) }
const starG = new THREE.ExtrudeGeometry(starS, { depth: .3, bevelEnabled: true, bevelSize: .1, bevelThickness: .1, bevelSegments: 4 }); starG.center(); const burst = Array.from({ length: 26 }, () => { const m = mesh(starG, gold); scene.add(m); return m }), five = Array.from({ length: 5 }, (_, i) => { const m = mesh(starG, i < 4 ? gold : chrome); scene.add(m); return m })
const block = (s, m, f = '#fff') => { const g = group(box(1.35, .46, .5, .09, m)), p = plane(1.25, .4, 625, 200, (x, w, h) => text(x, s, w / 2, h / 2 + 6, 128, f), 1); p.position.z = .253; g.add(p); scene.add(g); return g }
const osB = [block('Windows', blueP), block('Mac', white, INK), block('Linux', material('paint', 0xffc629), INK)]
const btn = group(box(1.75, .95, .22, .1, black, 0, 0, -.08)), capB = group(box(1.55, .75, .26, .12, green, 0, 0, .08)); { const p = plane(1.45, .68, 725, 340, (x, w, h) => text(x, 'Allow', w / 2, h / 2 + 8, 210, '#fff'), 1); p.position.z = .213; capB.add(p) } btn.add(capB); scene.add(btn)
const mouse3 = m => { const line = (a, y) => { const o = mesh(new THREE.TorusGeometry(1.005, .016, 8, 48, a), black); o.rotation.set(0, y, 0); return o }, split = line(Math.PI / 2, Math.PI / 2), across = line(Math.PI, 0), wheel = box(.12, .1, .34, .05, black, 0, .86, -.5), g = group(mesh(new THREE.SphereGeometry(1, 48, 32, 0, Math.PI * 2, 0, Math.PI * .5), m), split, across, wheel); g.scale.set(.42, .34, .66); wheel.rotation.x = -.5; const o = group(g); scene.add(o); return o }
const mice = [mouse3(white), mouse3(blueP)]
const lock = group(box(.95, .8, .4, .12, gold), mesh(new THREE.TorusGeometry(.3, .075, 18, 48, Math.PI), chrome, 0, .52, 0), caps(.075, .14, -.3, .44, 0, 0, 0, chrome), caps(.075, .14, .3, .44, 0, 0, 0, chrome), box(.12, .28, .05, .03, black, 0, 0, .2)); scene.add(lock)
const coinG = new THREE.CylinderGeometry(.36, .36, .11, 48), coins = Array.from({ length: 9 }, () => { const m = mesh(coinG, gold); scene.add(m); return m })
st.shine(1.1, gold, chrome, alu)

// ---- Zero
const gltf = await new GLTFLoader().parseAsync(robot.buffer, ''), rig = gltf.scene, bot = group(rig); scene.add(bot); let head
const RM = { Main: material('paint', 0xf6f7fb, { textured: false }), Grey: material('metal', 0x3d62e0, { textured: false, roughness: .3 }), Black: material('ceramic', 0x07090f, { roughness: .1, clearcoat: 1 }) }
rig.traverse(o => { if (o.isMesh) { o.material = RM[o.material.name] ?? o.material; o.frustumCulled = false; o.castShadow = o.receiveShadow = true; if (o.morphTargetDictionary) head = o } }); smooth(rig, 1.15)
{ const b = new THREE.Box3().setFromObject(rig), h = b.max.y - b.min.y; rig.scale.setScalar(1 / h); rig.position.y = -b.min.y / h }
const mixer = new THREE.AnimationMixer(rig), ACT = {}; gltf.animations.forEach(c => { const a = mixer.clipAction(c); a.play(); a.setEffectiveWeight(0); ACT[c.name] = [a, c.duration] })
const ONCE = new Set(['No', 'Wave', 'Yes', 'ThumbsUp', 'Jump']), ACTS = [[0, 'No', 1.5], [T.talk, 'Wave', 1.3], [T.uses, 'Dance', 1.1], [T.sky, 'Jump', .45], [T.needs, 'No', 1.3], [T.hit, 'Dance', 1.3], [T.name, 'ThumbsUp', 1.1], [T.say, 'Idle', 1], [T.done, 'Yes', 1.4], [T.ask, 'Idle', 1], [T.rev, 'Yes', 1.1], [T.own, 'Dance', 1.1], [T.before, 'No', 1.1], [T.first, 'ThumbsUp', 1.3], [T.win, 'Dance', 1.2], [T.run, 'Yes', 1.1], [T.thing, 'No', 1.2], [T.cta, 'Wave', 1.3], [T.send, 'ThumbsUp', 1.1]]
function act(t) { for (const k in ACT) ACT[k][0].setEffectiveWeight(0); let i = 0; ACTS.forEach((a, j) => { if (t >= a[0]) i = j }); const set = (j, w) => { const [s, n, sp] = ACTS[j], [a, d] = ACT[n], l = Math.max(0, t - s) * sp; a.time = ONCE.has(n) ? Math.min(l, d - .02) : l % d; a.setEffectiveWeight(a.getEffectiveWeight() + w) }; const k = i ? seg(t, ACTS[i][0], ACTS[i][0] + .18) : 1; set(i, k); if (k < 1) set(ACTS[i - 1][1] === ACTS[i][1] ? i : i - 1, 1 - k); mixer.update(0) }

// ---- glass cards
const title = (n, a, b, big = 104) => st.card(n, 920, b ? 230 : 180, (x, w, h, A = a, B = b) => { let s = big; x.font = s + 'px Clash'; s = Math.min(s, s * 840 / x.measureText(A).width); if (A) text(x, A, w / 2, b ? 92 : h / 2 + 4, s, '#fff'); if (B) text(x, B, w / 2, 180, 46, '#ffd35a', 'Gen') })
const TT = [[st.card('hook', 940, 290, () => { }), 0, T.talk - .1], [title('talk', 'YOU TALK', 'say what you want'), T.talk, T.uses - .12], [title('uses', 'AI CLICKS', 'it uses your computer'), T.uses - .02, T.sky - .1], [title('dive', 'SKYDIVE', 'by OpenAI, 14 December'), T.sky, T.needs - .1], [title('pro', 'ChatGPT PRO', 'from $100 a month', 100), T.needs, T.free - .1],
  [st.card('free', 920, 250, () => { }), T.free, T.name - .1], [title('name', 'Opensky', '★ 0 on GitHub', 120), T.name, T.say - .1], [title('say', 'SAY IT', '"open my downloads"'), T.say, T.done - .08], [title('done', 'DONE', 'no clicks from you'), T.done, T.ask - .08], [title('ask', 'ASK ANYTHING', 'about what is on screen'), T.ask, T.finds - .08], [title('rev', 'READS REVIEWS', 'and tells you the answer'), T.finds, T.own - .1],
  [title('own', 'ITS OWN MOUSE', 'on Windows and Mac'), T.own, T.before - .1], [title('safe', 'IT ASKS FIRST', 'send, buy, delete'), T.before, T.win - .1], [title('os', 'WORKS ON ALL 3', 'Windows, Mac, Linux'), T.win, T.run - .1], [title('loc', 'STAYS PRIVATE', 'local mode, Windows and Mac'), T.run, T.gpt - .08], [title('gpt', 'OR ChatGPT', 'uses your plan'), T.gpt, T.thing - .1], [title('paid', 'ONE THING', 'paid AI models cost extra'), T.thing, T.cta - .1]]
const cta = st.card('cta', 920, 290, (x, w, h, ty = '', p = 0) => { text(x, 'COMMENT', w / 2, 82, 100, '#fff'); rr(x, 40, 150, w - 80, 108, 54, '#fff'); x.fillStyle = '#ffc629'; x.beginPath(); x.arc(98, 204, 38, 0, 7); x.fill(); text(x, '0', 98, 207, 46, INK); text(x, ty, 160, 207, 66, INK, 'Clash', 'left'); const s = 1 - p * .14; rr(x, w - 145 - 78 * s, 204 - 38 * s, 156 * s, 76 * s, 38 * s, '#2f66ff'); text(x, 'Post', w - 145, 206, 36 * s, '#fff', 'Gen') })

// ---- moves: [start, seconds, ...values]
const track = (keys, t) => { let v = keys[0].slice(2); for (const [a, d, ...n] of keys.slice(1)) { if (t < a) break; const k = io(seg(t, a, a + d)); v = v.map((x, i) => lerp(x, n[i], k)) } return v }
const CAM = [[0, 0, .5, 2.2, 11.6, 0, 2, 0], [0, 1.4, -.2, 2.1, 12.5, 0, 2, 0], [T.talk - .1, .5, -.7, 2.4, 12.6, 0, 2, 0], [T.sky - .1, .6, .6, 2.6, 13.0, 0, 2, 0], [T.needs - .1, .5, -.5, 2.2, 12.6, 0, 2, 0], [T.free - .1, .5, .6, 2.2, 12.8, 0, 2, 0], [T.name - .1, .5, -.4, 2.2, 12.4, 0, 2, 0], [T.say - .1, .5, .7, 2.4, 12.5, 0, 2, 0], [T.ask - .1, .5, -.7, 2.4, 12.5, 0, 2, 0], [T.rev - .2, 1, .1, 2.2, 12.1, 0, 2, 0], [T.own - .1, .5, .7, 2.4, 12.6, 0, 2, 0], [T.before - .1, .5, -.5, 2.3, 12.6, 0, 2, 0], [T.win - .1, .5, .6, 2.3, 12.6, 0, 2, 0], [T.run - .1, .5, -.6, 2.3, 12.4, 0, 2, 0], [T.thing - .1, .4, .5, 2.2, 12.6, 0, 2, 0], [T.cta - .05, .45, -.6, 2.2, 12.5, 0, 2, 0], [T.send - .2, .7, .2, 2.1, 12.0, 0, 2, 0]]
const BOT = [[0, 0, 1.0, 0, 1.2, 1.45, -.3], [T.uses, .4, 1.0, 0, 1.2, 1.4, -.35], [T.sky - .06, .02, -.05, 0, 1.0, 1.3, 0], [T.needs - .02, .4, 1.0, 0, 1.2, 1.4, -.4], [T.own, .4, 1.1, 0, 1.3, 1.2, -.35], [T.before, .4, 1.0, 0, 1.2, 1.4, -.4], [T.cta, .4, 1.0, 0, 1.25, 1.55, -.3]]
// the blue pointer: [start, seconds, x, y on the monitor, size]
const go = (a, d, n, s = .46) => [a, d, ...SPOT[n], s], PTR = [[0, 0, 1500, 900, .01], [T.uses + .35, .02, 480, 160, .01], [T.sky - .1, .1, 480, 160, .01], [T.free, .02, 1300, 500, 1.2], [T.free + .03, Math.max(.2, T.hit - T.free - .03), 520, 800, 1.25], [T.hit + .06, .32, 1110, 560, .5], [T.name - .1, .3, 1090, 330, .5], go(T.dl - .2, .4, 'icon'), [T.ask, .4, 1090, 110, .46], go(T.finds, .35, 'stars'), [T.tells - .1, .4, 1100, 330, .46], [T.own, .35, 880, 220, .9], [T.blue, .35, 1010, 330, .9], [T.keep - .2, .4, 860, 470, .9], [T.keep + .25, .4, 1000, 250, .9], [T.before, .35, 1100, 470, .46], [T.win, .3, 300, 420, .46], [T.mac - .1, .25, 670, 420, .46], [T.lin - .1, .25, 1030, 420, .46], go(T.local - .35, .35, 'local'), go(T.gpt + .05, .35, 'gpt'), [T.thing, .3, 1300, 1000, .01], [T.send, .02, 1050, 640, .46], go(T.link - .1, .35, 'dm', .6)]
const CLICK = [T.dl + .22, T.finds + .36, T.local + .02, T.gpt + .4, T.link + .27]
const YOU = [[0, 0, 300, 250, 0], [T.own, .02, 330, 220, .8], [T.blue + .1, .4, 180, 420, .8], [T.keep, .35, 400, 300, .8], [T.keep + .4, .35, 220, 230, .8], [T.before - .12, .1, 220, 230, .01]]
const PRESS = T.first + .02

const capEl = $('#cap')
function captions(t) { let i = 0; WORDS.forEach((w, k) => { if (t >= w[1] - .03) i = k }); const brk = k => /[.?!,]$/.test(WORDS[k - 1][0]); let a = 0; for (let k = 1; k <= i; k++) if (k - a === 3 || brk(k)) a = k; let b = a + 1; while (b < WORDS.length && b - a < 3 && !brk(b)) b++
  const key = a + ':' + b; if (capEl.dataset.k !== key) { capEl.dataset.k = key; capEl.innerHTML = WORDS.slice(a, b).map(w => `<span>${w[0].replace(/[.,]$/, '')}</span>`).join(''); capEl.dataset.w = [...capEl.children].reduce((v, s) => v + s.offsetWidth + 22, 0) } capEl.style.transform = `scale(${(.82 + .18 * Math.min(1.08, spring(t, WORDS[a][1] - .05, 14, 16))) * Math.min(1, 900 / capEl.dataset.w)})`;[...capEl.children].forEach((s, k) => { const on = a + k === i; s.style.color = on ? '#ffc629' : '#fff'; s.style.transform = `translateY(${on ? -6 * bump(t, WORDS[i][1] - .03, .22) : 0}px)` }) }
const c0 = new THREE.Color(), c1 = new THREE.Color(), PV = new THREE.Vector3(), shut = q => 1 - io(q), pop = (t, a, b, k = 10, w = 13) => t < a || t > b + .16 ? 0 : cl(spring(t, a, k, w), 0, 1.12) * shut(seg(t, b, b + .15))
window.DURATION = DUR; window.TIMES = T
window.seek = (t, draw = true) => {
  t = cl(t, 0, DUR); tl.time(Math.min(t, tl.duration())); st.begin(); let s = 0; SETS.forEach((x, i) => { if (t >= x[0] - .02) s = i }); c1.setHex(SETS[s][1]); if (s) c1.lerpColors(c0.setHex(SETS[s - 1][1]), c1, io(seg(t, SETS[s][0] - .02, SETS[s][0] + .16))); room.paint(c1.getHex())
  $('#hook').style.visibility = t < T.talk - .02 ? 'visible' : 'hidden'; $('#free').style.visibility = $('#strike').style.visibility = t >= T.free && t < T.name - .06 ? 'visible' : 'hidden'
  const [cx, cy, cz, lx, ly, lz] = track(CAM, t), kick = CLICK.reduce((v, a) => v + bump(t, a, .2) * .6, 0) + bump(t, T.hit, .26) * 2.4 + bump(t, PRESS, .22) * 1.4
  cam.position.set(cx + Math.sin(t * .8) * .08, cy + Math.sin(t * 1.1) * .04, cz - kick * .16); cam.lookAt(lx, ly, lz)
  monitor.rotation.set(-.02, Math.sin(t * .7) * .03, bump(t, T.hit, .3) * Math.sin(t * 40) * .02); monitor.updateMatrixWorld(true); monS.paint(t, morph.getAttribute('d'))
  { const [x, y, z] = track(PTR, t), k = CLICK.reduce((v, a) => v + bump(t, a - .06, .22), 0), sz = track(PTR, t)[2], hitk = bump(t, T.hit - .05, .25); show(mine, z > .02 ? sz * (1 - k * .16) : 0); mine.position.copy(onMon(x, y, .26 + (t > T.free && t < T.name ? 1.9 - hitk * .4 : 0) - k * .1)); mine.rotation.set(0, -.25 + Math.sin(t * 2) * .12, .08 + Math.sin(t * 1.6) * .06 + hitk * .25) }
  { const [x, y, z] = track(YOU, t); show(yours, z > .02 ? z : 0); yours.position.copy(onMon(x, y, .3)); yours.rotation.set(0, .2 + Math.sin(t * 2.3) * .12, .08) }
  { // price tag: hangs in the hook, comes back for "Pro", gets hit at "free"
    const up = io(seg(t, T.talk - .3, T.talk)), back = spring(t, T.pro - .05, 6, 9), f = t - T.hit; let y = t < T.talk ? 2.3 + up * 4.5 : t < T.pro - .05 ? 9 : lerp(4, .6, back)
    tag.visible = y < 6.4 && f < 1.1; tag.children[1].visible = tag.children[2].visible = t < T.talk; tag.scale.setScalar(t < T.talk ? .95 : .9); tag.position.set(t < T.talk ? 0 : -.75, y, t < T.talk ? -.1 : 1.1); tag.rotation.set(0, .16 + Math.sin(t * 1.9) * .12, Math.sin(t * 3.1) * (t < T.talk ? .04 : .015) + (t < 1 ? Math.sin(t * 12) * .1 * (1 - t) : 0)); if (f > 0) { tag.position.x -= f * 4.5; tag.position.y += f * 2.4 - f * f * 6; tag.position.z += f * 2; tag.rotation.set(f * 5, f * 4, f * 7) } }
  act(t); { let [x, y, z, h, ry] = track(BOT, t); const fall = t > T.sky - .06 && t < T.needs, q = seg(t, T.sky, T.needs + .02), hop = [T.talk, T.hit, T.say, T.ask, T.win, T.run, T.cta].reduce((v, a) => v + bump(t, a - .02, .36), 0) * .16; if (fall) { y = 1.55 * (1 - out(q * 1.02)) ** 1.0 + .0; x += Math.sin(t * 3) * .12 }
    bot.position.set(x, y + .03 + hop, z); bot.scale.setScalar(h); bot.rotation.set(0, ry + Math.sin(t * .9) * .07, fall ? Math.sin(t * 3) * .1 : 0); show(chute, fall ? .92 * cl(spring(t, T.sky - .06, 11, 10), 0, 1.1) : t >= T.needs && t < T.needs + .3 ? .92 * shut(seg(t, T.needs, T.needs + .28)) : 0); chute.position.set(x - Math.sin(t * 3) * .1, y + h * .78 + 1.05, z); chute.rotation.set(.12, t * .3, fall ? Math.sin(t * 3) * .1 : seg(t, T.needs, T.needs + .3) * 1.2)
    if (head) { const d = head.morphTargetDictionary, m = head.morphTargetInfluences; m[d.Surprised] = cl(bump(t, T.sky, 1.2) + bump(t, T.hit, .8) + bump(t, T.done, .7)) * .9; m[d.Angry] = cl((1 - seg(t, T.talk - .1, T.talk + .1)) + seg(t, T.needs, T.needs + .2) * (1 - seg(t, T.free, T.free + .15)) + seg(t, T.thing, T.thing + .15) * (1 - seg(t, T.cta - .1, T.cta))) * .5 } }
  burst.forEach((o, i) => { const l = t - T.hit - .02 - i * .008, a = rnd(i) * 6.28; if (l < 0 || l > .95) { o.visible = false; return } show(o, (.07 + rnd(i + 80) * .1) * Math.min(1, l * 9, (.95 - l) * 5)); o.position.set(-.4 + Math.cos(a) * (.6 + rnd(i + 9) * 1.5) * out(l * 1.4), 2.1 + Math.sin(a) * .7 * out(l * 2) + rnd(i + 40) * 1.2 * out(l * 1.5) - l * l * (2.2 + rnd(i) * 1.5), .9 + rnd(i + 60) * 1.0); o.rotation.set(l * 5 * rnd(i + 3), l * 6 * rnd(i + 5), l * 3) })
  five.forEach((o, i) => { const a = T.rev + i * .08; show(o, 0.19 * pop(t, a, T.own - .16 + i * .02, 11, 14)); o.position.set(-1.32 + i * .42, .5 + Math.abs(Math.sin(cl((t - a) * 2.6, 0, Math.PI))) * .3 * (t < a + 1.2 ? 1 : 0), 1.15); o.rotation.set(0, -.15 + Math.sin(t * 2 + i * .7) * .18 + (1 - spring(t, a, 6, 9)) * 4, 0) })
  osB.forEach((o, i) => { const a = [T.win, T.mac, T.lin][i], k = seg(t, a - .1, a + .16), q = seg(t, T.run - .16, T.run + .06); o.visible = t > a - .1 && q < 1; o.position.set(-.76 - q * 3.5, .27 + i * .47 + (1 - k * k) * 3.2 + bump(t, a + .16, .2) * .08, 1.2); o.rotation.set(0, .22 - i * .2 + (1 - k) * 1.2, (1 - k) * .4); o.scale.set(1 + bump(t, a + .14, .2) * .06, 1 - bump(t, a + .14, .2) * .12, 1) })
  { const p = bump(t, PRESS, .3); show(btn, .92 * pop(t, T.before + .05, T.win - .2)); btn.position.set(-.72, .62, 1.25); btn.rotation.set(-.32, .18, 0); capB.position.z = -.12 * p; btn.updateMatrixWorld(true)
    const h = t > PRESS - .5 && t < PRESS + .45 && btn.visible; hand.visible = h; if (h) { const c = capB.localToWorld(PV.set(.1, -.02, .22)).clone(), inn = io(seg(t, PRESS - .5, PRESS + .02)), off = io(seg(t, PRESS + .16, PRESS + .45)), d = 1 - inn + off; hand.position.copy(c).add(PV.set(-d * .5, -d * 3.6, .1 + d * .9)); hand.rotation.set(-.9, -.1, -.22); hand.scale.setScalar(.78) } }
  mice.forEach((o, i) => { show(o, .84 * pop(t, T.own + i * .12, T.before - .16)); const a = t * 5 + i * 2.4; o.position.set(-1.02 + i * .84 + Math.cos(a) * .05, .42 + Math.sin(a) * .04, 1.1); o.rotation.set(.85, .1 - i * .2, 0) })
  { show(lock, .92 * pop(t, T.run + .05, T.gpt - .1, 9, 11)); lock.position.set(-.85, .5 + Math.sin(t * 2.6) * .03, 1.2); lock.rotation.set(0, .3 + Math.sin(t * 1.8) * .3 + (1 - spring(t, T.run + .05, 6, 8)) * 3, 0) }
  coins.forEach((o, i) => { const a = T.paid - .05 + i * .075, k = seg(t, a, a + .2), q = seg(t, T.cta - .15, T.cta + .08); o.visible = t > a && q < 1; o.position.set(-.85 + (rnd(i) - .5) * .1 - q * 3.5, .09 + i * .113 + (1 - k * k) * 3, 1.2 + (rnd(i + 9) - .5) * .08); o.rotation.set((1 - k) * 4, i, (1 - k) * 2) })
  show(keyboard, t < T.rev - .2 ? 1 : t < T.gpt ? shut(seg(t, T.rev - .2, T.rev)) : t < T.cta ? cl(spring(t, T.gpt + .02, 10, 12), 0, 1.1) * shut(seg(t, T.thing - .1, T.thing + .05)) : cl(spring(t, T.cta + .1, 10, 12), 0, 1.1))
  // cards
  const sway = { rx: Math.sin(t * 1.3) * .03, ry: Math.sin(t * .9) * .06 }
  for (const [c, a, b] of TT) { const k = t < a || t >= b + .1 ? 0 : (a <= 0 ? 1 : cl(.6 + .4 * spring(t, a, 12, 15), 0, 1.06)) * (1 - seg(t, b, b + .1)), flat = c.name === 'hook' || c.name === 'free'; if (c.name === 'name') c.paint('Opensky', '★ ' + Math.round(10081 * out(seg(t, T.name + .1, T.nameW + .5))).toLocaleString('en-US') + ' on GitHub'); c.at(540, c.name === 'hook' ? 290 : 285, k, flat ? {} : sway) }
  { const k = t < T.cta ? 0 : cl(.6 + .4 * spring(t, T.cta, 12, 15), 0, 1.06), n = Math.floor(cl(seg(t, T.word - .1, T.word + .2)) * 3 + .01); cta.paint('SKY'.slice(0, n) + (n < 3 && Math.floor(t * 6) % 2 ? '|' : ''), Math.round(bump(t, T.word + .26, .2) * 10) / 10); cta.at(540, 300, k, sway) }
  captions(t); { const a = capEl.firstChild.getBoundingClientRect(), b = capEl.lastChild.getBoundingClientRect(); st.LAY.push({ name: 'caption', kind: 'text', x: a.x, y: a.y, w: b.right - a.x, h: a.height, settled: true }) }; if (draw) st.render()
}
// what is where on the screen, for scripts/check_layout.cjs
window.LAYOUT = t => { window.seek(t, false); scene.updateMatrixWorld(true); st.track('robot', bot); st.track('monitor', monitor); st.track('tag', tag); return st.LAY.map(o => ({ ...o })) }
window.seek(0); window.READY = true
