// pbr-studio: a lit room, real materials, glass cards and a blurred background for videos drawn frame by frame.
// Everything depends only on what you pass in, so a frame is the same every time. See SKILL.md.
import * as THREE from 'three'
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'
import { EXRLoader } from 'three/examples/jsm/loaders/EXRLoader.js'
export { THREE, RoundedBoxGeometry }

// ---- textures made in code: [colour, normal, roughness] from one height map, all tile
function noise(seed) {
  const h = (x, y) => { let n = Math.imul(x, 374761393) + Math.imul(y, 668265263) + Math.imul(seed, 1274126177); n = Math.imul(n ^ (n >>> 13), 1274126177); return ((n ^ (n >>> 16)) >>> 0) / 4294967295 }
  const s = t => t * t * (3 - 2 * t), m = (a, n) => ((a % n) + n) % n
  const v = (x, y, px, py) => { const i = Math.floor(x), j = Math.floor(y), u = s(x - i), w = s(y - j), a = h(m(i, px), m(j, py)), b = h(m(i + 1, px), m(j, py)), c = h(m(i, px), m(j + 1, py)), d = h(m(i + 1, px), m(j + 1, py)); return a + (b - a) * u + (c - a) * w + (a - b - c + d) * u * w }
  return (x, y, fx, fy, oct = 4) => { let r = 0, a = .5; for (let o = 0; o < oct; o++, a /= 2, fx *= 2, fy *= 2) r += a * v(x * fx, y * fy, fx, fy); return r }
}
const HEIGHT = {
  wood: n => (x, y) => { const p = Math.floor(y * 4), g = n(x + p * .31, y, 3, 64, 4) * .7 + n(x + p * .17, y, 2, 10, 3) * .6, e = Math.min(1, Math.abs((y * 4) % 1 - .5) < .488 ? 1 : 0); return [g * .5 * e + e * .3, .5 + (g - .6) * .9 + (n(p * .27, .5, 8, 2, 1) - .5) * .5, .42 + g * .35, e] },
  plaster: n => (x, y) => { const g = n(x, y, 14, 14, 5) * .7 + n(x, y, 60, 60, 2) * .3; return [g, .5 + (g - .47) * .35, .75 + g * .25, 1] },
  fabric: n => (x, y) => { const a = Math.sin(x * Math.PI * 128), b = Math.sin(y * Math.PI * 128), g = Math.max(a * Math.sign(b), b * Math.sign(a) * .8) * .35 + n(x, y, 40, 40, 2) * .4 + .3; return [g, .5 + (g - .5) * .5, .85, 1] },
  brushed: n => (x, y) => { const g = n(x, y, 2, 220, 2); return [g * .25, .5 + (g - .4) * .12, .62 + g * .6, 1] },
  smudge: n => (x, y) => { const g = n(x, y, 5, 5, 4); return [g * .1, .5, .7 + g * .6, 1] },
}
const cache = {}
export function maps(kind, { repeat = [1, 1], size = 1024, bump = 1, seed = 7 } = {}) {
  const key = [kind, size, bump, seed].join(); let c = cache[key]
  if (!c) {
    const f = HEIGHT[kind](noise(seed)), S = size, H = new Float32Array(S * S), mk = () => { const c = document.createElement('canvas'); c.width = c.height = S; const x = c.getContext('2d'), d = x.createImageData(S, S); return [c, x, d] }, [ca, xa, da] = mk(), [cn, xn, dn] = mk(), [cr, xr, dr] = mk()
    for (let j = 0, k = 0; j < S; j++) for (let i = 0; i < S; i++, k++) { const [h, a, r, e] = f(i / S, j / S); H[k] = h; const v = 255 * Math.min(1, Math.max(0, (.72 + a * .52) * (e ? 1 : .35))); da.data.set([v, v, v, 255], k * 4); const q = 255 * Math.min(1, Math.max(0, r)); dr.data.set([q, q, q, 255], k * 4) }
    for (let j = 0, k = 0; j < S; j++) for (let i = 0; i < S; i++, k++) { const dx = (H[j * S + (i + 1) % S] - H[j * S + (i + S - 1) % S]) * 6 * bump, dy = (H[((j + 1) % S) * S + i] - H[((j + S - 1) % S) * S + i]) * 6 * bump, l = Math.hypot(dx, dy, 1); dn.data.set([127.5 - 127.5 * dx / l, 127.5 + 127.5 * dy / l, 127.5 + 127.5 / l, 255], k * 4) }
    xa.putImageData(da, 0, 0); xn.putImageData(dn, 0, 0); xr.putImageData(dr, 0, 0); c = cache[key] = [ca, cn, cr]
  }
  const t = (cv, srgb) => { const t = new THREE.CanvasTexture(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat); t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t }
  return { map: t(c[0], true), normalMap: t(c[1]), roughnessMap: t(c[2]) }
}

