// Tech scenes for the documentary engine: desk, servers, stack, clock.
// Same shape as the others: (shot) => ({ sc, cam, update(lt, p), overlay(lt, p) }). lt = seconds into the shot, p = 0 to 1.
export function addTechScenes(SCENES, K) {
  const { THREE, W, H, ENV, F, g, RED, YELLOW, clamp, lerp, ease, easeOut, rng, vlerp, mat, tex, glowTex, shadowy, spot, mannequin, bigCounter } = K;
  const box = (w, h, d, m) => shadowy(new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m));
  const at = (o, x, y, z) => (o.position.set(x, y, z), o);

  // someone at a desk in the dark, lit by a screen that types.
  // lines: [[text, second, "red"|"yellow"?], ...]   view: "screen" (over to the monitor) or "face" (from behind the monitor)
  SCENES.desk = (s) => {
    const sc = new THREE.Scene(); sc.background = new THREE.Color(0x101a30); sc.fog = new THREE.Fog(0x101a30, 6, 18);
    const cam = new THREE.PerspectiveCamera(38, W / H, .05, 40);
    const floor = new THREE.Mesh(new THREE.PlaneGeometry(20, 20), mat(0x14171f, .5, .3)); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; sc.add(floor);
    sc.add(at(box(9, 5, .2, mat(0x34466e, .95)), 0, 2.5, -2.4));
    const wood = mat(0x4a3526, .6), dark = mat(0x0c0d10, .4, .3, { envMap: ENV, envMapIntensity: .4 });
    sc.add(at(box(2.3, .06, .95, wood), 0, .78, 0)); for (const x of [-1.05, 1.05]) sc.add(at(box(.07, .76, .85, dark), x, .38, 0));
    const live = document.createElement('canvas'); live.width = 1280; live.height = 800; const c = live.getContext('2d');
    const map = new THREE.CanvasTexture(live); map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 8;
    sc.add(at(box(1.36, .87, .04, dark), 0, 1.39, -.22), at(box(.08, .3, .06, dark), 0, .95, -.25), at(box(.42, .02, .26, dark), 0, .82, -.22));
    sc.add(at(new THREE.Mesh(new THREE.PlaneGeometry(1.29, .806), new THREE.MeshBasicMaterial({ map, toneMapped: false })), 0, 1.39, -.198));
    sc.add(at(box(.72, .025, .24, dark), 0, .825, .2));
    const mug = shadowy(new THREE.Mesh(new THREE.CylinderGeometry(.05, .045, .12, 24), mat(0xffc629, .4))); sc.add(at(mug, .82, .87, .12));
    sc.add(at(box(.3, .05, .22, mat(0x35507f, .8)), -.86, .84, .05), at(box(.27, .05, .2, mat(0xb9402f, .8)), -.85, .89, .06));
    const man = mannequin({ coat: s.coat ?? 0x33476b, pants: 0x1a1f2b, longCoat: false }); man.sit(); man.root.position.set(.42, .02, 1.02); man.root.rotation.y = Math.PI;
    man.armL.rotation.x = man.armR.rotation.x = -.75; man.elbowL.rotation.x = man.elbowR.rotation.x = -.75; man.neckP.rotation.x = .05; if (s.man !== false) sc.add(man.root);
    sc.add(at(box(.5, .06, .5, dark), .42, .42, 1.06), at(box(.46, .5, .05, dark), .42, .8, 1.36), at(box(.07, .4, .07, dark), .42, .2, 1.06));
    const glow = new THREE.PointLight(0xa9c8ff, 7, 6, 1.6); glow.position.set(0, 1.4, .3); sc.add(glow);
    spot(sc, 0xffd9a8, 60, [2.2, 3.8, 3.2], [.2, .9, .3], .6, true); sc.add(new THREE.HemisphereLight(0x8aa4e0, 0x2a2430, 2.6));
    const lines = s.lines ?? [['$ ssh server', .2]];
    const cam0 = s.cam0 ?? (s.view === 'face' ? [-1.0, 1.5, -.42] : [-.8, 1.95, 4.1]), cam1 = s.cam1 ?? (s.view === 'face' ? [-.8, 1.46, -.2] : [-.3, 1.6, 2.85]);
    const look0 = s.view === 'face' ? [.36, 1.12, .95] : [.08, 1.05, 0], look1 = s.view === 'face' ? [.38, 1.16, .95] : [-.2, 1.2, -.2];
    return { sc, cam, update(lt, p) {
      const k = ease(p); cam.position.copy(vlerp(cam0, cam1, k)); cam.lookAt(vlerp(look0, look1, k));
      c.fillStyle = '#14203c'; c.fillRect(0, 0, 1280, 800); c.fillStyle = '#2b3c66'; c.fillRect(0, 0, 1280, 62);
      ['#ff5f57', '#febc2e', '#28c840'].forEach((q, i) => { c.fillStyle = q; c.beginPath(); c.arc(40 + i * 38, 31, 11, 0, 7); c.fill(); });
      c.textBaseline = 'top'; let row = 0, last = [60, 110, 74];
      for (const [text, t, tone, size = 74] of lines) { if (lt < t) continue; const shown = text.slice(0, Math.floor((lt - t) * 34) + 1); c.font = `700 ${size}px "DejaVu Sans Mono", Menlo, Consolas, monospace`;
        c.fillStyle = tone === 'red' ? '#ff5a4d' : tone === 'yellow' ? YELLOW : '#dfe8ff'; c.fillText(shown, 60, 110 + row); last = [60 + c.measureText(shown).width + 8, 110 + row, size]; row += size * 1.4; }
      if (Math.floor(lt * 3) % 2 === 0) { c.fillStyle = '#dfe8ff'; c.fillRect(last[0], last[1], last[2] * .5, last[2]); }
      map.needsUpdate = true;
      man.elbowL.rotation.x = -.75 + .05 * Math.sin(lt * 17); man.elbowR.rotation.x = -.75 + .05 * Math.sin(lt * 21 + 1); man.neckP.rotation.y = .06 * Math.sin(lt * 1.3);
    } };
  };

  // a corridor of server racks. mode: "calm" (blue lights), "door" (a hidden red door opens at the far end),
  // "spread" (racks turn red one after the other), "heal" (red racks turn green one after the other)
  SCENES.servers = (s) => {
    const mode = s.mode ?? 'calm', L = 26, sc = new THREE.Scene(); sc.background = new THREE.Color(0x04060b); sc.fog = new THREE.Fog(0x060a14, 7, 30);
    const cam = new THREE.PerspectiveCamera(44, W / H, .05, 80), r = rng(13);
    const floorT = tex(256, 256, (c, w) => { c.fillStyle = '#1a202c'; c.fillRect(0, 0, w, w); c.strokeStyle = '#0a0d13'; c.lineWidth = 8; c.strokeRect(0, 0, w, w); c.fillStyle = '#10141d'; for (let x = 32; x < w; x += 32) for (let y = 32; y < w; y += 32) c.fillRect(x - 3, y - 3, 6, 6); });
    floorT.wrapS = floorT.wrapT = THREE.RepeatWrapping; floorT.repeat.set(4, L);
    const floor = new THREE.Mesh(new THREE.PlaneGeometry(4, L + 8), mat(0xffffff, .28, .5, { map: floorT, envMap: ENV, envMapIntensity: .35 })); floor.rotation.x = -Math.PI / 2; floor.position.z = -L / 2 + 4; floor.receiveShadow = true; sc.add(floor);
    const face = tex(256, 768, (c, w, h) => { c.fillStyle = '#1b212d'; c.fillRect(0, 0, w, h); for (let y = 10; y < h - 20; y += 40) { c.fillStyle = '#0b0e14'; c.fillRect(12, y, w - 24, 32); c.fillStyle = '#2a3344'; for (let x = 96; x < w - 30; x += 12) c.fillRect(x, y + 7, 6, 18); } });
    const bodyM = mat(0x11151d, .5, .6, { envMap: ENV, envMapIntensity: .4 }), faceM = mat(0xffffff, .5, .5, { map: face, envMap: ENV, envMapIntensity: .5 });
    const racks = [], led = new THREE.BoxGeometry(.012, .03, .05), n = Math.floor(L / 1.25);
    const leds = new THREE.InstancedMesh(led, new THREE.MeshBasicMaterial({ toneMapped: false }), n * 2 * 38); let q = 0; const M = new THREE.Matrix4(), info = [];
    for (let i = 0; i < n; i++) for (const side of [-1, 1]) { const z = 2 - i * 1.25, b = new THREE.Mesh(new THREE.BoxGeometry(.9, 2.5, 1.17), [faceM, faceM, bodyM, bodyM, bodyM, bodyM]); b.position.set(side * 1.6, 1.25, z); b.castShadow = b.receiveShadow = true; sc.add(b); racks.push(z);
      for (let k = 0; k < 38; k++) { M.makeTranslation(side * 1.145, .12 + Math.floor(k / 2) * .13, z - side * (-.44 + (k % 2) * .08)); leds.setMatrixAt(q, M); info[q++] = [i, r() * 6, 2 + r() * 9]; } }
    sc.add(leds);
    const strips = []; for (let z = 1; z > -L + 3; z -= 3.2) { const m = new THREE.MeshBasicMaterial({ color: 0xcfe0ff }), b = new THREE.Mesh(new THREE.BoxGeometry(.5, .04, 1.7), m); b.position.set(0, 2.98, z); sc.add(b); strips.push([z, m]); }
    sc.add(at(box(4.4, .1, L + 8, bodyM), 0, 3.06, -L / 2 + 4));
    const lamps = [-1, -7, -13].map((z, i) => { const l = spot(sc, 0xbcd2ff, 60, [0, 2.95, z], [0, 0, z - 1], 1.05, i === 0); return [z, l]; });
    sc.add(new THREE.HemisphereLight(0x6e8cc8, 0x0a0c12, 1.9));
    const dz = -L + 3; let door, red;
    sc.add(at(box(4.4, 3.2, .2, mat(0x1a202c, .8)), 0, 1.6, dz - .3));
    if (mode === 'door') { sc.add(at(new THREE.Mesh(new THREE.PlaneGeometry(1.3, 2.4), new THREE.MeshBasicMaterial({ color: 0xff2a1a, toneMapped: false })), 0, 1.2, dz - .18));
      door = new THREE.Group(); door.position.set(-.65, 1.2, dz - .1); door.add(at(box(1.3, 2.4, .08, mat(0x39455c, .4, .6, { envMap: ENV })), .65, 0, 0), at(box(.05, .3, .1, mat(0xffc629, .3, .8)), 1.15, 0, .06)); sc.add(door);
      red = new THREE.PointLight(0xff2a1a, 0, 16, 1.2); red.position.set(.2, 1.3, dz + .9); sc.add(red);
      const who = mannequin({ coat: 0x050505, pants: 0x050505, skin: 0x070707, hat: true }); who.root.position.set(.08, 0, dz + .12); sc.add(who.root); }
    const blue = new THREE.Color(0x58b4ff), bad = new THREE.Color(0xff2a1a), good = new THREE.Color(0x36c98f), off = new THREE.Color(0x0c1420), col = new THREE.Color();
    return { sc, cam, update(lt, p) {
      const c0 = s.cam0 ?? [mode === 'door' ? .25 : -.35, 1.55, 3.6], c1 = s.cam1 ?? [0, 1.35, mode === 'door' ? dz + 6.6 : -4]; const k = ease(p);
      cam.position.copy(vlerp(c0, c1, k)); cam.lookAt(0, 1.3, cam.position.z - 6);
      const wave = clamp((p - .08) / .6) * n; for (let i = 0; i < q; i++) { const [rack, ph, sp] = info[i], hit = rack < wave;
        const base = mode === 'spread' ? (hit ? bad : blue) : mode === 'heal' ? (hit ? good : bad) : blue; leds.setColorAt(i, Math.sin(lt * sp + ph) > -.35 ? col.copy(base) : off); }
      leds.instanceColor.needsUpdate = true;
      const front = 2 - wave * 1.25; const tone = z => mode === 'spread' ? (z > front ? 0xff5a48 : 0xcfe0ff) : mode === 'heal' ? (z > front ? 0xbfffe2 : 0xff5a48) : 0xcfe0ff;
      strips.forEach(([z, m]) => m.color.setHex(tone(z))); lamps.forEach(([z, l]) => l.color.setHex(tone(z)));
      if (door) { const o = easeOut((p - .42) / .3); door.rotation.y = -1.9 * o; red.intensity = 26 * o; }
    } };
  };

  // a tower of blocks that stands on one small block. labels: names on the blocks, bottom one first (the bottom one is red)
  SCENES.stack = (s) => {
    const sc = new THREE.Scene(); sc.background = new THREE.Color(0x0b1120); sc.fog = new THREE.Fog(0x0b1120, 12, 30);
    const cam = new THREE.PerspectiveCamera(36, W / H, .05, 60), names = s.labels ?? ['XZ', 'SSH', 'LINUX', 'SERVERS', 'WEBSITES'], cols = [0xe5392c, 0x4f7cff, 0xf3efe4, 0xffc629, 0x36c98f, 0xf3efe4];
    const floor = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), mat(0x18213a, .7)); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; sc.add(floor);
    const tower = new THREE.Group(); sc.add(tower); let y = 0; const parts = names.map((name, i) => {
      const w = i ? 1.5 + i * .28 : .62, h = i ? .74 : .42, bg = '#' + cols[i % cols.length].toString(16).padStart(6, '0'), dark = [2, 3, 5].includes(i % 6);
      const t = tex(1024, Math.round(1024 * h / w), (c, cw, ch) => { c.fillStyle = bg; c.fillRect(0, 0, cw, ch); c.fillStyle = dark ? '#10131c' : '#fff'; c.textAlign = 'center'; c.textBaseline = 'middle'; let z = ch * .62; do c.font = `${z--}px ${F.bold}`; while (c.measureText(name).width > cw * .86); c.fillText(name, cw / 2, ch * .54); });
      const side = mat(cols[i % cols.length], .55), m = shadowy(new THREE.Mesh(new THREE.BoxGeometry(w, h, i ? 1.1 : .9), [side, side, side, side, mat(0xffffff, .55, 0, { map: t, emissive: 0xffffff, emissiveMap: t, emissiveIntensity: i ? .12 : .75 }), side])); const rest = y + h / 2; y += h; m.position.y = rest; tower.add(m); return { m, i, rest, t0: s.build ? .1 + i * .28 : -9 }; });
    spot(sc, 0xfff1dc, 62, [3.4, 7, 6], [0, y / 2, 0], .55, true); const rim = new THREE.DirectionalLight(0x7f9dff, 1.6); rim.position.set(-5, 4, -3); sc.add(rim); sc.add(new THREE.HemisphereLight(0x9fb4e8, 0x141a2a, .9));
    return { sc, cam, update(lt, p) {
      parts.forEach(({ m, rest, t0 }) => { const t = Math.max(0, lt - t0); m.position.y = t0 < 0 ? rest : Math.max(rest, rest + 5 - 14 * t * t); m.visible = lt >= t0; });
      const wob = s.wobble === false ? 0 : clamp((p - .35) / .5) * .035; tower.rotation.z = wob * Math.sin(lt * 7); tower.rotation.y = lerp(-.5, -.12, ease(p));
      if (s.fall) { const f = Math.max(0, lt - s.fall); parts.forEach(({ m, i, rest }) => { if (!i) return; const h = rest, q = f * f; m.position.set(q * (1.4 + i * 1.1), Math.max(.4 + (i % 2) * .3, h - q * 5.5), 0); m.rotation.z = -Math.min(1.5, q * (1.6 + i * .35)); }); }
      const k = ease(p); cam.position.copy(vlerp(s.cam0 ?? [.2, .75, 3.6], s.cam1 ?? [0, y * .5, 11.6], k)); cam.lookAt(vlerp(s.look0 ?? [0, .1, 0], s.look1 ?? [0, y * .3, 0], k));
    } };
  };

  // a big stopwatch. from, to: seconds shown; the slice between them is red. label: small line under the number
  SCENES.clock = (s) => {
    const sc = new THREE.Scene(); sc.background = new THREE.Color(0x0b1120); const cam = new THREE.PerspectiveCamera(34, W / H, .05, 40);
    const back = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), mat(0x18213a, .9)); back.position.z = -1.2; back.receiveShadow = true; sc.add(back);
    const T0 = s.from ?? .3, T1 = s.to ?? .8, w = new THREE.Group(); w.position.y = -.28; sc.add(w); const metal = mat(0xffc629, .3, .55, { envMap: ENV, envMapIntensity: .8 });
    const dial = tex(1024, 1024, (c, z) => { c.fillStyle = '#f3efe4'; c.fillRect(0, 0, z, z); c.translate(z / 2, z / 2); for (let i = 0; i < 50; i++) { c.save(); c.rotate(i / 50 * Math.PI * 2); c.fillStyle = '#10131c'; const big = i % 5 === 0; c.fillRect(big ? -6 : -3, -490, big ? 12 : 6, big ? 62 : 34); c.restore(); }
      c.font = `78px ${F.bold}`; c.textAlign = 'center'; c.textBaseline = 'middle'; for (let i = 0; i < 10; i++) { const a = i / 10 * Math.PI * 2; c.fillText((i / 10).toFixed(1), Math.sin(a) * 350, -Math.cos(a) * 350); } });
    const rim = shadowy(new THREE.Mesh(new THREE.CylinderGeometry(1.2, 1.2, .3, 96), metal)); rim.rotation.x = Math.PI / 2; w.add(rim); w.add(at(shadowy(new THREE.Mesh(new THREE.CylinderGeometry(.13, .13, .34, 32), metal)), 0, 1.34, 0), at(box(.42, .18, .28, metal), 0, 1.55, 0));
    w.add(at(new THREE.Mesh(new THREE.CircleGeometry(1.08, 96), mat(0xffffff, .7, 0, { map: dial })), 0, 0, .155));
    const slice = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshBasicMaterial({ color: 0xe5392c, transparent: true, opacity: .85, side: THREE.DoubleSide })); slice.position.z = .165; w.add(slice);
    const hand = new THREE.Group(); hand.position.z = .2; hand.add(at(box(.045, 1.0, .03, mat(0x10131c, .4)), 0, .42, 0)); const cap = new THREE.Mesh(new THREE.CylinderGeometry(.09, .09, .06, 32), mat(0xe5392c, .4)); cap.rotation.x = Math.PI / 2; hand.add(cap); w.add(hand);
    spot(sc, 0xfff1dc, 95, [2.6, 4, 6.5], [0, 0, 0], .5, true); const rl = new THREE.DirectionalLight(0x7f9dff, 1.1); rl.position.set(-4, 2, 3); sc.add(rl); sc.add(new THREE.HemisphereLight(0x9fb4e8, 0x141a2a, .8));
    let v = 0;
    return { sc, cam, update(lt, p) { v = T1 * easeOut(clamp(p / .55)); const a = v * Math.PI * 2; hand.rotation.z = -a;
      slice.geometry.dispose(); slice.geometry = new THREE.CircleGeometry(.98, 48, Math.PI / 2 - a, Math.max(.0001, Math.max(0, a - T0 * Math.PI * 2))); slice.visible = v > T0;
      w.rotation.y = lerp(-.5, .22, ease(p)); w.rotation.x = -.08; cam.position.set(0, .15, lerp(9.2, 7.6, ease(p))); cam.lookAt(0, .05, 0); },
      overlay(lt, p) { bigCounter(v.toFixed(1) + ' s', s.label, 330, p * 9); } };
  };
}
