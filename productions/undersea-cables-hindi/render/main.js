// Undersea cables reel: deterministic three.js scene. window.render(t) draws the frame at time t (seconds).
import * as THREE from "three";
import { geoEquirectangular, geoPath, geoGraticule10 } from "d3-geo";
import { feature } from "topojson-client";
import land110 from "world-atlas/land-110m.json";

const TL = window.TL, W = 1080, H = 1920;
const SEG = Object.fromEntries(TL.segs.map((s) => [s.id, s]));
const wordAt = (seg, word, nth = 0) => SEG[seg].words.filter((w) => w[0].startsWith(word))[nth][1];

// ---------- helpers ----------
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const pr = (t, a, b) => clamp((t - a) / (b - a));
const sm = (x) => x * x * (3 - 2 * x);
const eo = (x) => 1 - Math.pow(1 - x, 3);
const eio = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const back = (x) => 1 + 2.2 * Math.pow(x - 1, 3) + 1.2 * Math.pow(x - 1, 2);
const lerp = (a, b, x) => a + (b - a) * x;
const fade = (t, a, b, d = 0.3) => Math.min(pr(t, a, a + d), 1 - pr(t, b - d, b));
const V = (x, y, z) => new THREE.Vector3(x, y, z);
function rng(seed) { let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }
const C = { cyan: 0x2fe6ff, deep: 0x04223f, navy: 0x050b1e, amber: 0xffc83d, red: 0xff4d4d, green: 0x48f08b };

// ---------- timeline ----------
const S = TL.segs.map((s) => s.start), E = TL.segs.map((s) => s.end);
const tCompare = wordAt("s3", "और") - 0.18;
const B = [0, S[1] - 0.17, S[2] - 0.17, tCompare, S[3] - 0.17, S[4] - 0.17, S[5] - 0.17, S[6] - 0.17, TL.dur + 1];
const sceneAt = (t) => { let k = 0; while (k < 7 && t >= B[k + 1]) k++; return k; };

// ---------- renderer ----------
const canvas = document.getElementById("gl");
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
const scale = +(new URLSearchParams(location.search).get("scale") || 1);
renderer.setPixelRatio(scale); renderer.setSize(W, H, false);
renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.15;
const scene = new THREE.Scene();
const cam = new THREE.PerspectiveCamera(35, W / H, 0.1, 400);
const hemi = new THREE.HemisphereLight(0x9fd8ff, 0x04121f, 1.1); scene.add(hemi);
const sun = new THREE.DirectionalLight(0xffffff, 2.2); sun.position.set(4, 10, 6); scene.add(sun);
const fill = new THREE.PointLight(0x2fe6ff, 0, 30); scene.add(fill);

const glowMat = (color, opacity = 1) => new THREE.MeshBasicMaterial({ color, transparent: true, opacity, blending: THREE.AdditiveBlending, depthWrite: false });
const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.6, metalness: 0.1, ...o });

function softDot() {
  const c = document.createElement("canvas"); c.width = c.height = 64; const g = c.getContext("2d");
  const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(0.4, "rgba(255,255,255,.45)"); gr.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = gr; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c);
}
const DOT = softDot();
function points(n, seed, fn, size, color, opacity = 0.8) {
  const r = rng(seed), pos = new Float32Array(n * 3), base = [];
  for (let i = 0; i < n; i++) { const p = fn(r); base.push(p, r()); pos.set(p, i * 3); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  const m = new THREE.Points(g, new THREE.PointsMaterial({ size, map: DOT, color, transparent: true, opacity, depthWrite: false, blending: THREE.AdditiveBlending, sizeAttenuation: true }));
  m.userData.base = base; return m;
}

// =====================================================================================
// WORLD A: sea surface + phone + satellite + seabed below (hook, CTA)
// =====================================================================================
const gSea = new THREE.Group(); scene.add(gSea);
const stars = points(500, 7, (r) => { const a = r() * 6.283, e = r() * 1.2 + 0.05, d = 120; return [Math.cos(a) * Math.cos(e) * d, Math.sin(e) * d, -Math.abs(Math.sin(a) * Math.cos(e) * d) - 10]; }, 1.6, 0xffffff, 0.9);
gSea.add(stars);
// water surface
const waterGeo = new THREE.PlaneGeometry(120, 120, 90, 90); waterGeo.rotateX(-Math.PI / 2);
const water = new THREE.Mesh(waterGeo, new THREE.MeshStandardMaterial({ color: 0x0a4a7a, roughness: 0.25, metalness: 0.5, transparent: true, opacity: 0.86, side: THREE.DoubleSide, emissive: 0x04304f, emissiveIntensity: 0.6 }));
gSea.add(water);
const wBase = waterGeo.attributes.position.array.slice();
function waves(t) {
  const p = waterGeo.attributes.position.array;
  for (let i = 0; i < p.length; i += 3) { const x = wBase[i], z = wBase[i + 2]; p[i + 1] = 0.09 * Math.sin(x * 0.9 + t * 1.6) + 0.07 * Math.sin(z * 1.3 - t * 1.2) + 0.05 * Math.sin((x + z) * 0.55 + t * 0.9); }
  waterGeo.attributes.position.needsUpdate = true; waterGeo.computeVertexNormals();
}
// phone
function phoneScreen(mode) {
  const c = document.createElement("canvas"); c.width = 512; c.height = 1024; const g = c.getContext("2d");
  const gr = g.createLinearGradient(0, 0, 512, 1024); gr.addColorStop(0, "#ff5fa2"); gr.addColorStop(0.5, "#7b5cff"); gr.addColorStop(1, "#12c2e9");
  g.fillStyle = gr; g.fillRect(0, 0, 512, 1024);
  g.fillStyle = "rgba(0,0,0,.18)"; g.fillRect(0, 0, 512, 1024);
  g.fillStyle = "#fff"; g.textAlign = "center";
  if (mode === "reel") {
    g.beginPath(); g.arc(256, 470, 120, 0, 6.283); g.fillStyle = "rgba(255,255,255,.22)"; g.fill();
    g.beginPath(); g.moveTo(216, 400); g.lineTo(326, 470); g.lineTo(216, 540); g.closePath(); g.fillStyle = "#fff"; g.fill();
    g.font = "700 54px Poppins"; g.fillText("Reels", 256, 120);
    for (let i = 0; i < 3; i++) { g.beginPath(); g.arc(446, 700 + i * 100, 30, 0, 6.283); g.fillStyle = "rgba(255,255,255,.85)"; g.fill(); }
    g.fillStyle = "rgba(255,255,255,.9)"; g.fillRect(40, 900, 300, 22); g.fillRect(40, 940, 210, 18);
  } else {
    g.beginPath(); g.arc(256, 330, 120, 0, 6.283); g.fillStyle = "#04223f"; g.fill();
    g.font = "800 150px Poppins"; g.fillStyle = "#2fe6ff"; g.fillText("C", 256, 384);
    g.fillStyle = "#fff"; g.font = "800 62px Poppins"; g.fillText("canwe.space", 256, 560);
    g.font = "600 36px Poppins"; g.fillText("Cloud • AI • DevOps", 256, 620);
    g.fillStyle = "#fff"; rr(g, 96, 700, 320, 110, 55); g.fill();
    g.fillStyle = "#0b63f6"; g.font = "800 60px Poppins"; g.fillText("Follow", 256, 776);
  }
  const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; return tx;
}
function rr(g, x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
function roundedBox(w, h, d, r) {
  const s = new THREE.Shape(), x = -w / 2, y = -h / 2;
  s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r); s.lineTo(x + w, y + h - r); s.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r); s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y);
  const g = new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: true, bevelSize: 0.02, bevelThickness: 0.02, bevelSegments: 3, curveSegments: 10 }); g.translate(0, 0, -d / 2); return g;
}
const phone = new THREE.Group(); gSea.add(phone);
phone.add(new THREE.Mesh(roundedBox(1.3, 2.6, 0.12, 0.2), std(0x11141c, { metalness: 0.7, roughness: 0.3 })));
let texReel, texFollow;
const screenMat = new THREE.MeshBasicMaterial({ color: 0xffffff });
const screen = new THREE.Mesh(new THREE.PlaneGeometry(1.16, 2.44), screenMat); screen.position.z = 0.085; phone.add(screen);
const phoneGlow = new THREE.Mesh(new THREE.PlaneGeometry(3.4, 4.8), new THREE.MeshBasicMaterial({ map: DOT, color: 0x7b9cff, transparent: true, opacity: 0.35, blending: THREE.AdditiveBlending, depthWrite: false })); phoneGlow.position.z = -0.2; phone.add(phoneGlow);
// satellite
const sat = new THREE.Group(); gSea.add(sat);
sat.add(new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.34, 0.5), std(0xd9dde6, { metalness: 0.8, roughness: 0.3 })));
for (const sx of [-1, 1]) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.72, 0.03, 0.34), std(0x1c4fd6, { metalness: 0.6, roughness: 0.3, emissive: 0x0a2a8a })); p.position.x = sx * 0.56; sat.add(p); }
const dish = new THREE.Mesh(new THREE.ConeGeometry(0.16, 0.14, 20, 1, true), std(0xffffff, { side: THREE.DoubleSide })); dish.position.set(0, -0.26, 0); sat.add(dish);
const satBeam = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 1, 8), glowMat(0xff6a6a, 0.9)); gSea.add(satBeam);
// beam from phone to the seabed cable
const dive = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 1, 12), glowMat(C.cyan, 0.95)); gSea.add(dive);
const diveGlow = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.14, 1, 12), glowMat(C.cyan, 0.22)); gSea.add(diveGlow);