// ---- materials. Metal is 0 or 1, never between. Values follow the measured table credited in SKILL.md.
const PRESET = {
  wood: [{ roughness: .62, clearcoat: .55, clearcoatRoughness: .22 }, 'wood', .5], plaster: [{ roughness: .95 }, 'plaster', .9], fabric: [{ roughness: .95, sheen: .6, sheenRoughness: .7 }, 'fabric', .7],
  metal: [{ metalness: 1, roughness: .38 }, 'brushed', .25], paint: [{ roughness: .38, clearcoat: .85, clearcoatRoughness: .08 }, 'smudge', 0], plastic: [{ roughness: .32, clearcoat: .25, clearcoatRoughness: .2 }, 'smudge', 0], rubber: [{ roughness: .86 }, null], ceramic: [{ roughness: .24, clearcoat: .75, clearcoatRoughness: .08 }, null],
}
export function material(name, color, { repeat = [1, 1], textured = true, ...over } = {}) {
  const [base, kind, n] = PRESET[name]; const m = new THREE.MeshPhysicalMaterial({ color, ...base, ...over })
  if (name === 'fabric') m.sheenColor.set(color).lerp(new THREE.Color(1, 1, 1), .4)
  if (kind && textured) { const t = maps(kind, { repeat }); m.roughnessMap = t.roughnessMap; if (name === 'wood') m.map = t.map; if (n) { m.normalMap = t.normalMap; m.normalScale.set(n, n) } }
  return m
}
export const mesh = (g, m, x = 0, y = 0, z = 0) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; return o }
export const box = (w, h, d, r, m, x, y, z) => mesh(new RoundedBoxGeometry(w, h, d, 5, r), m, x, y, z)
export const group = (...c) => { const g = new THREE.Group(); g.add(...c); return g }
export const show = (o, s) => { o.visible = s > .003; o.scale.setScalar(Math.max(s, .001)) }
// round off the facets of a low-poly model but keep its hard edges. (three's own helper merges points on very small models.)
export const smooth = (root, angle = .9) => root.traverse(o => {
  if (!o.isMesh) return; const g = o.geometry = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry, p = g.attributes.position, n = p.count, F = [], at = new Map(), N = new Float32Array(n * 3), v = [0, 1, 2].map(() => new THREE.Vector3()), min = Math.cos(angle); g.computeBoundingSphere(); const q = 2e4 / g.boundingSphere.radius
  const key = i => [p.getX(i), p.getY(i), p.getZ(i)].map(a => Math.round(a * q)).join()
  for (let i = 0; i < n; i += 3) { v.forEach((a, k) => a.fromBufferAttribute(p, i + k)); const f = v[1].clone().sub(v[0]).cross(v[2].clone().sub(v[0])); F.push([f.clone().normalize(), f]); for (let k = 0; k < 3; k++) { const h = key(i + k); at.has(h) ? at.get(h).push(i / 3) : at.set(h, [i / 3]) } }
  for (let i = 0; i < n; i++) { const me = F[i / 3 | 0][0], s = new THREE.Vector3(); for (const f of at.get(key(i))) if (F[f][0].dot(me) >= min) s.add(F[f][1]); s.normalize().toArray(N, i * 3) }
  g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); delete g.morphAttributes.normal
})