// =====================================================================================
// SEABED (shared): floor, rocks, cable, particles, rays
// =====================================================================================
const gBed = new THREE.Group(); scene.add(gBed);
const bedGeo = new THREE.PlaneGeometry(160, 120, 120, 90); bedGeo.rotateX(-Math.PI / 2);
{ const p = bedGeo.attributes.position.array; for (let i = 0; i < p.length; i += 3) { const x = p[i], z = p[i + 2]; p[i + 1] = 0.22 * Math.sin(x * 0.5) * Math.cos(z * 0.6) + 0.12 * Math.sin(x * 1.7 + z * 1.1) + 0.5 * Math.sin(x * 0.08 + 1) * Math.sin(z * 0.11) - (Math.abs(z) < 1.2 ? 0 : 0); } bedGeo.computeVertexNormals(); }
const bed = new THREE.Mesh(bedGeo, std(0x3a86a6, { roughness: 1 })); gBed.add(bed);
const bedY = (x, z) => 0.22 * Math.sin(x * 0.5) * Math.cos(z * 0.6) + 0.12 * Math.sin(x * 1.7 + z * 1.1) + 0.5 * Math.sin(x * 0.08 + 1) * Math.sin(z * 0.11);
{ const r = rng(21); for (let i = 0; i < 46; i++) { const x = (r() - 0.5) * 60, z = (r() - 0.5) * 40 - 4; if (Math.abs(z) < 1.6) continue; const s = 0.25 + r() * 0.9; const m = new THREE.Mesh(new THREE.IcosahedronGeometry(s, 0), std(0x1d4a61, { roughness: 1, flatShading: true })); m.position.set(x, bedY(x, z) + s * 0.25, z); m.rotation.set(r() * 3, r() * 3, r() * 3); m.scale.y = 0.6; gBed.add(m); } }
const cableZ = (x) => 0.35 * Math.sin(x * 0.22);
function cablePts(x0, x1, n = 60) { const a = []; for (let i = 0; i <= n; i++) { const x = lerp(x0, x1, i / n), z = cableZ(x); a.push(V(x, bedY(x, z) + 0.13, z)); } return a; }
const cableMat = std(0x10131a, { roughness: 0.45, metalness: 0.3 });
const BRK = [-0.9, 1.5];
const cabL = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(cablePts(-60, BRK[0], 120)), 300, 0.11, 10), cableMat);
const cabR = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(cablePts(BRK[1], 60, 120)), 300, 0.11, 10), cableMat);
const cabM = new THREE.Group(); { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, BRK[1] - BRK[0] + 0.04, 10), cableMat); m.rotation.z = Math.PI / 2; cabM.add(m); }
const midX = (BRK[0] + BRK[1]) / 2, midY = bedY(midX, cableZ(midX)) + 0.13;
gBed.add(cabL, cabR, cabM);
const cabHaloL = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(cablePts(-60, BRK[0], 120)), 300, 0.26, 8), glowMat(C.cyan, 0.16)), cabHaloR = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(cablePts(BRK[1], 60, 120)), 300, 0.26, 8), glowMat(C.cyan, 0.16)); gBed.add(cabHaloL, cabHaloR);
const cableCurve = new THREE.CatmullRomCurve3(cablePts(-60, 60, 200));
const pulseGeo = new THREE.SphereGeometry(0.09, 10, 8);
const bedPulses = []; for (let i = 0; i < 26; i++) { const m = new THREE.Mesh(pulseGeo, glowMat(C.cyan, 0.95)); const h = new THREE.Sprite(new THREE.SpriteMaterial({ map: DOT, color: C.cyan, transparent: true, opacity: 0.8, blending: THREE.AdditiveBlending, depthWrite: false })); h.scale.setScalar(0.9); m.add(h); gBed.add(m); bedPulses.push(m); }
const snow = points(700, 3, (r) => [(r() - 0.5) * 30, r() * 14 - 1, (r() - 0.5) * 30], 0.11, 0xbfeaff, 0.55); gBed.add(snow);
const rays = new THREE.Group(); gBed.add(rays);
{ const r = rng(5); for (let i = 0; i < 9; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(0.9 + r() * 1.6, 30), new THREE.MeshBasicMaterial({ color: 0x8fe6ff, transparent: true, opacity: 0.05 + r() * 0.05, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide })); m.position.set((r() - 0.5) * 22, 9, -4 - r() * 14); m.rotation.z = 0.25 + r() * 0.15; m.userData.ph = r() * 6; rays.add(m); } }
// fault props: hull, chain, anchor, sparks, repair ship
const gFault = new THREE.Group(); gBed.add(gFault);
function hull(color) { const s = new THREE.Shape(); s.moveTo(-3.2, 0); s.lineTo(3.4, 0); s.quadraticCurveTo(3.1, -0.9, 2.2, -1.0); s.lineTo(-2.6, -1.0); s.quadraticCurveTo(-3.2, -0.8, -3.2, 0); const g = new THREE.ExtrudeGeometry(s, { depth: 1.6, bevelEnabled: false }); g.translate(0, 0, -0.8); return new THREE.Mesh(g, std(color, { roughness: 0.8 })); }
const SURF = 6.6;
const ship = hull(0x33414f); ship.position.set(0, SURF + 0.5, 0.2); gFault.add(ship);
const ship2 = hull(0xff8a1f); ship2.position.set(0, SURF + 0.5, 0.2); gFault.add(ship2);
const surfB = new THREE.Mesh(new THREE.PlaneGeometry(80, 60), new THREE.MeshBasicMaterial({ color: 0x5fd0ff, transparent: true, opacity: 0.35, side: THREE.DoubleSide })); surfB.rotation.x = Math.PI / 2; surfB.position.y = SURF; gFault.add(surfB);
const chain = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 1, 6), std(0x9aa6b2, { metalness: 0.8, roughness: 0.4 })); gFault.add(chain);
const anchor = new THREE.Group(); gFault.add(anchor);
{ const m = std(0xb9c2cc, { metalness: 0.85, roughness: 0.35 });
  const shank = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 1.2, 8), m); shank.position.y = 0.6; anchor.add(shank);
  const stock = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.045, 0.7, 8), m); stock.rotation.z = Math.PI / 2; stock.position.y = 1.08; anchor.add(stock);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.11, 0.03, 8, 16), m); ring.position.y = 1.3; anchor.add(ring);
  const arms = new THREE.Mesh(new THREE.TorusGeometry(0.5, 0.06, 8, 24, Math.PI), m); arms.rotation.z = Math.PI; arms.position.y = 0.5; anchor.add(arms);
  for (const sx of [-1, 1]) { const f = new THREE.Mesh(new THREE.ConeGeometry(0.14, 0.3, 4), m); f.position.set(sx * 0.5, 0.6, 0); anchor.add(f); } }
const line2 = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 1, 6), std(0xffc83d, { emissive: 0x7a5a00 })); gFault.add(line2);
const joint = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.9, 14), std(0xffc83d, { metalness: 0.6, roughness: 0.3, emissive: 0x3a2a00 })); joint.rotation.z = Math.PI / 2; gFault.add(joint);
const sparks = points(90, 11, (r) => { const a = r() * 6.283, b = r() * 3.14, s = 0.4 + r(); return [Math.cos(a) * Math.sin(b) * s, Math.cos(b) * s, Math.sin(a) * Math.sin(b) * s]; }, 0.22, 0xffd27a, 1); gFault.add(sparks);
const breakFlash = new THREE.Sprite(new THREE.SpriteMaterial({ map: DOT, color: 0xff5a3c, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false })); gFault.add(breakFlash);

// =====================================================================================
// GLOBE
// =====================================================================================
const gGlobe = new THREE.Group(); scene.add(gGlobe);
const GR = 2;
function ll(lat, lon, r = GR) { const th = (90 - lat) * Math.PI / 180, ph = (lon + 180) * Math.PI / 180; return V(-r * Math.cos(ph) * Math.sin(th), r * Math.cos(th), r * Math.sin(ph) * Math.sin(th)); }
function globeTexture() {
  const c = document.createElement("canvas"); c.width = 2048; c.height = 1024; const g = c.getContext("2d");
  const proj = geoEquirectangular().scale(2048 / (2 * Math.PI)).translate([1024, 512]), path = geoPath(proj, g);
  const gr = g.createLinearGradient(0, 0, 0, 1024); gr.addColorStop(0, "#07335c"); gr.addColorStop(0.5, "#0a4a80"); gr.addColorStop(1, "#07335c"); g.fillStyle = gr; g.fillRect(0, 0, 2048, 1024);
  g.beginPath(); path(geoGraticule10()); g.strokeStyle = "rgba(120,210,255,.14)"; g.lineWidth = 1.2; g.stroke();
  const land = feature(land110, land110.objects.land);
  g.beginPath(); path(land); g.fillStyle = "#11314a"; g.fill(); g.strokeStyle = "#6fe0ff"; g.lineWidth = 2.2; g.stroke();
  // dotted land texture
  g.save(); g.beginPath(); path(land); g.clip(); g.fillStyle = "rgba(111,224,255,.35)"; for (let y = 4; y < 1024; y += 9) for (let x = (y / 9 % 2) * 4.5; x < 2048; x += 9) { g.beginPath(); g.arc(x, y, 1.5, 0, 6.283); g.fill(); } g.restore();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
const globe = new THREE.Mesh(new THREE.SphereGeometry(GR, 96, 64), new THREE.MeshBasicMaterial({ color: 0xffffff }));
gGlobe.add(globe);
const atmo = new THREE.Mesh(new THREE.SphereGeometry(GR * 1.12, 48, 32), new THREE.ShaderMaterial({ transparent: true, side: THREE.BackSide, blending: THREE.AdditiveBlending, depthWrite: false,
  vertexShader: "varying vec3 n; void main(){ n = normalize(normalMatrix*normal); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }",
  fragmentShader: "varying vec3 n; void main(){ float i = pow(0.72 - dot(n, vec3(0.,0.,1.)), 2.4); gl_FragColor = vec4(0.25,0.8,1.,1.)*i*1.3; }" })); gGlobe.add(atmo);
const gStars = points(700, 9, (r) => { const a = r() * 6.283, b = Math.acos(2 * r() - 1), d = 90; return [Math.cos(a) * Math.sin(b) * d, Math.cos(b) * d, Math.sin(a) * Math.sin(b) * d]; }, 1.1, 0xffffff, 0.8); gGlobe.add(gStars);
const P = { ny: [40.5, -74], bude: [50.8, -4.6], vb: [36.8, -76], bilbao: [43.4, -3], fort: [-3.7, -38.5], lis: [38.7, -9.4], mrs: [43.3, 5.3], mum: [19.0, 72.8], che: [13.0, 80.3], koc: [9.9, 76.2], sin: [1.3, 103.9], hk: [22.2, 114.2], tok: [35, 140.2], la: [34, -118.6], syd: [-33.9, 151.3], haw: [21.3, -157.9], cpt: [-34, 18.3], mom: [-4.1, 39.8], fuj: [25.2, 56.5], per: [-32, 115.7], dji: [11.6, 43.3], gua: [13.5, 144.8], mia: [25.8, -80.1], dak: [14.7, -17.6] };
const ROUTES = [
  [P.ny, [47, -40], P.bude], [P.vb, [41, -40], P.bilbao], [P.fort, [18, -28], P.lis], [P.mia, [10, -62], P.fort],
  [P.mrs, [37, 11], [34, 22], [31.6, 32.2], [27.5, 34.2], [20, 38.6], [12.6, 43.4], [12.4, 51.5], [16, 62], P.mum],
  [P.mum, [12, 71.5], [6.5, 76.5], [5.3, 80.6], [9.5, 82.2], P.che], [P.che, [8, 90], [6, 96], [3.5, 100], P.sin],
  [P.mum, [22.5, 63], P.fuj], [P.mom, [3, 52], [12, 62], P.mum], [P.koc, [2, 68], [-12, 50], [-28, 38], P.cpt],
  [P.sin, [7, 108], [16, 113], P.hk], [P.hk, [26, 126], P.tok], [P.tok, [45, 170], [46, -150], P.la], [P.syd, [-18, 172], P.haw, P.la],
  [P.gua, [22, 135], P.tok], [P.gua, [8, 125], [3, 110], P.sin], [P.per, [-12, 106], [-3, 104.5], P.sin],
  [P.lis, [22, -19], P.dak, [3, -12], [-15, 5], P.cpt], [P.bude, [47, -8], P.lis], [P.lis, [36, -6], [37.5, 3], P.mrs],
];
const INDIA = new Set([4, 5, 6, 7, 8, 9]);
const routes = ROUTES.map((wp, i) => {
  const pts = []; for (let k = 0; k < wp.length - 1; k++) { const a = ll(...wp[k], 1), b = ll(...wp[k + 1], 1), n = Math.max(4, Math.ceil(a.angleTo(b) * 30)); for (let j = k ? 1 : 0; j <= n; j++) pts.push(a.clone().lerp(b, j / n).normalize().multiplyScalar(GR * 1.006)); }
  const curve = new THREE.CatmullRomCurve3(pts), len = curve.getLength();
  const seg = Math.ceil(len * 40);
  const tube = new THREE.Mesh(new THREE.TubeGeometry(curve, seg, 0.011, 6), new THREE.MeshBasicMaterial({ color: 0x8ff3ff }));
  const halo = new THREE.Mesh(new THREE.TubeGeometry(curve, seg, 0.034, 6), glowMat(C.cyan, 0.28));
  gGlobe.add(tube, halo);
  const pulses = []; const np = Math.max(1, Math.round(len / 1.1)); for (let k = 0; k < np; k++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: DOT, color: 0xffffff, transparent: true, opacity: 0.95, blending: THREE.AdditiveBlending, depthWrite: false })); s.scale.setScalar(0.13); gGlobe.add(s); pulses.push(s); }
  return { curve, len, tube, halo, pulses, i, total: tube.geometry.index.count, totalH: halo.geometry.index.count };
});
const cityDots = Object.entries(P).map(([k, p]) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: DOT, color: 0xffe9a8, transparent: true, opacity: 0.95, blending: THREE.AdditiveBlending, depthWrite: false })); s.position.copy(ll(p[0], p[1], GR * 1.012)); s.scale.setScalar(0.09); gGlobe.add(s); return [k, s]; });
const mumRing = new THREE.Mesh(new THREE.RingGeometry(0.9, 1, 48), new THREE.MeshBasicMaterial({ color: C.amber, transparent: true, side: THREE.DoubleSide, depthWrite: false })); gGlobe.add(mumRing);
const mumRing2 = mumRing.clone(); mumRing2.material = mumRing.material.clone(); gGlobe.add(mumRing2);
const mumDot = new THREE.Sprite(new THREE.SpriteMaterial({ map: DOT, color: C.amber, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })); gGlobe.add(mumDot);
// satellites around the globe (for the "<1%" beat)
const gSats = []; for (let i = 0; i < 5; i++) { const s = new THREE.Group(); s.add(new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.07, 0.1), std(0xdfe6f0))); const p = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.01, 0.08), std(0x2a5cff, { emissive: 0x10308a })); s.add(p); gGlobe.add(s); gSats.push(s); }