// ---- the studio
export async function studio({ canvas, width = 1080, height = 1920, hdri, fov = 30, shift = 0, blur = 20, exposure = 1 }) {
  const W = width, H = height, R = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true })
  R.setPixelRatio(1); R.setSize(W, H, false); R.toneMapping = THREE.NeutralToneMapping; R.toneMappingExposure = exposure; R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap; R.transmissionResolutionScale = .3
  const scene = new THREE.Scene(), room = new THREE.Scene(), cam = new THREE.PerspectiveCamera(fov, W / H, .1, 60); cam.setViewOffset(W, H, 0, shift, W, H); scene.add(cam)
  const eq = await new EXRLoader().loadAsync(hdri); eq.mapping = THREE.EquirectangularReflectionMapping; const env = new THREE.PMREMGenerator(R).fromEquirectangular(eq).texture
  for (const s of [scene, room]) { s.environment = env; s.environmentIntensity = s === room ? .16 : .34 }
  // key : fill about 3 : 1, plus a rim that takes the colour of the room
  const lights = s => { const k = s === room ? .42 : 1, key = new THREE.DirectionalLight(0xffeedb, 2.5 * k), fill = new THREE.DirectionalLight(0xdbe6ff, .7 * k); key.position.set(-3.8, 6.5, 6); fill.position.set(5, 3, 6); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 5; key.shadow.bias = -.0003; key.shadow.normalBias = .02; Object.assign(key.shadow.camera, { left: -5, right: 5, top: 6, bottom: -3, near: 1, far: 24 }); s.add(key, fill); return key }
  lights(scene); { const k = lights(room); k.shadow.autoUpdate = false; k.shadow.needsUpdate = true } // the room does not move
  const rims = [-1, 1].map(k => { const l = new THREE.PointLight(0xffffff, 26, 14); l.position.set(3.4 * k, 3.6, -1.6); scene.add(l); return l })
  // background: drawn at half size, then a round lens blur, so lamps become soft discs
  const rt = () => new THREE.WebGLRenderTarget(W / 2, H / 2, { type: THREE.HalfFloatType, samples: 0 }), A = rt(), B = rt(), quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({
    uniforms: { t: { value: A.texture }, r: { value: blur }, px: { value: new THREE.Vector2(2 / W, 2 / H) } }, depthTest: false, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',
    fragmentShader: 'varying vec2 u;uniform sampler2D t;uniform float r;uniform vec2 px;void main(){vec3 c=vec3(0.);float w=0.;for(int i=0;i<72;i++){float f=float(i),q=sqrt((f+.5)/72.)*r,a=f*2.39996;vec3 s=min(texture2D(t,clamp(u+vec2(cos(a),sin(a))*q*px,0.,1.)).rgb,vec3(14.));float k=1.+dot(s,vec3(.33))*.5;c+=s*k;w+=k;}gl_FragColor=vec4(c/w,1.);}' })), qs = new THREE.Scene(), qc = new THREE.Camera(); qs.add(quad); quad.frustumCulled = false
  scene.background = B.texture
  const PX = d => H / 2 / Math.tan(fov * Math.PI / 360) / d
  // ---- glass card: real refraction, locked to the screen. Position and size are in video pixels.
  const LAY = []
  function card(name, w, h, draw, { depth = 6, radius = 44, tint = 'rgba(14,20,38,.5)', kind = 'text' } = {}) {
    const k = PX(depth), g = new THREE.Group(), q = 2, c = document.createElement('canvas'); c.width = w * q; c.height = h * q; const x = c.getContext('2d'), map = new THREE.CanvasTexture(c); map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 8
    const body = new THREE.Mesh(new RoundedBoxGeometry(w / k, h / k, .07, 8, .034), new THREE.MeshPhysicalMaterial({ transmission: 1, roughness: .2, ior: 1.45, thickness: .35, clearcoat: 1, clearcoatRoughness: .05, specularIntensity: 1, envMapIntensity: 1.3 }))
    const s = new THREE.Shape(), a = w / k / 2, b = h / k / 2, r = radius / k; s.moveTo(-a + r, -b); s.lineTo(a - r, -b); s.quadraticCurveTo(a, -b, a, -b + r); s.lineTo(a, b - r); s.quadraticCurveTo(a, b, a - r, b); s.lineTo(-a + r, b); s.quadraticCurveTo(-a, b, -a, b - r); s.lineTo(-a, -b + r); s.quadraticCurveTo(-a, -b, -a + r, -b)
    body.geometry = new THREE.ExtrudeGeometry(s, { depth: .03, bevelEnabled: true, bevelSize: .016, bevelThickness: .016, bevelSegments: 6, curveSegments: 16 }); body.position.z = -.05
    const face = new THREE.Mesh(new THREE.PlaneGeometry(w / k, h / k), new THREE.MeshBasicMaterial({ map, transparent: true, toneMapped: false, depthWrite: false })); face.position.z = .002; face.renderOrder = 5
    g.add(body, face); cam.add(g); let last
    const o = { name, kind, group: g, paint(...v) { const id = JSON.stringify(v); if (id === last) return; last = id; x.setTransform(q, 0, 0, q, 0, 0); x.clearRect(0, 0, w, h); x.fillStyle = tint; x.beginPath(); x.roundRect(0, 0, w, h, radius); x.fill(); x.strokeStyle = 'rgba(255,255,255,.5)'; x.lineWidth = 2.5; x.beginPath(); x.roundRect(2, 2, w - 4, h - 4, radius - 2); x.stroke(); draw(x, w, h, ...v); map.needsUpdate = true },
      at(cx, cy, scale = 1, { rx = 0, ry = 0, rz = 0 } = {}) { show(g, scale); g.position.set((cx - W / 2) / k, (H / 2 - shift - cy) / k, -depth); g.rotation.set(rx, ry, rz); if (g.visible) LAY.push({ name, kind, x: cx - w * scale / 2, y: cy - h * scale / 2, w: w * scale, h: h * scale, settled: Math.abs(scale - 1) < .02 }) } }
    o.paint(); return o
  }
  const v = new THREE.Vector3(), bb = new THREE.Box3()
  return { R, scene, room, cam, rims, card, LAY,
    // stronger reflections for chosen metals, without making the whole scene brighter
    shine(k, ...ms) { for (const m of ms) { m.envMap = env; m.envMapIntensity = k } },
    begin() { LAY.length = 0 },
    // remember where a 3D object is on screen, for the layout check
    track(name, o, kind = 'object') { if (!o.visible) return; bb.setFromObject(o); let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (let i = 0; i < 8; i++) { v.set(i & 1 ? bb.max.x : bb.min.x, i & 2 ? bb.max.y : bb.min.y, i & 4 ? bb.max.z : bb.min.z).project(cam); x0 = Math.min(x0, v.x); x1 = Math.max(x1, v.x); y0 = Math.min(y0, -v.y); y1 = Math.max(y1, -v.y) } LAY.push({ name, kind, x: (x0 + 1) * W / 2, y: (y0 + 1) * H / 2, w: (x1 - x0) * W / 2, h: (y1 - y0) * H / 2, settled: true }) },
    text(name, el) { const r = el.getBoundingClientRect(); LAY.push({ name, kind: 'text', x: r.x, y: r.y, w: r.width, h: r.height, settled: true }) },
    render() { cam.updateMatrixWorld(true); const tm = R.toneMapping; R.toneMapping = THREE.NoToneMapping; R.setRenderTarget(A); R.render(room, cam); R.setRenderTarget(B); R.render(qs, qc); R.setRenderTarget(null); R.toneMapping = tm; R.render(scene, cam) } }
}