// =====================================================================================
// COMPARE (cable vs garden hose) and CUTAWAY
// =====================================================================================
const gCmp = new THREE.Group(); scene.add(gCmp);
const LEN = 14;
function tubeX(r, len, mat, seg = 40) { const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, len, seg, 1), mat); m.rotation.z = -Math.PI / 2; return m; }
function ringTex(colors) { const c = document.createElement("canvas"); c.width = c.height = 256; const g = c.getContext("2d"); colors.forEach(([r, col]) => { g.beginPath(); g.arc(128, 128, r * 128, 0, 6.283); g.fillStyle = col; g.fill(); }); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
const cmpCable = new THREE.Group(), cmpHose = new THREE.Group(); gCmp.add(cmpCable, cmpHose);
{ const b = tubeX(0.5, LEN, std(0x14171f, { roughness: 0.4, metalness: 0.2 })); b.position.x = -LEN / 2; cmpCable.add(b);
  const cap = new THREE.Mesh(new THREE.CircleGeometry(0.5, 48), new THREE.MeshBasicMaterial({ map: ringTex([[1, "#14171f"], [0.8, "#8d98a6"], [0.62, "#c8742e"], [0.46, "#e9f1f8"], [0.2, "#2fe6ff"]]) })); cap.rotation.y = Math.PI / 2; cap.position.x = 0.001; cmpCable.add(cap);
  const h = tubeX(0.5, LEN, std(0x1fae4b, { roughness: 0.5 })); h.position.x = -LEN / 2; cmpHose.add(h);
  for (let i = 0; i < 40; i++) { const rb = new THREE.Mesh(new THREE.TorusGeometry(0.5, 0.022, 6, 32), std(0x168a3a)); rb.rotation.y = Math.PI / 2; rb.position.x = -0.35 - i * 0.34; cmpHose.add(rb); }
  const capH = new THREE.Mesh(new THREE.CircleGeometry(0.5, 48), new THREE.MeshBasicMaterial({ map: ringTex([[1, "#1fae4b"], [0.72, "#06210f"]]) })); capH.rotation.y = Math.PI / 2; capH.position.x = 0.001; cmpHose.add(capH);
  const brass = tubeX(0.56, 0.5, std(0xd9a53a, { metalness: 0.9, roughness: 0.3 })); brass.position.x = -0.26; cmpHose.add(brass); }
const cmpSnow = points(260, 31, (r) => [(r() - 0.5) * 16, (r() - 0.5) * 18, (r() - 0.5) * 12 - 3], 0.1, 0xbfeaff, 0.5); gCmp.add(cmpSnow);

const gCut = new THREE.Group(); scene.add(gCut);
const cut = new THREE.Group(); gCut.add(cut);
const LAY = [
  { name: "jacket", r: 1.0, end: 0.0, mat: std(0x15181f, { roughness: 0.4, metalness: 0.2 }) },
  { name: "steel", r: 0.84, end: 1.15, mat: std(0xaeb8c4, { metalness: 0.9, roughness: 0.3 }) },
  { name: "copper", r: 0.6, end: 2.3, mat: std(0xd17a35, { metalness: 0.9, roughness: 0.28, emissive: 0x3a1800 }) },
  { name: "gel", r: 0.42, end: 3.4, mat: std(0xeaf3fb, { roughness: 0.2, metalness: 0, transparent: true, opacity: 0.92 }) },
];
const FIB_END = 4.9, BACK = -9;
LAY.forEach((L) => {
  const g = new THREE.Group(); cut.add(g); L.g = g;
  if (L.name === "steel") { const core = tubeX(0.7, 1, std(0x59626e, { metalness: 0.6 })); core.position.x = 0.5; g.add(core); for (let i = 0; i < 18; i++) { const a = i / 18 * 6.283; const w = tubeX(0.12, 1, L.mat, 10); w.position.set(0.5, Math.cos(a) * 0.74, Math.sin(a) * 0.74); g.add(w); const c = new THREE.Mesh(new THREE.SphereGeometry(0.12, 10, 8), L.mat); c.position.set(1, Math.cos(a) * 0.74, Math.sin(a) * 0.74); c.scale.x = 0.001; g.add(c); } }
  else { const b = tubeX(L.r, 1, L.mat, 48); b.position.x = 0.5; g.add(b); }
  const cap = new THREE.Mesh(new THREE.RingGeometry(L.r * 0.55, L.r, 48), L.mat); cap.rotation.y = Math.PI / 2; cap.position.x = 1.0005; g.add(cap);
});
const FCOL = [0x2fe6ff, 0xff5fa2, 0xffc83d, 0x48f08b, 0x9b7bff, 0xff8a3c, 0x7ad7ff, 0xffffff];
const fibres = FCOL.map((col, i) => { const a = i / 8 * 6.283, y = Math.cos(a) * 0.2, z = Math.sin(a) * 0.2; const f = tubeX(0.035, 1, new THREE.MeshBasicMaterial({ color: col }), 8); const fg = new THREE.Group(); fg.add(f); f.position.x = 0.5; fg.position.set(BACK, y, z); cut.add(fg);
  const tip = new THREE.Sprite(new THREE.SpriteMaterial({ map: DOT, color: col, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })); tip.scale.setScalar(0.5); cut.add(tip);
  const pulses = [0, 1, 2].map(() => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: DOT, color: 0xffffff, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })); s.scale.setScalar(0.34); cut.add(s); return s; });
  return { fg, tip, y, z, pulses }; });
const cutSnow = points(260, 41, (r) => [(r() - 0.5) * 18, (r() - 0.5) * 20, (r() - 0.5) * 12 - 4], 0.1, 0xbfeaff, 0.45); gCut.add(cutSnow);

// =====================================================================================
// HUD (DOM)
// =====================================================================================
const hud = document.getElementById("hud");
const el = (cls, html = "") => { const d = document.createElement("div"); d.className = cls; d.innerHTML = html; hud.appendChild(d); return d; };
const show = (d, a, dy = 40, sc = 0) => { d.style.opacity = a; d.style.transform = `translateY(${(1 - a) * dy}px) scale(${1 - sc * (1 - a)})`; };
const brand = el("brand", `<b>CanWe</b>.space`);
const hook1 = el("title top", `Internet <span class="x">आसमान</span> से नहीं…`);
const hook2 = el("title top2", `<span class="hl">समंदर के नीचे</span> से आता है!`);
const satX = el("xmark", "✕");
const st99 = el("stat", `<div class="big"><span id="n99">0</span>%</div><div class="lab">international internet<br><b>समंदर के नीचे की cables</b> से</div>`);
const stSat = el("chip", `Satellite: <b>1% से भी कम</b>`);
const st600 = el("stat", `<div class="big"><span id="n600">0</span>+</div><div class="lab"><b>undersea cables</b><br>पूरी दुनिया को जोड़ती हैं</div>`);
const cmpT = el("title top", `गहरे समंदर की cable<br><span class="hl">सिर्फ़ ~2 cm मोटी</span>`);
const cmpA = el("tag", `Undersea cable`), cmpB = el("tag g", `Garden pipe`);
const cutT = el("title top", `Cable के <span class="hl">अंदर</span> क्या है?`);
const cutL = [["Plastic cover", "पानी से बचाव"], ["Steel wires", "मज़बूती"], ["Copper tube", "बिजली (power)"], ["Waterproof gel", "fibre की सुरक्षा"], ["Glass fibres", "DATA = light"]].map(([a, b], i) => el("lab2" + (i === 4 ? " hot" : ""), `<b>${a}</b><span>${b}</span>`));
const svg = document.getElementById("svg");
const cutLines = cutL.map(() => { const l = document.createElementNS("http://www.w3.org/2000/svg", "path"); l.setAttribute("class", "lead"); svg.appendChild(l); return l; });
const indT = el("title top", `India का ज़्यादातर<br>international data…`);
const mumL = el("pin", `<b>MUMBAI</b><span>India का internet gateway</span>`);
const cheL = el("pin small", `Chennai`), kocL = el("pin small", `Kochi`);
const fltT = el("stat", `<div class="big sm">150–200</div><div class="lab">बार हर साल <b>cable टूटती है</b></div>`);
const fltA = el("chip warn", `Fishing nets`), fltB = el("chip warn", `Ship anchors`);
const fltX = el("fault", `CABLE FAULT`), fltOK = el("fault ok", `REPAIRED ✓`);
const ctaT = el("title top", `Internet slow है?<br><span class="hl">समंदर को याद करना!</span>`);
const cta = el("cta", `<div class="h">Follow</div><div class="at">@canwe.space</div>`);
const capHi = el("cap"), capEn = el("capen");
const flash = document.getElementById("flash");

// captions: chunk words
const CH = [];
TL.segs.forEach((s) => { let cur = []; const flush = () => { if (cur.length) { CH.push({ words: cur, start: cur[0][1], seg: s }); cur = []; } };
  s.words.forEach((w, i) => { cur.push(w); const punct = /[,।!.…]$|\.\.\.$/.test(w[0]); const next = s.words[i + 1]; if (cur.length >= 5 || (punct && cur.length >= 2) || (cur.length >= 3 && next && next[1] - w[2] > 0.25)) flush(); }); flush(); });
CH.forEach((c, i) => { const n = CH[i + 1]; c.end = n && n.seg === c.seg ? n.start : c.seg.end + 0.25; });
// merge orphans (single trailing word) into previous chunk
for (let i = CH.length - 1; i > 0; i--) if (CH[i].words.length === 1 && CH[i - 1].seg === CH[i].seg && CH[i - 1].words.length < 5) { CH[i - 1].words.push(...CH[i].words); CH[i - 1].end = CH[i].end; CH.splice(i, 1); }
let capKey = "";
function captions(t) {
  const c = CH.find((c) => t >= c.start - 0.08 && t < c.end);
  if (!c) { capHi.style.opacity = 0; capEn.style.opacity = t > TL.segs[0].start && t < E[6] + 0.3 ? capEn.style.opacity : 0; if (t > E[6] + 0.3) capEn.style.opacity = 0; return; }
  const key = c.start + "|" + c.words.map((w) => (t >= w[1] - 0.04 ? (t < w[2] + 0.02 ? 2 : 1) : 0)).join("");
  if (key !== capKey) { capKey = key; capHi.innerHTML = c.words.map((w) => { const st = t >= w[1] - 0.04 ? (t < w[2] + 0.02 ? "on" : "done") : "wait"; return `<span class="${st}">${w[0].replace(/\.\.\.$/, "…")}</span>`; }).join(" "); capEn.textContent = c.seg.en; }
  const a = eo(pr(t, c.start - 0.08, c.start + 0.1));
  capHi.style.opacity = 1; capHi.style.transform = `translateX(-50%) scale(${0.9 + 0.1 * back(a)})`;
  capEn.style.opacity = fade(t, c.seg.start - 0.1, c.seg.end + 0.3, 0.2);
}
function project(v) { const p = v.clone().project(cam); return [(p.x * 0.5 + 0.5) * W, (-p.y * 0.5 + 0.5) * H, p.z]; }
function place(d, v, dx = 0, dy = 0) { const [x, y] = project(v); d.style.left = x + dx + "px"; d.style.top = y + dy + "px"; return [x, y]; }

// =====================================================================================
// per-scene update
// =====================================================================================
const BG_SKY = new THREE.Color(0x050b1e), BG_SEA = new THREE.Color(0x06406b), BG_DEEP = new THREE.Color(0x042b4d), BG_SPACE = new THREE.Color(0x030713);
const fog = new THREE.FogExp2(0x06406b, 0.03); const tmpC = new THREE.Color();
function setUnder(u, density = 0.035, col = BG_SEA) { tmpC.copy(BG_SKY).lerp(col, u); scene.background = tmpC.clone(); fog.color.copy(tmpC); fog.density = density * u; scene.fog = u > 0.01 ? fog : null; }
function tubeBetween(m, a, b) { const d = b.clone().sub(a), l = d.length(); m.position.copy(a).addScaledVector(d, 0.5); m.scale.set(1, l, 1); m.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); }
function bedCommon(t, pulseOn = 1, brk = null) {
  const sp = snow.geometry.attributes.position.array, sb = snow.userData.base;
  for (let i = 0; i < sb.length / 2; i++) { const p = sb[i * 2], k = sb[i * 2 + 1]; sp[i * 3] = p[0] + Math.sin(t * 0.3 + k * 9) * 0.4; sp[i * 3 + 1] = ((p[1] - t * (0.12 + k * 0.12) + 100) % 15) - 1; }
  snow.geometry.attributes.position.needsUpdate = true;
  rays.children.forEach((m) => { m.material.opacity = 0.055 + 0.03 * Math.sin(t * 0.7 + m.userData.ph); m.position.x += 0; });
  bedPulses.forEach((m, i) => { let u = ((t * 0.045 + i / bedPulses.length) % 1 + 1) % 1; const p = cableCurve.getPointAt(u); m.position.copy(p); let vis = pulseOn; if (brk !== null) { const x = p.x; vis = x < BRK[0] ? 1 : brk; } m.visible = vis > 0.5; });
}
function camLook(pos, tgt, fov = 35) { cam.position.copy(pos); cam.fov = fov; cam.updateProjectionMatrix(); cam.lookAt(tgt); syncCam(); }
function syncCam() { scene.updateMatrixWorld(true); cam.updateMatrixWorld(true); cam.matrixWorldInverse.copy(cam.matrixWorld).invert(); }
const kf = (t, keys) => { // keys: [time, Vector3]
  if (t <= keys[0][0]) return keys[0][1].clone(); for (let i = 0; i < keys.length - 1; i++) { const [a, pa] = keys[i], [b, pb] = keys[i + 1]; if (t <= b) return pa.clone().lerp(pb, eio(pr(t, a, b))); } return keys[keys.length - 1][1].clone(); };