// ---- a ready room for the background: painted wall, wood slats, shelves, lamps. paint(colour) changes wall, LED and rims.
export function deskRoom(st, { z = -3.6 } = {}) {
  const g = st.room, wall = material('plaster', 0xffffff, { repeat: [3, 3] }), slat = material('wood', 0xb07a4a, { repeat: [.12, 1.2] }), oak = material('wood', 0xc58f5c, { repeat: [1, .2] }), led = new THREE.MeshBasicMaterial({ toneMapped: false }), warm = new THREE.MeshBasicMaterial({ color: new THREE.Color(9, 5.6, 2.6) }), C = c => material('plastic', c, { textured: false })
  g.add(mesh(new THREE.PlaneGeometry(16, 14), wall, 0, 4, z)); const sg = new RoundedBoxGeometry(.2, 12, .16, 2, .03), sl = new THREE.InstancedMesh(sg, slat, 9), m4 = new THREE.Matrix4(); for (let i = 0; i < 9; i++) sl.setMatrixAt(i, m4.makeTranslation(1.55 + i * .3, 3.5, z + .1)); sl.castShadow = sl.receiveShadow = true; sl.frustumCulled = false; g.add(sl)
  g.add(box(.09, 12, .09, .03, led, 1.28, 3.5, z + .1))
  for (const y of [2.5, 4.35]) { g.add(box(3.4, .12, .7, .03, oak, -1.55, y, z + .36), box(3.3, .05, .05, .02, led, -1.55, y - .1, z + .1)) }
  let x = -3.0; const cols = [0xf0443a, 0xf7f7fb, 0x4f7cff, 0xffc629, 0x1b2233, 0x36c98f, 0xf7f7fb, 0xff8a5c]; for (let i = 0; i < 8; i++) { const w = .13 + (i * 7 % 5) * .025, h = .72 + (i * 5 % 4) * .1; g.add(box(w, h, .5, .02, C(cols[i]), x + w / 2, 2.56 + h / 2, z + .38)); x += w + .015 }
  const pot = (px, py, s) => { const p = group(mesh(new THREE.CylinderGeometry(.24, .18, .38, 28), material('ceramic', 0xf4efe6), 0, .19, 0)); const leaf = C(0x2f9e63); for (let i = 0; i < 16; i++) { const l = mesh(new THREE.SphereGeometry(.13, 10, 8), leaf, Math.cos(i * 2.4) * .26 * Math.sqrt(i / 16 + .1), .5 + (i % 5) * .11, Math.sin(i * 2.4) * .22); l.scale.set(.7, 1.6, .35); l.rotation.set(Math.sin(i) * .7, i * 2.4, Math.cos(i * 1.7) * .7); p.add(l) } p.position.set(px, py, z + .38); p.scale.setScalar(s); g.add(p) }
  pot(-.75, 2.56, 1.05); pot(-2.6, 4.41, 1.1)
  const lamp = mesh(new THREE.SphereGeometry(.24, 24, 16), warm, -1.3, 4.68, z + .4); lamp.castShadow = false; g.add(lamp); const ll = new THREE.PointLight(0xffb468, 12, 7); ll.position.set(-1.3, 4.75, z + 1); g.add(ll)
  for (let i = 0; i < 13; i++) { const b = mesh(new THREE.SphereGeometry(.05, 10, 8), warm, -3.4 + i * .56, 5.75 - Math.sin(i / 12 * Math.PI * 2 % Math.PI) * .45, z + .5); b.castShadow = false; g.add(b) }
  const glow = new THREE.PointLight(0xffffff, 9, 9); glow.position.set(1.0, 3.6, z + .8); g.add(glow); const c = new THREE.Color()
  return { paint(hex, light = hex) { wall.color.setHex(hex); c.setHex(light); led.color.copy(c).multiplyScalar(3.4); glow.color.copy(c); st.rims.forEach(l => l.color.copy(c)) } }
}