function sHook(t, cta_) {
  gSea.visible = true; gBed.visible = true; gFault.visible = false; gBed.position.set(0, -7, 0); cabHaloR.visible = true;
  cabM.position.set(midX, midY, cableZ(midX)); cabM.rotation.set(0, 0, 0); cabM.visible = true;
  waves(t);
  const tDive = wordAt("s1", "समंदर") - 0.25, tNo = wordAt("s1", "नहीं");
  let camP, camT;
  if (!cta_) { camP = kf(t, [[0, V(0, 2.2, 10.6)], [tDive, V(0, 2.1, 9.8)], [tDive + 1.5, V(0.6, -4.4, 9.5)], [B[1], V(0.9, -5.6, 8.6)]]); camT = kf(t, [[0, V(0, 2.03, 0)], [tDive, V(0, 2.03, 0)], [tDive + 1.5, V(0, -5.6, 0)], [B[1], V(0, -6.5, 0)]]); }
  else { const t0 = B[7], tUp = wordAt("s7", "समंदर") + 0.6; camP = kf(t, [[t0, V(1.2, -5.6, 8.5)], [tUp - 0.6, V(0.8, -5.2, 9)], [tUp + 1.3, V(0, 1.6, 11.6)], [TL.dur, V(0, 1.6, 11.0)]]); camT = kf(t, [[t0, V(0, -6.5, 0)], [tUp - 0.6, V(0, -6.3, 0)], [tUp + 1.3, V(0, 1.2, 0)], [TL.dur, V(0, 1.2, 0)]]); }
  camLook(camP, camT);
  const u = sm(pr(-cam.position.y, -0.5, 0.6)); setUnder(u, 0.03);
  hemi.intensity = lerp(1.0, 1.5, u); sun.intensity = lerp(1.6, 1.2, u); fill.intensity = 5 * u; fill.position.set(0, -3.5, 4);
  water.material.opacity = lerp(0.9, 0.45, u); stars.visible = u < 0.9;
  phone.position.set(cta_ ? 0 : -0.22, 2.55 + Math.sin(t * 1.3) * 0.06, 0); phone.rotation.set(-0.06 + Math.sin(t * 0.9) * 0.03, Math.sin(t * 0.7) * 0.22 - 0.12, 0.05);
  const pop = cta_ ? 1 : back(eo(pr(t, 0, 0.45))); phone.scale.setScalar(pop);
  screenMat.map = cta_ ? texFollow : texReel; screenMat.needsUpdate = true;
  sat.visible = !cta_; satBeam.visible = !cta_;
  if (!cta_) {
    const sp = V(1.22, 3.72, 0); sat.position.copy(sp).add(V(Math.sin(t * 0.8) * 0.05, Math.cos(t * 0.7) * 0.05, 0)); sat.rotation.set(0.5, t * 0.5, 0.3);
    const bOn = pr(t, 0.9, 1.5) * (1 - pr(t, tNo, tNo + 0.3)); tubeBetween(satBeam, sat.position, sat.position.clone().lerp(V(0.3, 3.2, 0), bOn)); satBeam.material.opacity = 0.85 * (bOn > 0 ? 1 : 0) * (0.7 + 0.3 * Math.sin(t * 30));
    const [sx, sy] = project(sat.position); satX.style.left = sx + "px"; satX.style.top = sy + "px"; const xa = pr(t, tNo, tNo + 0.18) * (1 - pr(t, tDive + 0.5, tDive + 0.8)); satX.style.opacity = xa; satX.style.transform = `translate(-50%,-50%) scale(${0.5 + 0.5 * back(pr(t, tNo, tNo + 0.25))}) rotate(-8deg)`;
    sat.scale.setScalar(0.62);
  } else satX.style.opacity = 0;
  // dive beam
  const from = V(0, 1.25, 0), to = V(0, -7 + bedY(0, 0) + 0.13, 0);
  const g = cta_ ? 1 - pr(t, wordAt("s7", "समंदर") + 1.2, wordAt("s7", "समंदर") + 1.7) : eo(pr(t, tDive, tDive + 0.8));
  const end = from.clone().lerp(to, cta_ ? 1 : g); tubeBetween(dive, from, end); tubeBetween(diveGlow, from, end);
  dive.visible = diveGlow.visible = g > 0.001; dive.material.opacity = 0.95 * (cta_ ? g : 1); diveGlow.material.opacity = (0.2 + 0.08 * Math.sin(t * 14)) * (cta_ ? g : 1);
  bedCommon(t, 1);
  if (!cta_) { show(hook1, fade(t, 0.15, tDive + 0.15, 0.25)); show(hook2, fade(t, tDive + 0.1, B[1] - 0.05, 0.25)); }
  else { const tUp = wordAt("s7", "समंदर"); show(ctaT, fade(t, B[7] + 0.15, wordAt("s7", "Cloud") - 0.1, 0.25)); const a = eo(pr(t, wordAt("s7", "follow") - 0.5, wordAt("s7", "follow") - 0.1)); cta.style.opacity = a; cta.style.transform = `translateX(-50%) scale(${0.8 + 0.2 * back(a)})`; }
}

function globeCommon(t, lat, lon, dist, tgtY = 0) {
  gGlobe.visible = true; scene.background = BG_SPACE; scene.fog = null; hemi.intensity = 1.2; sun.intensity = 1.5; fill.intensity = 0;
  const p = ll(lat, lon, dist); const up = V(0, 1, 0); const right = up.clone().cross(p).normalize(); const camUp = p.clone().cross(right).normalize();
  const tgt = camUp.clone().multiplyScalar(tgtY);
  cam.position.copy(p).add(tgt); cam.fov = 35; cam.updateProjectionMatrix(); cam.lookAt(tgt); syncCam();
  atmo.quaternion.copy(cam.quaternion);
}
function routeDraw(r, f) { r.tube.geometry.setDrawRange(0, Math.floor(r.total * f / 3) * 3); r.halo.geometry.setDrawRange(0, Math.floor(r.totalH * f / 3) * 3); }
function routePulses(t, speed = 0.5, dim = 1) { routes.forEach((r, ri) => r.pulses.forEach((s, k) => { const u = ((t * speed / r.len + k / r.pulses.length + ri * 0.13) % 1 + 1) % 1; s.position.copy(r.curve.getPointAt(u)); s.visible = r.tube.geometry.drawRange.count / r.total > u; s.material.opacity = 0.95 * (INDIA.has(ri) ? 1 : dim); })); }
function sGlobe(t, k) {
  const t0 = B[1];
  if (k === 1 || k === 2) {
    const lon = lerp(-48, 62, sm(pr(t, t0, B[3]))), lat = lerp(22, 14, sm(pr(t, t0, B[3])));
    const dist = lerp(23, 18.3, eo(pr(t, t0, t0 + 1.5)));
    globeCommon(t, lat, lon, dist, -0.2);
    routes.forEach((r, i) => routeDraw(r, eo(pr(t, t0 + 0.2 + i * 0.1, t0 + 1.6 + i * 0.1))));
    routes.forEach((r) => { r.tube.material.color.setHex(0x8ff3ff); r.halo.material.opacity = 0.28; });
    routePulses(t, 0.9);
    mumRing.visible = mumRing2.visible = mumDot.visible = false;
    const tSat = wordAt("s2", "satellite");
    gSats.forEach((s, i) => { const a = t * 0.35 + i * 1.256, inc = 0.5 + i * 0.4; const v = V(Math.cos(a) * 2.75, Math.sin(a) * Math.sin(inc) * 2.75, Math.sin(a) * Math.cos(inc) * 2.75); s.position.copy(v); s.lookAt(0, 0, 0); s.visible = k === 1; s.scale.setScalar(2.2); });
    const n99 = Math.round(99 * eo(pr(t, wordAt("s2", "निन्यानवे") - 0.1, wordAt("s2", "percent") + 0.25)));
    document.getElementById("n99").textContent = n99;
    show(st99, fade(t, wordAt("s2", "करीब") - 0.15, B[2] - 0.02, 0.25), 40, 0.15);
    show(stSat, fade(t, tSat - 0.05, wordAt("s2", "समंदर") + 0.3, 0.2));
    const n600 = Math.round(600 * eo(pr(t, wordAt("s3", "छह") - 0.1, wordAt("s3", "ज़्यादा") + 0.2)));
    document.getElementById("n600").textContent = n600;
    show(st600, fade(t, B[2] + 0.12, B[3] - 0.02, 0.22), 40, 0.15);
  } else {
    // India
    const z = eio(pr(t, B[5], B[5] + 2.4));
    globeCommon(t, lerp(12, 14.5, z), lerp(64, 75, z), lerp(19.5, 8.6, z), lerp(-0.2, 0.28, z));
    gSats.forEach((s) => (s.visible = false));
    routes.forEach((r, i) => { routeDraw(r, 1); const on = INDIA.has(i); r.tube.material.color.setHex(on ? 0xffe39a : 0x4f8aa6); r.halo.material.opacity = on ? 0.4 : 0.1; r.halo.material.color.setHex(on ? C.amber : C.cyan); });
    routePulses(t, 0.75, 0.3);
    const mp = ll(P.mum[0], P.mum[1], GR * 1.015); const tM = wordAt("s5", "Mumbai") - 0.2; const a = pr(t, tM, tM + 0.3);
    [mumRing, mumRing2].forEach((r, i) => { r.visible = a > 0; r.position.copy(mp); r.lookAt(mp.clone().multiplyScalar(2)); const u = ((t * 0.9 + i * 0.5) % 1); r.scale.setScalar(0.05 + u * 0.3); r.material.opacity = (1 - u) * 0.95 * a; });
    mumDot.visible = a > 0; mumDot.position.copy(mp); mumDot.scale.setScalar(0.28 * back(eo(a)) + 0.03 * Math.sin(t * 8));
    show(indT, fade(t, B[5] + 0.15, tM + 0.1, 0.25));
    place(mumL, mp, 0, 0); mumL.style.opacity = eo(a); mumL.style.transform = `translate(-108%,-50%) scale(${0.7 + 0.3 * back(eo(a))})`;
    const b = eo(pr(t, tM + 0.5, tM + 0.8));
    place(cheL, ll(P.che[0], P.che[1], GR * 1.01)); cheL.style.opacity = b; cheL.style.transform = `translate(18px,-50%)`;
    place(kocL, ll(P.koc[0], P.koc[1], GR * 1.01)); kocL.style.opacity = b; kocL.style.transform = `translate(-112%,-10%)`;
  }
}

function sCompare(t) {
  gCmp.visible = true; setUnder(1, 0.02, BG_DEEP); hemi.intensity = 1.6; sun.intensity = 2.4; fill.intensity = 40; fill.position.set(2, 2, 5);
  const t0 = B[3], a = eo(pr(t, t0, t0 + 0.7)), b = eo(pr(t, wordAt("s3", "बस") - 0.35, wordAt("s3", "बस") + 0.35));
  gCmp.rotation.set(0, 0, 0);
  cmpCable.position.set(lerp(-14, 0.6, a), 3.0, 0); cmpHose.position.set(lerp(-14, 0.6, b), 0.9, 0);
  cmpCable.rotation.y = cmpHose.rotation.y = -1.05; cmpCable.rotation.z = cmpHose.rotation.z = 0.0;
  const d = pr(t, t0, B[4]);
  camLook(V(lerp(-0.8, 0.4, d), 1.4, 15.5 - d * 1.0), V(-0.3, 0.9, 0), 35);
  const sp = cmpSnow.geometry.attributes.position.array, sb = cmpSnow.userData.base; for (let i = 0; i < sb.length / 2; i++) { sp[i * 3 + 1] = ((sb[i * 2][1] - t * (0.1 + sb[i * 2 + 1] * 0.1) + 109) % 18) - 9; } cmpSnow.geometry.attributes.position.needsUpdate = true;
  show(cmpT, fade(t, t0 + 0.25, B[4] - 0.02, 0.25));
  const e1 = cmpCable.localToWorld(V(0, -0.5, 0)), e2 = cmpHose.localToWorld(V(0, -0.5, 0));
  place(cmpA, e1, -40, 30); cmpA.style.opacity = eo(pr(t, t0 + 0.6, t0 + 0.9)) * (1 - pr(t, B[4] - 0.2, B[4]));
  place(cmpB, e2, -40, 30); cmpB.style.opacity = eo(pr(t, wordAt("s3", "garden") - 0.1, wordAt("s3", "garden") + 0.2)) * (1 - pr(t, B[4] - 0.2, B[4]));
}

function sCut(t) {
  gCut.visible = true; setUnder(1, 0.018, BG_DEEP); hemi.intensity = 1.5; sun.intensity = 2.6; fill.intensity = 50; fill.position.set(3, 1, 6);
  const t0 = B[4];
  cut.rotation.set(0.0, -0.98, -0.42); cut.position.set(-0.9, 3.95, 0);
  const d = pr(t, t0, B[5]); camLook(V(0.2 - d * 0.5, 1.2, 19 - d * 1.2), V(0, 0.9, 0), 35);
  const times = [t0 + 0.25, t0 + 0.75, t0 + 1.25, t0 + 1.75];
  LAY.forEach((L, i) => { const p = eio(pr(t, times[i], times[i] + 0.7)); const end = lerp(FIB_END + 0.02 * (4 - i), L.end, p); L.g.position.x = BACK; L.g.scale.x = end - BACK; });
  const tLight = wordAt("s4", "light") - 0.5;
  fibres.forEach((f, i) => { f.fg.scale.x = FIB_END - BACK; const tip = V(FIB_END, f.y, f.z); f.tip.position.copy(tip); const on = pr(t, t0 + 2.3, t0 + 2.7); f.tip.material.opacity = on * (0.6 + 0.4 * Math.sin(t * 9 + i)); f.tip.scale.setScalar(0.35 + 0.5 * pr(t, tLight, tLight + 0.4));
    f.pulses.forEach((s, k) => { const u = ((t * 0.9 + k / 3 + i * 0.17) % 1); s.position.set(lerp(3.4, FIB_END + 0.1, u), f.y, f.z); s.material.opacity = pr(t, tLight, tLight + 0.3) * Math.sin(u * 3.14); }); });
  const sp = cutSnow.geometry.attributes.position.array, sb = cutSnow.userData.base; for (let i = 0; i < sb.length / 2; i++) { sp[i * 3 + 1] = ((sb[i * 2][1] - t * (0.1 + sb[i * 2 + 1] * 0.1) + 110) % 20) - 10; } cutSnow.geometry.attributes.position.needsUpdate = true;
  show(cutT, fade(t, t0 + 0.2, B[5] - 0.02, 0.25));
  const anchors = [V(-1.2, 1.0, 0), V(0.6, 0.84, 0), V(1.75, 0.6, 0), V(2.9, 0.42, 0), V(4.3, 0.2, 0)];
  const lt = [times[0] + 0.5, times[1] + 0.5, times[2] + 0.5, times[3] + 0.5, wordAt("s4", "glass") - 0.15];
  cutL.forEach((d, i) => { const a = eo(pr(t, lt[i], lt[i] + 0.3)) * (1 - pr(t, B[5] - 0.2, B[5])); const [x, y] = project(cut.localToWorld(anchors[i].clone())); const lx = 56, ly = 742 + i * 94; d.style.left = lx + "px"; d.style.top = ly + "px"; d.style.opacity = a; d.style.transform = `translateX(${(1 - a) * -30}px)`;
    const w = d.offsetWidth; cutLines[i].setAttribute("d", `M ${lx + w + 10} ${ly + 36} L ${lerp(lx + w + 10, x, 0.5)} ${ly + 36} L ${x} ${y}`); cutLines[i].style.opacity = a * 0.9; cutLines[i].style.stroke = i === 4 ? "#2fe6ff" : "#ffffff"; });
}

function sFault(t) {
  gBed.visible = true; gFault.visible = true; gBed.position.set(0, 0, 0); setUnder(1, 0.02); hemi.intensity = 1.7; sun.intensity = 1.4; fill.intensity = 12; fill.position.set(0, 3, 6);
  const t0 = B[6], tBrk = wordAt("s6", "टूटती") + 0.05, tFix = wordAt("s6", "फिर") - 0.1, tJoin = wordAt("s6", "जोड़ती");
  const d = pr(t, t0, B[7]); const pan = eio(pr(t, t0 + 0.25, t0 + 1.5)); camLook(V(lerp(-1.0, 0.7, d), lerp(2.6, 1.7, pan), 11.2 - d * 0.8), V(0.3, lerp(5.6, 0.75, pan), 0), 35);
  // ship drifts +x, anchor drops and drags
  anchor.scale.setScalar(1.45); const drop = eio(pr(t, t0 + 0.2, t0 + 1.7)), drag = eio(pr(t, t0 + 1.7, tBrk + 0.5));
  const ax = lerp(-3.2, 0.3, pr(t, t0 + 0.2, tBrk)) + drag * 0.0 + pr(t, tBrk, tBrk + 1.2) * 1.3;
  const fy = bedY(ax, 0.3) + 0.05; const ay = lerp(SURF - 1.2, fy, drop);
  const away = eio(pr(t, tFix - 0.9, tFix + 0.3));
  ship.position.x = ax + 1.2 + away * 14; ship.visible = away < 1;
  anchor.position.set(ax + away * 14, ay + away * 6, 0.3); anchor.rotation.set(0, 0.5, -0.5 * drop * (1 - away)); anchor.visible = away < 1; chain.visible = away < 1;
  tubeBetween(chain, anchor.localToWorld(V(0, 1.3, 0)), V(ship.position.x - 0.4, SURF + 0.1, 0.3));
  // break
  const bk = pr(t, tBrk, tBrk + 0.12), fix = eio(pr(t, tJoin - 0.4, tJoin + 0.3));
  const pull = eo(pr(t, tBrk - 0.5, tBrk)) * (1 - fix);
  cabM.visible = true; cabM.position.set(midX + pull * 0.3 * (bk), midY + 0.0, cableZ(midX)); cabM.rotation.set(0, 0, 0);
  const gone = bk * (1 - pr(t, tJoin - 0.2, tJoin)); cabM.scale.set(1 - gone * 0.999, 1, 1); cabM.visible = gone < 0.99; cabHaloR.visible = !(bk > 0 && fix < 1);
  const bp = V(midX, midY + 0.1, cableZ(midX));
  const sA = pr(t, tBrk, tBrk + 0.9); sparks.position.copy(bp); sparks.scale.setScalar(0.2 + sA * 1.6); sparks.material.opacity = (1 - sA) * (bk > 0 ? 1 : 0); sparks.rotation.y = t * 3;
  breakFlash.position.copy(bp); breakFlash.scale.setScalar(2 + 5 * sA); breakFlash.material.opacity = (bk > 0 ? 1 : 0) * (1 - sA) * 0.9 + (bk > 0 && fix < 0.5 ? 0.18 + 0.12 * Math.sin(t * 16) : 0);
  bedCommon(t, 1, bk > 0 ? (fix >= 1 ? 1 : 0) : 1);
  // repair ship
  const arr = eio(pr(t, tFix - 0.3, tFix + 0.9)); ship2.visible = arr > 0; ship2.position.x = lerp(-13, 0.5, arr);
  const ld = eio(pr(t, tFix + 0.5, tJoin - 0.2)) * (1 - eio(pr(t, tJoin + 0.35, tJoin + 0.9)));
  line2.visible = ld > 0.01; tubeBetween(line2, V(ship2.position.x, SURF + 0.1, 0.2), V(midX, lerp(SURF, midY + 0.25, ld), cableZ(midX)));
  joint.visible = fix > 0.3; joint.position.set(midX, midY, cableZ(midX)); joint.scale.setScalar(back(pr(t, tJoin - 0.1, tJoin + 0.25)));
  // HUD
  show(fltT, fade(t, wordAt("s6", "करीब") - 0.2, tFix - 0.15, 0.25), 40, 0.15);
  const tf = wordAt("s6", "fishing") - 0.1, ta = wordAt("s6", "anchor") - 0.25;
  show(fltA, fade(t, tf, tFix - 0.15, 0.2)); show(fltB, fade(t, ta, tFix - 0.15, 0.2));
  const [fx, fyy] = project(bp); fltX.style.left = fltOK.style.left = fx + "px"; fltX.style.top = fltOK.style.top = fyy - 150 + "px";
  const xa = pr(t, tBrk + 0.05, tBrk + 0.2) * (1 - pr(t, tJoin - 0.25, tJoin - 0.05)); fltX.style.opacity = xa * (0.75 + 0.25 * Math.sin(t * 14)); fltX.style.transform = `translate(-50%,-50%) scale(${0.6 + 0.4 * back(pr(t, tBrk + 0.05, tBrk + 0.3))})`;
  const oa = pr(t, tJoin + 0.1, tJoin + 0.3); fltOK.style.opacity = oa; fltOK.style.transform = `translate(-50%,-50%) scale(${0.6 + 0.4 * back(oa)})`;
}

const HUDS = [hook1, hook2, st99, stSat, st600, cmpT, cmpA, cmpB, cutT, ...cutL, indT, mumL, cheL, kocL, fltT, fltA, fltB, fltX, fltOK, ctaT, cta, satX];
window.render = function (t) {
  t = clamp(t, 0, TL.dur);
  const k = sceneAt(t);
  gSea.visible = gBed.visible = gGlobe.visible = gCmp.visible = gCut.visible = false;
  HUDS.forEach((d) => (d.style.opacity = 0)); cutLines.forEach((l) => (l.style.opacity = 0));
  if (k === 0) sHook(t, false); else if (k === 1 || k === 2 || k === 5) sGlobe(t, k); else if (k === 3) sCompare(t); else if (k === 4) sCut(t); else if (k === 6) sFault(t); else sHook(t, true);
  // transitions: quick bright-blue flash at scene cuts, fade in/out at ends
  let f = 0; for (let i = 1; i < 8; i++) f = Math.max(f, 1 - Math.abs(t - B[i]) / 0.2);
  flash.style.opacity = clamp(f) * 0.95;
  document.getElementById("black").style.opacity = Math.max(1 - pr(t, 0, 0.2), pr(t, TL.dur - 0.35, TL.dur));
  brand.style.opacity = k === 7 && t > wordAt("s7", "follow") - 0.5 ? 0 : 0.95;
  captions(t);
  renderer.render(scene, cam);
};

(async () => {
  await Promise.all(["800 60px Mukta", "700 60px Mukta", "600 40px Mukta", "800 60px Poppins", "700 60px Poppins", "600 40px Poppins"].flatMap((f) => [document.fonts.load(f, "समंदर abc"), document.fonts.load(f, "abc 123")]));
  await document.fonts.ready;
  texReel = phoneScreen("reel"); texFollow = phoneScreen("follow"); globe.material.map = globeTexture(); globe.material.needsUpdate = true;
  window.render(0); window.READY = true;
})();
