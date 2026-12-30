import * as K from './kit.js'
const {T, S, C, V, pi, sin, cos, abs, min, max, cl, sm, mix, seg, mat, put, group, mesh, box, cyl, ball, rod, light, place, model, piece, part, tint, actor, page, sheet, card, canvasTex, label, tex, rnd} = K
const [woodT, sandT, darkWood] = await Promise.all([tex('wood_table_001.jpg', 3, 3), tex('aerial_beach_01.jpg', 14, 14), tex('wood_table_001.jpg', 1, 1)])

// ================= cast =================
const gen = await actor('general'), suit = await actor('suit'), civ = await Promise.all(['civ1', 'civ2', 'civ3'].map(n => actor(n)))
const sol = [], prx = []; for (let i = 0; i < 6; i++) sol.push(await actor('soldier')); for (let i = 0; i < 5; i++) prx.push(await actor('soldier', {tone: 0xd0c6b4}))
const sets = {}, newSet = n => sets[n] = group(S)

// ================= office =================
const OF = newSet('office')
{ const fl = mesh(OF, new T.PlaneGeometry(9, 9), mat(0x9a8068, {map: woodT})); fl.rotation.x = -pi / 2
  box(OF, mat(0x35505c), 0, 1.6, -2.35, 9, 3.4, .1); box(OF, mat(0x2d4550), -3, 1.6, 0, .1, 3.4, 9); box(OF, mat(0x2d4550), 3, 1.6, 0, .1, 3.4, 9)
  box(OF, mat(0x6b4a33), 0, .5, -2.28, 9, 1, .05); box(OF, mat(0x4a3323), 0, 1.02, -2.26, 9, .05, .08) }
const desk = await place(OF, 'office-desk', 0, 0, 0, pi, 1.0); desk.scale.set(1.25, 1.0, 1.1); tint(desk, 0x9c8a7c)
box(OF, mat(0x5a3b28), 0, .36, .38, 1.9, .7, .03)
const chair = await place(OF, 'captains-chair', 0, 0, -.92), lampM = await place(OF, 'bankers-desk-lamp', -.68, .74, -.12, .35), cab = await place(OF, 'filing-cabinet', 1.75, 0, -1.85), safe = await place(OF, 'office-safe', -1.95, 0, -1.85, .25, 1.35)
tint(chair, 0xa8605a); tint(cab, 0x9aa5a8); tint(safe, 0xa8b5a0)
const bulb = ball(OF, mat(0xffe2ae, {emissive: 0xffc46b, emissiveIntensity: 3}), -.66, 1.07, -.05, .03); bulb.castShadow = false
// the three-colour flag of the former republic
const flagT = canvasTex(300, 200, (x, w, h) => { ['#141414', '#b5202b', '#1c7a43'].forEach((c, i) => { x.fillStyle = c; x.fillRect(i * w / 3, 0, w / 3 + 1, h) }); x.strokeStyle = '#fff'; x.lineWidth = 5; x.beginPath(); x.arc(w / 2, h / 2, 34, .75 * pi, .25 * pi + 2 * pi); x.stroke(); x.fillStyle = '#fff'; x.fillRect(w / 2 - 15, h / 2 - 8, 30, 20); x.beginPath(); x.arc(w / 2, h / 2 - 8, 13, pi, 0); x.fill() })
function flag(p, w, h, x, y, z) { const g = new T.PlaneGeometry(w, h, 24, 10); g.translate(w / 2, 0, 0); const base = g.attributes.position.array.slice(), o = mesh(p, g, mat(0xffffff, {map: flagT, side: T.DoubleSide}), x, y, z); o.wave = (t, k = 1) => { const a = g.attributes.position; for (let i = 0; i < a.count; i++) { const u = base[i * 3] / w; a.setZ(i, k * w * .09 * u * sin(u * 7 - t * 5)); a.setY(i, base[i * 3 + 1] - k * w * .05 * u * u) } a.needsUpdate = true; g.computeVertexNormals() }; return o }
cyl(OF, mat(0xcaa24a, {metalness: .6, roughness: .4}), .72, .95, -.12, .006, .42); cyl(OF, mat(0x6b4a33), .72, .75, -.12, .05, .02); const deskFlag = flag(OF, .26, .17, .72, 1.07, -.12)
// evidence board
const board = await place(OF, 'cork-board', 0, .98, -2.24, 0, 2.5); board.traverse(o => { if (o.isMesh) o.scale.set(1, 1, .35) })
const corkM = canvasTex(256, 170, (x, w, h) => { x.fillStyle = '#b98c5a'; x.fillRect(0, 0, w, h); for (let i = 0; i < 2600; i++) { x.fillStyle = `rgba(${rnd() > .5 ? '90,56,25' : '225,185,130'},.35)`; x.fillRect(rnd() * w, rnd() * h, 2, 2) } })
card(OF, corkM, 2.12, 1.36, 0, 1.73, -2.185).castShadow = false
const mapD = await (await fetch('map.json')).json(), pj = (x, y) => [(x - 69) * .82, y - 31.5], PSH = pj(71.52, 34.01), KBL = pj(69.17, 34.53), ISB = pj(73.05, 33.7), QTA = pj(66.99, 30.18), KHI = pj(67.0, 24.86), LHE = pj(74.35, 31.55)
const mapT = canvasTex(400, 400, (x, w, h) => { x.fillStyle = '#e8dcbc'; x.fillRect(0, 0, w, h); const d = (P, c) => { x.beginPath(); P.forEach(([a, b], i) => { const [u, v] = pj(a, b); x[i ? 'lineTo' : 'moveTo'](w / 2 + u * 23, h / 2 - v * 23) }); x.closePath(); x.fillStyle = c; x.fill(); x.strokeStyle = '#4c4130'; x.lineWidth = 3; x.stroke() }; d(mapD.Pakistan[0], '#9db48a'); d(mapD.Afghanistan[0], '#d8b071'); x.fillStyle = '#b5202b'; x.beginPath(); x.arc(w / 2 + PSH[0] * 23, h / 2 - PSH[1] * 23, 9, 0, 7); x.fill() })
const faceT = f => canvasTex(256, 320, (x, w, h) => { x.fillStyle = '#f4efe4'; x.fillRect(0, 0, w, h); f(x, w, h) }), genT = faceT((x, w, h) => x.drawImage(K.portrait, 12, 12, w - 24, h - 52)), whoT = faceT((x, w, h) => { x.fillStyle = '#4b5a66'; x.fillRect(12, 12, w - 24, h - 52); x.fillStyle = '#151b22'; x.beginPath(); x.arc(w / 2, 118, 48, 0, 7); x.fill(); x.beginPath(); x.ellipse(w / 2, 272, 92, 92, 0, pi, 0); x.fill(); x.fillStyle = '#f4efe4'; x.fillRect(0, h - 40, w, 40) })
const pins = [[0, 1.98, genT, .40, .50, .03], [-.72, 2.08, whoT, .28, .35, -.08], [.74, 2.12, whoT, .28, .35, .06], [-.70, 1.42, mapT, .46, .46, .05], [.02, 1.36, page({title: 'دوسیه', lines: 8}), .30, .41, -.05], [.68, 1.44, page({title: 'راپور', lines: 8, bg: '#e4e8e6'}), .32, .44, .07]].map(([x, y, m, w, h, r], i) => { const o = card(OF, m, w, h, x, y, -2.17 + i * .001); o.rotation.z = r; const p = ball(OF, mat(0xc8202a, {roughness: .3}), x, y + h * .44, -2.155, .016); return {o, p, at: V(x, y + h * .44, -2.15)} })
const threads = [[0, 1], [0, 2], [0, 3], [0, 4], [0, 5], [1, 3], [2, 5]].map(([a, b]) => { const r = rod(OF, mat(0xd01f2c, {emissive: 0x5a0508}), .005); r.a = pins[a].at; r.b = pins[b].at; return r })
const setThreads = k => threads.forEach((r, i) => { const u = cl(k * threads.length - i); r.visible = u > .01; r.visible && r.span(r.a, r.a.clone().lerp(r.b, u)) })
// things that lie on the desk only in some shots
const top = .745, onDesk = {}, D = (n, o) => (onDesk[n] = o, o)
D('case', group(OF, 0, top, .05)); const caseSheet = sheet(onDesk.case, page({title: 'دوسیه', face: K.portrait, lines: 10}), .30, .41); box(onDesk.case, mat(0xb08a55), 0, -.004, 0, .335, .006, .45)
const stampT = canvasTex(400, 200, (x, w, h) => { x.clearRect(0, 0, w, h); x.strokeStyle = x.fillStyle = '#c0161f'; x.lineWidth = 14; x.strokeRect(20, 20, w - 40, h - 40); x.font = '120px QudsBlack'; x.fillText('تورن', w / 2, 138) })
const stampMark = mesh(onDesk.case, new T.PlaneGeometry(.17, .085), mat(0xffffff, {map: stampT, transparent: true, polygonOffset: true, polygonOffsetFactor: -2}), -.05, .0035, .12); stampMark.rotation.set(-pi / 2, 0, .25); stampMark.castShadow = false
const stamper = D('stamper', group(OF)); cyl(stamper, mat(0x3b2415, {roughness: .4}), 0, .10, 0, .022, .11, .016); ball(stamper, mat(0x3b2415, {roughness: .4}), 0, .17, 0, .028); box(stamper, mat(0x6b4a33), 0, .03, 0, .18, .035, .095)
D('pile', group(OF, .36, top, -.02)); for (let i = 0; i < 7; i++) { const s = box(onDesk.pile, mat([0xb08a55, 0xc9a56b, 0x8f6d40][i % 3]), 0, .012 + i * .022, 0, .33, .018, .25); s.rotation.y = (rnd() - .5) * .3; const q = box(onDesk.pile, mat(0xf0e8d5), 0, .012 + i * .022, .004, .32, .012, .25); q.rotation.y = s.rotation.y }
D('glass', await place(OF, 'magnifying-glass', 0, top, 0, 0, 1.25)); D('phone', await place(OF, 'rotary-phone', .1, top, 0, 0, 1.15)); tint(onDesk.phone, 0x8a2a2a); const handset = part(onDesk.phone, 'handset'), hs0 = handset.position.clone()
D('radio', await place(OF, 'old-radio', 0, top, -.05, 0, .78)); const dialGlow = part(onDesk.radio, 'dial_glow').getObjectByProperty('isMesh', true); D('cash', await place(OF, 'tycoon-cash-pile', 0, top, 0, 0, .85)); D('scale', await place(OF, 'alchemy-scale', 0, top, -.05, 0, 1.25)); D('hour', await place(OF, 'hourglass', 0, top, 0, 0, 1.7))
const calT = canvasTex(400, 440, (x, w, h) => { x.fillStyle = '#f7f1e3'; x.fillRect(0, 0, w, h); x.fillStyle = '#b5202b'; x.fillRect(0, 0, w, 120); x.fillStyle = '#fff'; x.font = '78px QudsBlack'; x.fillText('سلواغه', w / 2, 86); x.fillStyle = '#1c2433'; x.font = '150px QudsBlack'; x.fillText('۱۳۹۸', w / 2, 300); x.fillStyle = '#b9ab8c'; for (let i = 0; i < 14; i++) x.fillRect(38 + (i % 7) * 48, 352 + (i / 7 | 0) * 38, 30, 20) }), calP = canvasTex(400, 440, (x, w, h) => { x.fillStyle = '#efe7d4'; x.fillRect(0, 0, w, h); x.fillStyle = '#3b5a68'; x.fillRect(0, 0, w, 120); x.fillStyle = '#b9ab8c'; for (let i = 0; i < 28; i++) x.fillRect(38 + (i % 7) * 48, 160 + (i / 7 | 0) * 60, 30, 36) })
const cal = D('cal', group(OF, 0, top, 0)); { const b = box(cal, mat(0x4a3323), 0, .13, -.035, .27, .28, .02); b.rotation.x = -.14; const f = card(cal, calT, .24, .264, 0, .14, -.018); f.rotation.x = -.14 }
const leaves = [0, 1, 2].map(i => { const g = group(cal, 0, .272, -.034 + .002 * i); const c = card(g, calP, .24, .264, 0, -.132, .001); return g })
const four = D('four', group(OF)); { const f = async (n, x, z, s) => await place(four, n, x, top, z, 0, s); tint(await f('rotary-phone', -.13, -.10, .8), 0x8a2a2a); const p1 = await piece(four, 'chess-pawn', -1, 2, 0xe9e0cc), p2 = await piece(four, 'chess-pawn', 1, 2, 0x20242b); p1.position.set(.085, top, -.10); p2.position.set(.20, top, -.10); p1.rotation.z = .16; p2.rotation.z = -.16; for (let i = 0; i < 4; i++) box(four, mat(i % 2 ? 0xb08a55 : 0x8f6d40), -.13, top + .012 + i * .02, .17, .26, .017, .19).rotation.y = i * .1; const k1 = await piece(four, 'chess-knight', -1, 2.1, 0xe9e0cc), k2 = await piece(four, 'chess-knight', 1, 2.1, 0x20242b); k1.position.set(.08, top, .18); k2.position.set(.21, top, .18); k1.rotation.y = 0; k2.rotation.y = 0 }
const duo = D('duo', group(OF)), duoA = [], duoB = []; for (let i = 0; i < 4; i++) { const a = await piece(duo, 'chess-pawn', -1, 2.2, 0xe9e0cc), b = await piece(duo, 'chess-pawn', 1, 2.2, 0x20242b); duoA.push(a); duoB.push(b) }
const kn = D('knights', group(OF)), kA = await piece(kn, 'chess-knight', -1, 3, 0xe9e0cc), kB = await piece(kn, 'chess-knight', 1, 3, 0x20242b)
const memo = D('memo', group(OF, 0, top, .02)); { const phT = canvasTex(520, 650, (x, w, h) => x.drawImage(K.photo, 0, 0, w, h)); const fr = group(memo, 0, .19, 0); fr.rotation.x = -.16; box(fr, mat(0x2a1a10, {roughness: .4}), 0, 0, 0, .32, .39, .02); card(fr, phT, .27, .3375, 0, 0, .0115); const rb = box(fr, mat(0x08080a, {roughness: .35}), .105, .15, .014, .17, .035, .004); rb.rotation.z = -.75 }
const candle = await (async () => { const g = group(memo, .235, 0, .07); cyl(g, mat(0xf3ead6, {roughness: .5}), 0, .06, 0, .02, .12); const f = ball(g, new T.MeshBasicMaterial({color: 0xffd88a}), 0, .145, 0, .009); f.scale.y = 2.1; f.castShadow = false; return f })()
function office(items = [], o = {}) { sets.office.visible = true; for (const k in onDesk) onDesk[k].visible = items.includes(k); for (const p of pins) p.o.visible = p.p.visible = true; setThreads(o.th ?? 1); chair.visible = o.chair ?? true; board.visible = true; deskFlag.wave(0, .6); part(cab, 'drawertop').position.z = .35 + (o.drawer ?? 0); handset.position.copy(hs0); handset.rotation.z = 0; bulb.visible = lampM.visible = o.lamp ?? true; desk.visible = true
  light({p: [1.6, 3.4, 2.6], at: [0, .8, -.4], c: 0xbcd0ea, i: 26, cone: .75, soft: .9, sky: 0x7d97b4, ground: 0x3a2c22, h: .75, env: .22, bg: 0x0b131b, near: 6, far: 22, lamp: [-.62, 1.0, .06], lampI: o.lamp === false ? 0 : 1.6, exp: 1.15, ...o.light}) }

// ================= map =================
const MP = newSet('map'), lights = [], pinG = group(MP)
{ const fl = mesh(MP, new T.PlaneGeometry(80, 80), mat(0x14212c, {roughness: .6})); fl.rotation.x = -pi / 2
  const ex = (P, h, c, y) => { const s = new T.Shape(P.map(([a, b]) => new T.Vector2(...pj(a, b)))), g = new T.ExtrudeGeometry(s, {depth: h, bevelEnabled: true, bevelSize: .05, bevelThickness: .05, bevelSegments: 2}); g.rotateX(-pi / 2); return mesh(MP, g, mat(c, {roughness: .8}), 0, y, 0) }
  ex(mapD.Afghanistan[0], .45, 0xc08a4a, 0); ex(mapD.Pakistan[0], .3, 0x5c7f6a, 0)
  const bt = (P, y, c) => mesh(MP, new T.TubeGeometry(new T.CatmullRomCurve3(P.map(([a, b]) => { const [x, z] = pj(a, b); return V(x, y, -z) }), true), P.length * 2, .035, 5, true), mat(c, {emissive: c, emissiveIntensity: .5})).castShadow = false; bt(mapD.Afghanistan[0], .52, 0xffd9a0); bt(mapD.Pakistan[0], .37, 0xa9e0c2)
  // Hindu Kush ridge
  for (let i = 0; i < 46; i++) { const u = i / 45, x = mix(65.2, 74, u), y = mix(34.0, 36.9, u) + (rnd() - .5) * .9, [a, b] = pj(x, y), h = .25 + rnd() * .55 * sin(pi * min(1, u + .15)); const m = mesh(MP, new T.ConeGeometry(.2 + h * .35, h, 5), mat([0xa87a45, 0x94683a, 0xe8e0d2][i % 3]), a, .5 + h / 2, -b); m.rotation.y = rnd() * 3 }
  for (const p of [PSH, ISB, QTA, KHI, LHE, pj(70.9, 32.98), pj(69.6, 27.8), pj(65.5, 27.9)]) { const m = mat(0xffc46b, {emissive: 0xffa53a, emissiveIntensity: 3}), o = ball(MP, m, p[0], .42, -p[1], .09); o.castShadow = false; lights.push({o, m, p}) } }
{ cyl(pinG, mat(0xd8dde2, {metalness: .7, roughness: .3}), 0, .5, 0, .035, 1); ball(pinG, mat(0xd01f2c, {roughness: .3, emissive: 0x6a0a10}), 0, 1.1, 0, .22); pinG.position.set(PSH[0], .35, -PSH[1]) }
const ring = mesh(MP, new T.RingGeometry(.9, 1, 48), new T.MeshBasicMaterial({color: 0xff4a3a, transparent: true, side: T.DoubleSide})); ring.rotation.x = -pi / 2; ring.castShadow = false
const links = []; for (const [a, b] of [[KBL, PSH], [PSH, ISB], [ISB, QTA], [ISB, KBL], [QTA, pj(65.7, 31.6)], [ISB, pj(70.4, 34.43)], [ISB, pj(69.2, 33.6)]]) { const A = V(a[0], .5, -a[1]), B = V(b[0], .55, -b[1]), m = A.clone().lerp(B, .5); m.y += A.distanceTo(B) * .42; const g = new T.TubeGeometry(new T.QuadraticBezierCurve3(A, m, B), 40, 0.05, 6), o = mesh(MP, g, new T.MeshBasicMaterial({color: 0xe0261a, toneMapped: false})); o.castShadow = false; links.push(o) }
function mapSet({pin = 0, link = 0, off = -1, th = 0, t = 0}) { sets.map.visible = true; pinG.visible = pin > 0; pinG.position.y = .35 + 5 * (1 - pin); const q = (t * .7) % 1; ring.visible = pin >= 1; ring.position.set(PSH[0], .42, -PSH[1]); ring.scale.setScalar(.2 + 1.3 * q); ring.material.opacity = 1 - q; links.forEach((o, i) => { const u = cl(link * links.length - i); o.visible = u > .01; o.geometry.setDrawRange(0, Math.floor(o.geometry.index.count * u / 36) * 36) }); lights.forEach((l, i) => { const on = off < 0 ? 1 : 1 - cl(off - i); l.m.emissiveIntensity = 3.2 * on; l.m.color.set(on > .5 ? 0xffc46b : 0x20252b) })
  light({p: [-7, 13, 6], at: [0, 0, 0], c: 0xffe3bd, i: 430, cone: .75, soft: .9, sky: 0x7ea0c8, ground: 0x1a2430, h: .7, env: .2, bg: 0x0a131d, near: 16, far: 44, exp: 1.1}) }

// ================= street at night =================
const ST = newSet('street')
{ const g = mesh(ST, new T.PlaneGeometry(60, 90), mat(0x4a4a4c, {map: sandT, roughness: 1})); g.rotation.x = -pi / 2; for (const s of [-1, 1]) box(ST, mat(0x5b5650), s * 3.4, .08, -8, .9, .16, 44)
  for (let i = 0; i < 4; i++) { const a = await place(ST, 'mudbrick-house', -6.6, 0, 3 - i * 6.2, pi / 2, 1.05), b = i === 2 ? await place(ST, 'apartment-building', 12.2, 0, 1 - i * 6.6, -pi / 2, .85) : await place(ST, 'mudbrick-house', 6.6, 0, 1 - i * 6.2, -pi / 2, 1.05); if (i % 2) tint(a, 0xcdb9a0); else tint(b, 0xbfae9b) }
  await place(ST, 'apartment-building', -13, 0, -25, .5, 1); await place(ST, 'apartment-building', 6, 0, -36, 0, 1.1); tint(await place(ST, 'bazaar-awning-stall', 3.75, 0, -1.2, -pi / 2, .95), 0xc9b9a2) }
const sl = await place(ST, 'street-light', -3.2, 0, -4.4, pi / 2, .62), led = part(sl, 'led'); led.material = mat(0xffe2b0, {emissive: 0xffc070, emissiveIntensity: 4}); const car = await place(ST, '1990s-hatchback', 2.55, 0, -8.2, .06); tint(car, 0x8f9aa0)
const cone = mesh(ST, new T.ConeGeometry(2.5, 5, 32, 1, true), new T.MeshBasicMaterial({color: 0xffc887, transparent: true, opacity: .07, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending}), -1.95, 2.5, -4.4); cone.castShadow = cone.receiveShadow = false
const wall = box(ST, mat(0xa98f6d, {map: sandT}), -3.5, 1.7, 2.6, .3, 3.4, 9), cctv = await place(ST, 'security-camera', -3.32, 2.55, .6, pi / 2, 1.7), camHead = part(cctv, 'head')
function street(on = 1, o = {}) { sets.street.visible = true; wall.visible = cctv.visible = !!o.wall; led.material.emissiveIntensity = 4 * on; led.material.color.set(on > .3 ? 0xffe2b0 : 0x30343a); cone.material.opacity = .075 * on
  light({p: [-1.95, 5.0, -4.4], at: [-1.7, 0, -4.35], c: 0xffc27a, i: 90 * on, cone: .72, soft: .7, sky: 0x6a8cc0, ground: 0x2a313e, h: 1.7, env: .2, bg: 0x17273f, near: 7, far: 42, lamp: [3.6, 2.0, -1.2], lampI: 2.2, exp: 1.3, ...o.light}) }

// ================= barracks yard =================
const YD = newSet('yard')
{ const g = mesh(YD, new T.PlaneGeometry(140, 140), mat(0xc9ae86, {map: sandT, roughness: 1})); g.rotation.x = -pi / 2
  for (let r = 0; r < 2; r++) { const n = 40, p = [], id = []; for (let i = 0; i <= n; i++) { const a = mix(-1.5, 1.5, i / n), R = 62 + r * 16, h = 7 + r * 8 + 5 * sin(i * 1.7 + r) + 4 * sin(i * .63 + 2 * r) + 2 * rnd(); p.push(sin(a) * R, -1, -cos(a) * R, sin(a) * (R + 9), h, -cos(a) * (R + 9)); if (i < n) { const k = i * 2; id.push(k, k + 2, k + 1, k + 1, k + 2, k + 3) } } const q = new T.BufferGeometry(); q.setAttribute('position', new T.Float32BufferAttribute(p, 3)); q.setIndex(id); const u = q.toNonIndexed(); u.computeVertexNormals(); mesh(YD, u, mat(r ? 0x8b93a6 : 0x7d6f66, {side: T.DoubleSide, flatShading: true})).castShadow = false }
  for (let i = -5; i <= 5; i++) await place(YD, 'barbed-wire-fence', i * 5, 0, -13, 0, 1.4) ; await place(YD, 'guard-tower', 7.5, 0, -16, -.5, .85) }
const pole = cyl(YD, mat(0xd5d9dc, {metalness: .5, roughness: .4}), -3.0, 2.6, -9, .05, 5.2), yFlag = flag(YD, 2.1, 1.3, -2.96, 4.45, -9)
const signT = canvasTex(640, 300, (x, w, h) => { x.fillStyle = '#23402f'; x.fillRect(0, 0, w, h); x.strokeStyle = '#d9b64a'; x.lineWidth = 10; x.strokeRect(16, 16, w - 32, h - 32); x.fillStyle = '#fff'; x.font = '84px QudsBlack'; x.fillText('۲۰۳ تندر قول اردو', w / 2, 135); x.fillStyle = '#ffd873'; x.font = '70px QudsBlack'; x.fillText('څلورمه لوا', w / 2, 235) })
const sign = group(YD, 1.05, 0, -7.8); { const c = card(sign, signT, 3, 1.4, 0, 2.5, .06); box(sign, mat(0x2a2a2a), 0, 2.5, 0, 3.1, 1.5, .08); for (const s of [-1, 1]) cyl(sign, mat(0x3a3a3a), s * 1.3, .95, 0, .05, 1.9) }
const pillar = group(YD, 0, 0, 0), drums = []; for (let i = 0; i < 8; i++) { const g = group(pillar), m = mat(i % 2 ? 0xb9b1a2 : 0xcac2b3, {roughness: .9}); cyl(g, m, 0, 0, 0, .52, .5, .52, 28); cyl(g, mat(0x8f887a), 0, .25, 0, .55, .05, .55, 28); drums.push(g) } const slab = group(pillar); box(slab, mat(0xcac2b3), 0, .2, 0, 2.6, .4, 1.6); const slabT = card(slab, canvasTex(640, 110, (x, w, h) => { x.fillStyle = '#3a4a3a'; x.fillRect(0, 0, w, h); x.fillStyle = '#fff'; x.font = '70px QudsBlack'; x.fillText('امنیتي بنسټونه', w / 2, 78) }), 2.3, .39, 0, .2, .81); const plinth = box(pillar, mat(0xa39c8d), 0, .12, 0, 1.6, .24, 1.6)
const bigCap = group(YD); { const m = mat(0x101010); const a = cyl(bigCap, m, 0, 0, 0, 1, .5, 1.15); const b = cyl(bigCap, m, 0, .4, 0, 1.45, .3, 1.35) ; const c = cyl(bigCap, m, 0, -.2, .5, 1, .06, 1) }
function yard(o = {}) { sets.yard.visible = true; sign.visible = !!o.sign; pole.visible = yFlag.visible = !!o.flag; if (o.flag) yFlag.wave(o.t || 0); pillar.visible = !!o.pillar; bigCap.visible = !!o.cap
  const dusk = {key: 'sun', p: [-7, 7, 9], at: [0, 0, -2], c: 0xffb070, i: 4.2, area: 11, sky: 0xb9c6e4, ground: 0x8a6a52, h: 1.9, env: .5, bg: 0xd8a684, near: 22, far: 95, exp: .95}, day = {key: 'sun', p: [6, 10, 7], at: [0, 0, -2], c: 0xfff0d8, i: 3.6, area: 11, sky: 0xcfe2ff, ground: 0x9c8566, h: 1.3, env: .4, bg: 0xbcd3e6, near: 25, far: 110, exp: .92}, grim = {key: 'sun', p: [-8, 6, -7], at: [0, 0, -2], c: 0x9db4dc, i: 2.6, area: 11, sky: 0x6f84a8, ground: 0x3a3634, h: .9, env: .2, bg: 0x4a5c76, near: 14, far: 85, exp: 1.25}
  light({...{dusk, day, grim}[o.tod || 'dusk'], ...o.light}) }

// ================= the giant chess table =================
const CH = newSet('chess'), brd = await place(CH, 'chess-board', 0, 0, 0, 0, 20), SQ = 1.03, BY = .02 * 20 * .98
box(CH, mat(0x3a2618, {map: darkWood}), 0, -.35, 0, 26, .7, 20); const pcs = []
for (const [n, s, c, k] of [['chess-pawn', -1, 0xe9e0cc, 28], ['chess-pawn', -1, 0xe9e0cc, 28], ['chess-pawn', -1, 0xe9e0cc, 28], ['chess-pawn', 1, 0x1d2129, 28], ['chess-pawn', 1, 0x1d2129, 28], ['chess-pawn', 1, 0x1d2129, 28], ['chess-knight', 1, 0x1d2129, 30], ['chess-rook', 1, 0x1d2129, 30], ['chess-king', 1, 0x1d2129, 29], ['chess-rook', -1, 0xe9e0cc, 30], ['chess-pawn', -1, 0xb5202b, 28], ['chess-pawn', -1, 0xe9e0cc, 28]]) pcs.push(await piece(CH, n, s, k, c))
const strings = []; for (let i = 0; i < 12; i++) strings.push(rod(CH, mat(0xf2e6c9, {emissive: 0x6a5c40}), .012)); const ctrl = [0, 1, 2].map(() => { const g = group(CH); box(g, mat(0x6b4325), 0, 0, 0, 1.5, .1, .16); box(g, mat(0x6b4325), 0, 0, 0, .16, .1, 1.1); return g })
const sq = (c, r) => [(c - 3.5) * SQ, BY, (r - 3.5) * SQ]
function setP(i, c, r, tip = 0, dir = 0, lift = 0) { const o = pcs[i]; o.visible = true; const [x, y, z] = sq(c, r), rad = .42; o.rotation.set(0, 0, 0); o.quaternion.setFromAxisAngle(V(cos(dir), 0, -sin(dir)), tip); o.position.set(x, y + lift + rad * sin(min(tip, pi / 2)) * .9, z).add(V(sin(dir), 0, cos(dir)).multiplyScalar(rad * (1 - cos(min(tip, pi / 2))))) }
const fall = (t, t0, d = .62) => pi / 2 * (t < t0 ? 0 : min(1, ((t - t0) / d) ** 2.2)) + (t > t0 + d ? .06 * abs(sin((t - t0 - d) * 14)) * Math.exp(-(t - t0 - d) * 7) : 0)
function chess(o = {}) { sets.chess.visible = true; pcs.forEach(p => p.visible = false); strings.forEach(s => s.visible = false); ctrl.forEach(s => s.visible = false)
  light({p: [-3, 11, 4.5], at: [0, 0, 0], c: 0xffdfb4, i: 480, cone: .52, soft: .75, sky: 0x5d7ba6, ground: 0x24190f, h: .55, env: .22, bg: 0x070d15, near: 13, far: 34, exp: 1.1, ...o.light}) }
function puppet(k, a, cx, cy, cz, sway = 0) { ctrl[k].visible = true; ctrl[k].position.set(cx, cy, cz); ctrl[k].rotation.set(.1 * sin(sway), .2, .14 * sin(sway * 1.3)); const e = [[-.7, 0, 0], [.7, 0, 0], [0, 0, .5], [0, 0, -.5]].map(p => ctrl[k].localToWorld(V(...p))); ctrl[k].updateMatrixWorld(true); const q = [a.world('RightHand'), a.world('LeftHand'), a.world('head_end'), a.world('Spine')]; q.forEach((p, i) => { const s = strings[k * 4 + i]; s.visible = true; s.span(p, ctrl[k].localToWorld(V(...[[-.7, 0, 0], [.7, 0, 0], [0, 0, .5], [0, 0, -.5]][i]))) }) }
// the hidden player: a dark suit behind the table, the face always outside the light
const GS = 7.4
function player(t, hand, other = [2.6, .55, -3.2], dz = -6.4) { suit.at(0, -7.4, dz, 0, GS); suit.turn('Spine02', V(1, 0, 0), .16 + .01 * sin(t)); const L = p => suit.root.worldToLocal(V(...p)); suit.reach('Right', L(hand)); suit.reach('Left', L(other)); suit.turn('Head', V(1, 0, 0), .12) }

// ================= detention cell =================
const CL = newSet('cell')
{ const w = mat(0x5f6a70, {roughness: .95}); box(CL, w, 0, -.05, 0, 6, .1, 6); box(CL, w, 0, 1.6, -2.2, 6, 3.4, .2); box(CL, w, -2.1, 1.6, 0, .2, 3.4, 6); box(CL, w, 2.1, 1.6, 0, .2, 3.4, 6)
  const m = mat(0x23282d, {metalness: .7, roughness: .4}); for (let i = 0; i < 15; i++) cyl(CL, m, -2.0 + i * .286, 1.5, .9, .024, 3); for (const y of [.35, 1.55, 2.75]) box(CL, m, 0, y, .9, 4.1, .06, .05); box(CL, mat(0x4a3a2c), .9, .42, -1.6, 2, .08, .8); box(CL, new T.MeshBasicMaterial({color: 0xaecbe8}), .2, 2.6, -2.09, .8, .5, .02).castShadow = false; for (let i = 0; i < 4; i++) cyl(CL, m, -.1 + i * .2, 2.6, -2.06, .015, .5) }

// ================= shots: start time, picture =================
const cam = (p, a, f = 38) => { C.position.set(...p); C.fov = f; C.updateProjectionMatrix(); C.lookAt(...a); C.updateMatrixWorld() }
const L3 = (a, b, u) => a.map((x, i) => mix(x, b[i], u))
// dolly: camera and aim glide between two states during the shot
const go = (u, p0, a0, p1, a1, f0 = 38, f1 = f0) => { const e = mix(u, sm(u), .55); cam(L3(p0, p1, e), L3(a0, a1, e), mix(f0, f1, e)) }
const genDesk = (t, o = {}) => { gen.at(0, 0, -.86); gen.sit(.50); gen.turn('Spine02', V(1, 0, 0), .10 + .01 * sin(t * 1.6)); gen.reach('Left', V(.16, .80, .60)); gen.reach('Right', V(o.rx ?? -.17, o.ry ?? .80, o.rz ?? .60)); gen.turn('Head', V(1, 0, 0), o.nod ?? .06); gen.turn('Head', V(0, 1, 0), o.yaw ?? .06 * sin(t * .6)) }
let dark = 0
const box0 = box(YD, mat(0x7a5c3e), -.15, .19, -.12, .62, .38, .42); box0.visible = false
const shots = [
  // له آی‌ایس‌آی سره د ملګرتیا پایله
  [0, (t, u) => { chess(); gen.at(...sq(3.5, 5), .0); gen.stand(t); gen.turn('Head', V(1, 0, 0), .05 - .12 * seg(t, 1.2, 2.6)); [[0, 1, 4], [1, 6, 4], [3, 1, 2], [4, 6, 2], [6, 0, 6], [9, 7, 6]].forEach(a => setP(...a)); player(t, [mix(-3.4, -2.2, u), mix(3.6, 2.2, sm(u)), -1.6]); go(u, [.55, 1.75, 6.6], [0, 1.95, 0], [-.35, 1.55, 5.0], [0, 2.1, 0], 46) }],
  // د نیابتي څېرو مرموزې وژنې ولې کېږي؟
  [3.36, (t, u) => { chess(); [0, 1, 2, 3].forEach(i => prx[i].at(...sq(1.65 + i * 1.25, 3.6 + (i % 2) * .7), .12 * (1.5 - i)).stand(t, i)); [[3, 0, 1], [4, 7, 1], [7, 3, 0]].forEach(a => setP(...a)); setP(10, 3.1, 5.6, fall(t, 5.0), 1.2); go(u, [2.4, 2.9, 9.4], [.1, 1.25, .6], [1.0, 2.1, 8.6], [.1, 1.1, 1.2], 42) }],
  // تېره شپه د پېښور ښار په فقیر آباد سیمه کې
  [7.24, (t, u) => { mapSet({pin: seg(t, 7.9, 8.5) ** 2, t}); go(u, [-1.2, 21, 13], [0, 0, .4], [PSH[0] + .3, 7.4, -PSH[1] + 7.2], [PSH[0], .9, -PSH[1] + .3], 40); label('پېښور', V(PSH[0], 2.15, -PSH[1]), seg(t, 8.3, 8.6), 74); label('فقیر آباد', V(PSH[0], 1.62, -PSH[1]), seg(t, 9.0, 9.3), 46, '#ffb54d'); label('افغانستان', V(...[pj(66, 33.6)].map(p => [p[0], .7, -p[1]])[0]), .85 * (1 - seg(t, 8.8, 9.4)), 44, '#ffe2b5') }],
  // جنرال عبدالمتین حسین خېل د داخلي اختلافاتو، بې باورۍ
  [10.45, (t, u) => { office(['pile']); genDesk(t); go(u, [.75, 1.45, 2.3], [.02, 1.10, -.7], [.30, 1.38, 1.15], [.0, 1.22, -.8], 37) }],
  // له امله وژل شوی: the lamp of an empty street goes out
  [13.75, (t, u) => { const on = t < 16.34 ? 1 : (sin(t * 47) > .2 && t < 16.75 ? .5 : 0); street(on); go(u, [.6, 1.75, 4.6], [-.7, 1.9, -6], [.1, 1.6, 2.2], [-.9, 1.9, -6], 46); dark = .35 * seg(t, 16.7, 17.3) }],
  // د پخوانیو جګړه‌مارو څېرو د برخلیک
  [17.46, (t, u) => { yard({tod: 'dusk'}); prx.forEach((a, i) => a.at(-2.0 + i * .98, 0, -1 - .5 * abs(i - 2), .1).stand(t, i)); go(u, [-2.6, 1.55, 3.1], [-1.4, 1.25, -1.5], [1.9, 1.5, 2.9], [1.0, 1.25, -1.5], 42) }],
  // سیمه‌ییزو استخباراتي لوبو
  [21.24, (t, u) => { chess(); const e = seg(t, 21.9, 23.2), x = mix(1.9, .5, e), z = mix(.2, 1.3, e), l = .9 * sin(pi * e); [[0, 1, 5], [1, 5, 6], [2, 2, 6], [4, 6, 3], [5, 1, 2]].forEach(a => setP(...a)); setP(6, x + 1.5, z + 2.6, 0, 0, l); const P = pcs[6].position; player(t, [P.x - .1, P.y + 2.6, P.z - .55], [3.4, .6, -3.6]); go(u, [2.9, 3.2, 8.2], [0, 1.7, -.6], [1.7, 2.6, 7.4], [.1, 1.6, -.4], 44) }],
  // بحثونه پارولي دي
  [23.95, (t, u) => { street(1, {light: {lamp: [2.9, 1.9, -.4], lampI: 7}}); civ[0].at(1.75, 0, -.2, .9).stand(t); civ[0].arms([.2, -1, .1, .0, .1, 1], [.2, -1, 0, .05, -1, .2]); civ[0].turn('LeftForeArm', V(1, 0, 0), .25 * sin(t * 5)); civ[1].at(2.75, 0, .35, -.5).stand(t, 1); civ[2].at(2.1, 0, -1.25, .2).stand(t, 2); civ[2].arms([.2, -1, 0, .05, -1, .2], [.25, -.8, .3, -.3, .5, .8]); civ[1].turn('Head', V(0, 1, 0), -.3 + .15 * sin(t * 3)); go(u, [.7, 1.7, 3.4], [2.15, 1.35, -.4], [1.2, 1.6, 2.9], [2.32, 1.36, -.4], 42) }],
  // دا پېښه، که څه هم بېلابېل او د پام وړ عوامل لري
  [26.36, (t, u) => { office([], {th: seg(t, 26.7, 29.6), light: {p: [.6, 2.9, .9], at: [0, 1.7, -2.2], i: 22, cone: .6}}); go(u, [-.7, 1.85, 1.35], [-.12, 1.70, -2.2], [.3, 1.75, .75], [.05, 1.70, -2.2], 46) }],
  // د هغه د تېرې مخینې، په پرځېدلي جمهوریت کې
  [30.05, (t, u) => { office([], {drawer: .42 * seg(t, 30.4, 31.6), light: {p: [.2, 3, 1.6], at: [1.7, .9, -1.8], i: 34}}); go(u, [.35, 1.65, .75], [1.6, 1.12, -1.7], [.75, 1.75, -.05], [1.72, 1.1, -1.55], 42) }],
  // د فساد د دوسیو او ظلمونو له امله، د جدي شننې وړ
  [34.5, (t, u) => { office(['case', 'pile', 'glass']); stampMark.visible = false; const e = sm((t - 35.4) / 4.4); onDesk.glass.position.set(mix(-.20, .19, e), top + .11, mix(.17, .02, e)); onDesk.glass.rotation.set(0, -.5, 0); go(u, [.12, 1.42, .72], [.05, .76, .04], [.02, 1.36, .62], [.02, .75, .04], 42) }],
  // د ۱۳۹۸ کال په سلواغې میاشت کې
  [41.24, (t, u) => { office(['cal'], {light: {p: [.7, 2.4, 1.8], at: [0, .85, 0], i: 20}}); leaves.forEach((g, i) => { const a = cl((t - 41.45 - (2 - i) * .33) / .5); g.rotation.x = -.14 - a * 2.75; g.visible = a < 1 }); go(u, [.26, 1.08, .98], [0, .84, 0], [.08, 1.0, .76], [0, .84, 0], 38) }],
  // عبدالمتین حسین خېل د ۲۰۳ تندر قول اردو
  [44.28, (t, u) => { yard({tod: 'day', sign: 1, flag: 1, t}); gen.at(-.30, 0, .2, .12).stand(t); gen.arms([.45, -.9, -.15, -.5, -.6, -.35], [.45, -.9, -.15, -.5, -.6, -.35]); sol.forEach((a, i) => a.at(-2.35 + i * .95, 0, -3.6, 0).stand(0, 0)); go(u, [1.0, 1.15, 6.8], [.0, 1.85, -2], [.4, 1.25, 5.2], [.0, 1.75, -2], 46) }],
  // د څلورمې لوا د قوماندان په توګه د دندې پر مهال
  [47.86, (t, u) => { yard({tod: 'day', sign: 1, flag: 1, t}); const x = mix(-2.6, 1.0, u); gen.at(x, 0, -.9, pi / 2).walk(t, 1.0); gen.turn('Head', V(0, 1, 0), -.35); sol.forEach((a, i) => { a.at(-2.9 + i * 1.15, 0, -2.9, 0).stand(0, 0) }); go(u, [-1.9, 1.5, 4.2], [-1.3, 1.45, -1.6], [1.4, 1.45, 3.9], [.9, 1.45, -1.6], 46) }],
  // په فساد تورن شوی و
  [51.46, (t, u) => { office(['case', 'stamper']); const d = t < 52.55 ? 1 - seg(t, 52.2, 52.55) : seg(t, 52.75, 53.3); onDesk.stamper.position.set(-.05, top + .004 + .26 * d, .17); onDesk.stamper.rotation.y = .25; stampMark.visible = t > 52.5; go(u, [.20, 1.38, .80], [.0, .80, .06], [.05, 1.28, .68], [.0, .77, .08], 42) }],
  // د دفاع وزارت د جنايي پلټنو ریاست
  [53.84, (t, u) => { office(['case']); stampMark.visible = true; genDesk(t, {nod: .12}); sol[0].at(-.66, 0, -1.5, .1).stand(t); sol[1].at(.66, 0, -1.5, -.1).stand(t, 2); const e = seg(t, 54.5, 56); onDesk.case.position.z = mix(.24, .05, e); go(u, [.25, 1.7, 3.5], [.0, 1.12, -.6], [.08, 1.6, 2.6], [.0, 1.12, -.6], 44) }],
  // د نوموړي دنده ځنډولې وه: the chair stays empty
  [58.24, (t, u) => { const f = seg(t, 59.2, 60.2); office(['case'], {light: {i: mix(26, 12, f)}}); gen.at(mix(.75, 2.35, u), 0, mix(-.8, -1.0, u), pi / 2 + .15).walk(t, .9); gen.turn('Head', V(1, 0, 0), .22); go(u, [-.5, 1.5, 2.5], [.35, 1.05, -.8], [-.35, 1.42, 1.9], [.1, .98, -.8], 42) }],
  // د تحقیقاتو لپاره یې لویې څارنوالۍ ته ور پېژندلی و
  [60.5, (t, u) => { office(['case', 'scale']); stampMark.visible = true; const e = seg(t, 61, 62.8); onDesk.scale.position.set(.02, top, -.17); onDesk.case.position.set(mix(-.9, 0, e), top, .20); label('لویه څارنوالي', [.5, .165], seg(t, 61.8, 62.2), 62); go(u, [.55, 1.45, 1.5], [0, .93, .0], [.12, 1.36, 1.2], [0, .92, .02], 42); onDesk.case.rotation.y = .5 * (1 - e) }],
  // د سیستماتیک فساد برخوال و
  [64.8, (t, u) => { office(['cash', 'case'], {light: {p: [.9, 2.6, 1.6], at: [0, .8, 0], i: 30}}); onDesk.cash.position.set(.03, top, -.12); onDesk.case.position.set(-.02, top, .22); go(u, [-.8, 1.12, 1.05], [0, .82, 0], [.45, 1.25, 1.0], [0, .80, .02], 42) }],
  // د امنیتي بنسټونو ملا یې ماته کړې وه
  [69.5, (t, u) => { yard({tod: 'grim', pillar: 1, light: {p: [-6, 8, 6], i: 3.2}}); const T0 = 72.95, d = max(0, t - T0), h = [], v = [[.5, .9], [-.7, 1.5], [.9, 2.2], [-.5, 2.8], [1.1, 3.4]]; drums.forEach((g, i) => { const y0 = .49 + i * .5; g.rotation.set(0, i, 0); if (i < 3) g.position.set(0, y0, 0); else { const [vx, vz] = v[i - 3], tt = max(0, d - (i - 3) * .03), y = max(.42, y0 - 4.9 * tt * tt), k = min(tt, .9); g.position.set(vx * k * 1.5, y, vz * k * .8); g.rotation.set(vz * k * .9, i, -vx * k * 1.6) } }); const sh = t > 72.2 ? .02 * sin(t * 60) * (d > 0 ? 0 : 1) : 0; slab.position.set(sh + d * .5, max(.35, 4.24 - 4.9 * d * d), min(d, .9) * 1.0); slab.rotation.set(min(d, .9) * .5, 0, -min(d, .8) * .8); prx[0].at(-3.4, 0, -2.2, .5).stand(t); prx[1].at(3.4, 0, -2.6, -.5).stand(t, 1); go(u, [1.1, 1.1, 10.4], [0, 2.75, 0], [-.5, 1.2, 9.2], [0, 2.35, 0], 42) }],
  // که څه هم د قانوني تعقیب دغه ډول اقدامات ... په نوم پیل شول
  [74.3, (t, u) => { office(['scale', 'pile', 'case']); stampMark.visible = true; onDesk.scale.position.set(-.1, top, -.1); onDesk.case.position.set(-.06, top, .24); const a = seg(t, 75, 77.5); civ[1].at(.25, 0, -.80, -.1); civ[1].sit(.48); civ[1].turn('Spine02', V(1, 0, 0), .2); civ[1].reach('Right', V(-.24, .80, .84 + .03 * sin(t * 3))); civ[1].reach('Left', V(.22, .80, .7)); civ[1].turn('Head', V(1, 0, 0), .28); go(u, [.7, 1.62, 2.3], [.04, 1.02, -.4], [.3, 1.5, 1.75], [.03, 1.0, -.35], 42) }],
  // خو د ولس له نظره، د دغو مفسدو څېرو
  [81.0, (t, u) => { street(1, {light: {p: [-2.5, 6, 3], at: [0, 0, -2], i: 160, cone: .8, lamp: [0, 2, 2], lampI: 3}}); [[0, -.72, -1.3, .1], [1, .0, -.6, 0], [2, .74, -1.4, -.15]].forEach(([i, x, z, r]) => { civ[i].at(x, 0, z, r).stand(t, i); civ[i].turn('Head', V(0, 0, 1), .05 * sin(t * 1.3 + i)); civ[i].turn('Head', V(0, 1, 0), .22 * sin(t * .9 + 2 * i)) }); civ[1].arms([.5, -.8, .25, -1, -.05, .5], [.5, -.8, .25, -1, .05, .5]); go(u, [-1.0, 1.65, 3.6], [0, 1.25, -1], [.6, 1.6, 2.9], [0, 1.28, -1], 44) }],
  // نه یوازې پر وخت او شفاف حساب‌کتاب و نه شو
  [84.5, (t, u) => { office(['hour', 'pile'], {light: {p: [.9, 2.3, 1.2], at: [0, .85, 0], i: 20}}); onDesk.hour.position.set(-.08, top, .08); go(u, [.34, 1.10, 1.12], [-.02, .87, 0], [.04, 1.04, .92], [-.03, .87, .02], 38) }],
  // بلکې د واک پر مهال یې ظلمونو او بې مسؤلیتۍ
  [87.72, (t, u) => { yard({tod: 'grim', cap: 0, light: {p: [2, 7, 9], at: [0, 0, -1], c: 0xffc890, i: 3.4, bg: 0x4a4650}}); const w = t * .9; [[0, -.78, -.2], [1, .0, .35], [2, .80, -.1]].forEach(([i, x, z]) => { civ[i].at(x, 0, z - .9 + u * 1.1, 0).walk(t + i * .37, .75); civ[i].turn('Spine02', V(1, 0, 0), .28); civ[i].turn('neck', V(1, 0, 0), .25) }); gen.at(0, 0, 0); gen.root.visible = false; go(u, [.8, .85, 4.9], [0, 1.12, -1], [.2, .8, 4.3], [0, 1.15, -1], 46) }],
  // عام خلک تر پوزې راوستي وو
  [91.6, (t, u) => { yard({tod: 'grim', light: {p: [3, 7, 8], at: [0, 0, -1], c: 0xffc890, i: 3.2, bg: 0x4a4650}}); civ[1].at(-.15, 0, 0, .15); civ[1].sit(.43); civ[1].arms([.35, -.7, .75, -.75, .75, .15], [.35, -.7, .75, -.45, -.1, .8]); civ[1].turn('Spine02', V(1, 0, 0), .22); civ[1].turn('neck', V(1, 0, 0), .35); box0.visible = true; civ[0].at(.62, 0, -.8, -.35).stand(t); civ[0].turn('Head', V(1, 0, 0), .3); civ[2].at(-.78, 0, -.9, .3).stand(t, 2); civ[2].turn('Head', V(1, 0, 0), .3); go(u, [.9, 1.4, 4.0], [0, .98, -.3], [.4, 1.3, 3.2], [0, 1.0, -.3], 42) }],
  // د حسین خېل وژنه د هغو نیابتي شبکو د برخلیک انځور
  [94.75, (t, u) => { chess(); setP(10, 3.6, 5.2, fall(t, 95.55), 1.35); [[0, 2.0, 3.6], [1, 5.0, 3.4], [2, 1.0, 5], [11, 6, 5.0], [3, 3.5, 2.0], [7, 5.5, 1.2]].forEach(a => setP(...a)); go(u, [2.2, 2.2, 7.6], [.35, 1.0, .9], [1.3, 1.5, 6.8], [.75, .75, 1.4], 42) }],
  // د کلونو په اوږدو کې د سیمې د استخباراتي ادارو
  [99.75, (t, u) => { chess(); [0, 1, 2].forEach(k => { const a = prx[k], w = t * 2 + k * 1.7; a.at(-1.45 + k * 1.45, BY, 1 - .7 * (k % 2), 0); a.arms([.7, .1 + .22 * sin(w), .1, .3, 1, .2], [.7, .1 - .22 * sin(w), .1, .3, 1, .2]); a.turn('Head', V(0, 0, 1), .1 * sin(w)); a.root.updateMatrixWorld(true); puppet(k, a, -1.45 + k * 1.45 + .12 * sin(w), 4.6 + .12 * cos(w), 1 - .7 * (k % 2), w) }); player(t, [-1.9, 5.6, .5], [1.9, 5.6, .5]); go(u, [0, 1.6, 7.6], [0, 1.9, 0], [.9, 2.8, 9.6], [0, 2.6, 0], 50) }],
  // د موخو لپاره کارول شوې دي
  [103.35, (t, u) => { mapSet({link: seg(t, 103.4, 105.2), t}); go(u, [2.6, 13, 9], [1.4, 0, -1.6], [.6, 11.4, 8.4], [1.2, 0, -1.7], 40) }],
  // د پاکستان د استخباراتي ادارې (آی‌ایس‌آی) د غوښتنو نه منل
  [106.0, (t, u) => { const r = t > 107 && (t % 1.1) < .55 && t < 110.1 ? 1 : 0; office(['phone'], {light: {p: [.8, 2.4, 1.3], at: [.1, .8, 0], i: 24}}); onDesk.phone.position.set(.12, top, .10); onDesk.phone.rotation.y = -.25; handset.position.y = hs0.y + r * .004 * (1 + sin(t * 90)); handset.rotation.z = r * .05 * sin(t * 80); genDesk(t, {rx: mix(-.17, -.34, seg(t, 109.8, 110.6)), rz: mix(.72, .48, seg(t, 109.8, 110.6)), nod: .1, yaw: mix(.12, -.5, seg(t, 109.7, 110.6))}); go(u, [.62, 1.18, 1.25], [.06, 1.0, -.3], [.40, 1.12, 1.02], [.03, 1.02, -.4], 44) }],
  // له تش په نوم آزادۍ جبهې سره اختلافات
  [111.12, (t, u) => { office(['duo'], {light: {p: [.6, 2.4, 1.2], at: [0, .8, 0], i: 22}}); const g = seg(t, 112.6, 113.4); duoA.forEach((o, i) => { o.position.set(-.045 - g * .07 - (i % 2) * .065, top, -.10 + i * .075); o.rotation.y = 0 }); duoB.forEach((o, i) => { o.position.set(.045 + g * .07 + (i % 2) * .065, top, -.10 + i * .075) }); go(u, [.12, 1.30, .95], [0, .77, .04], [.0, 1.20, .88], [0, .77, .04], 42) }],
  // پخواني مظالم
  [113.95, (t, u) => { office(['pile', 'case']); stampMark.visible = true; onDesk.pile.position.x = .16; onDesk.case.position.set(-.17, top, .06); onDesk.case.rotation.y = .12; go(u, [.5, 1.32, .98], [.0, .80, .04], [.3, 1.26, .92], [-.01, .80, .04], 42); }],
  // او شخصي دښمنۍ
  [115.05, (t, u) => { office(['knights'], {light: {p: [.6, 2.2, 1.2], at: [0, .8, 0], i: 20}}); const e = .012 * sin(t * 5); kA.position.set(-.115 + .03 * u, top, .05); kB.position.set(.115 - .03 * u, top, .05); go(u, [.12, 1.04, .98], [0, .81, .05], [.02, 1.0, .84], [0, .81, .05], 40) }],
  // هغه عوامل دي چې کله هم کوم پخوانی نظامي
  [116.52, (t, u) => { office(['four'], {light: {p: [.5, 2.6, 1.3], at: [0, .8, 0], i: 26}}); go(u, [.0, 1.78, .92], [.02, .74, .07], [.03, 1.62, .80], [.02, .74, .07], 42) }],
  // یا د کومې نیابتي ډلې مسؤل پکې ښکېل شي
  [119.98, (t, u) => { street(1); prx[0].at(-1.5, 0, mix(-6.6, -2.4, u), .06).walk(t, .95); prx[0].turn('Head', V(0, 1, 0), .35 * sin(t * 1.3)); go(u, [.4, 1.7, 2.5], [-1.3, 1.25, -4], [.2, 1.6, 1.7], [-1.3, 1.2, -3], 42) }],
  // له جدي خطر سره مخ کېږي: watched from the wall
  [125.6, (t, u) => { street(1, {wall: 1, light: {p: [1.5, 5.5, 3.5], at: [-2.2, 1, .2], i: 110, cone: .6}}); camHead.rotation.y = .5 * sin((t - 125.6) * .9); prx[0].at(-1.6, 0, mix(-4.2, -2.6, u), .0).walk(t, .8); go(u, [-2.55, 3.0, 4.0], [-2.35, 2.2, 0], [-2.5, 2.9, 3.5], [-2.3, 2.1, 0], 54) }],
  // د نامعلومه وسلوالو په توسط: only shadows, then the light goes out
  [128.05, (t, u) => { const on = t < 131.3 ? 1 : (sin(t * 47) > .2 && t < 131.7 ? .5 : 0); street(on, {wall: 1, light: {p: [2.6, 1.0, 4.8], at: [-3.4, 1.6, 2.2], c: 0xffc27a, i: 85 * on, cone: .62, soft: .35, h: .55}}); cctv.visible = false; const x = mix(-.2, -.75, u); prx[2].at(x, 0, 2.0, -pi / 2 - .15).walk(t, .55); prx[3].at(x + .35, 0, 3.55, -pi / 2 - .1).walk(t + .5, .55); go(u, [-1.3, 1.45, .6], [-3.4, 1.6, 2.3], [-1.55, 1.5, .9], [-3.4, 1.65, 2.4], 58); dark = .5 * seg(t, 131.6, 132.2) }],
  // رحمت الله قادري د نیول کېدو قضیه
  [132.55, (t, u) => { sets.cell.visible = true; light({p: [.8, 3.2, -1.7], at: [0, .7, .8], c: 0xbcd6f5, i: 46, cone: .9, soft: .6, sky: 0x6f8aa8, ground: 0x2a2f34, h: .8, env: .15, bg: 0x0c1218, near: 5, far: 16, lamp: [0, 2.3, 2.3], lampI: 3.5, lampC: 0xffc27a, exp: 1.2}); civ[2].at(.75, 0, -1.35, -.35); civ[2].sit(.46); civ[2].turn('Spine02', V(1, 0, 0), .42); civ[2].arms([.25, -.8, .7, -.55, -.35, .8], [.25, -.8, .7, -.55, -.35, .8]); civ[2].turn('neck', V(1, 0, 0), .55); civ[2].turn('Head', V(1, 0, 0), .25); label('رحمت الله قادري', [.5, .235], seg(t, 135.2, 135.5) * (1 - seg(t, 138.9, 139.3)), 54); go(u, [-.75, 1.45, 3.4], [.25, 1.12, -1], [.1, 1.3, 2.35], [.42, 1.02, -1.2], 44) }],
  // د پاکستان مېشتو مخالفینو په منځ کې ... فشار: the lights go out one by one
  [139.6, (t, u) => { const off = cl((t - 142.2) / 4.3) * 7; mapSet({off, t}); go(u, [2.4, 19, 10.5], [.9, 0, 1.2], [.6, 16.5, 9.6], [.9, 0, 1.3], 44) }],
  // دا لړۍ محدوده نه ده ... نورو غړو پورې هم ورسېږي
  [147.7, (t, u) => { chess(); const o = [10, 0, 1, 2, 11, 3, 4, 5]; o.forEach((p, i) => { const x = .1 + i * .95, z = 4.4 + .55 * sin(i * .8), st = 148.5 + i * .34; const a = fall(t, st, .5), d = pi / 2 - .3 * cos(i * .8); setP(p, x, z, t < st ? 0 : min(a, i < 7 ? 1.12 : 9), d) }); go(u, [-1.4, 3.0, 8.8], [-1.0, .6, 1], [2.0, 2.6, 8.4], [1.2, .6, 1], 42) }],
  // بل‌خوا د پاکستاني پوځي رژیم تر کنټرول لاندې سیمو کې
  [152.95, (t, u) => { yard({tod: 'dusk'}); prx.slice(0, 4).forEach((a, i) => a.at(-1.35 + i * 1.0, 0, -9.6 - .3 * (i % 2), .1).stand(t, i)); go(u, [-1.0, 2.4, .2], [.2, 1.7, -12], [.4, 1.8, -4.2], [.15, 1.55, -12], 46) }],
  // نیابتي نظاميانو دغسې وژل کېدل: their places in the row become empty
  [157.35, (t, u) => { yard({tod: 'dusk', light: {i: mix(3.4, 2.0, u)}}); [0, 1, 2, 3, 4].forEach(i => { if ([1, 3, 4].includes(i) && t > 158.35 + [0, 0, 0, .45, .95][i]) return; prx[i].at(-1.7 + i * .85, 0, -2.2, 0).stand(t, i) }); go(u, [.3, 1.6, 5.2], [0, 1.15, -2.2], [0, 1.5, 4.6], [0, 1.1, -2.2], 46); for (const q of [158.35, 158.8, 159.3]) dark = max(dark, .75 * cl(1 - abs(t - q) / .16)) }],
  // په اړه چوپتیا اختیارول
  [160.05, (t, u) => { const f = 1 - seg(t, 160.9, 161.5); office(['radio'], {light: {p: [.7, 2.4, 1.3], at: [0, .85, 0], i: mix(9, 20, f)}, lamp: true}); dialGlow.material.emissive.set(0xffb050); dialGlow.material.emissiveIntensity = 1.6 * f; dialGlow.material.color.setScalar(mix(.25, 1, f)); onDesk.radio.position.set(.02, top - .004, .02); go(u, [.38, 1.14, 1.35], [.03, .87, 0], [.14, 1.08, 1.12], [.03, .87, 0], 38) }],
  // د پورتنیو یادو شویو عواملو تائید کوي
  [162.66, (t, u) => { office([], {light: {p: [.6, 2.9, .9], at: [0, 1.7, -2.2], i: 24, cone: .6}}); go(u, [.05, 1.95, -.85], [0, 1.95, -2.2], [-.1, 1.78, 1.25], [0, 1.68, -2.2], 46) }],
  // ځکه د پوځي رژیم استخباراتي دستګاه
  [165.95, (t, u) => { chess(); [[0, 2, 5], [1, 5, 5], [2, 3.5, 6], [3, 1, 2], [4, 6, 2], [7, 0, 1], [8, 3.5, 1.4]].forEach(a => setP(...a)); player(t, [mix(-3, -1.55, sm(u)), mix(3.2, 1.9, sm(u)), -1.6]); go(u, [0, 1.8, 8.8], [0, 2.7, -2], [0, 2.2, 7.4], [0, 2.8, -2], 50) }],
  // د خپلو نیابتي عسکرو په توسط د خپلو شومو موخو
  [169.2, (t, u) => { chess(); prx.slice(0, 3).forEach((a, k) => { const z = mix(-.6, 1.5, u) - .7 * (k % 2); a.at(-1.4 + k * 1.4, BY, z, 0).walk(t + k * .3, .5); a.arms([.5, -.35 + .25 * sin(t * 3 + k), .5, .1, .4, .9], [.5, -.35 - .25 * sin(t * 3 + k), .5, .1, .4, .9]); a.root.updateMatrixWorld(true); puppet(k, a, -1.4 + k * 1.4, 4.4 + .1 * sin(t * 2 + k), z, t * 2 + k) }); player(t, [-1.9, 5.3, -.2], [1.9, 5.3, -.2]); go(u, [2.3, 1.6, 7.8], [0, 2.0, 0], [-.6, 1.8, 8.4], [0, 2.3, .3], 50) }],
  // هر راز اقدامات کوي
  [173.05, (t, u) => { chess(); const e = seg(t, 173.4, 175.2), z = mix(1.9, 4.6, e); [[0, 2.2, 5.9], [1, 4.8, 5.9], [11, 6.2, 4.6]].forEach(a => setP(...a)); setP(8, 3.5, z); const P = pcs[8].position; player(t, [P.x - .1, P.y + 3.0, P.z - .7], [3.3, .6, -3.4]); go(u, [-2.8, 2.7, 8.0], [0, 1.6, 0], [-1.8, 2.2, 7.6], [0, 1.5, .6], 44) }],
  // هیڅ راز انساني اصول نه مراعاتوي: the hand sweeps the board
  [176.12, (t, u) => { chess(); const e = seg(t, 176.7, 178.2), hx = mix(-3.6, 2.6, e); [[0, 1.4], [1, 2.9], [2, 4.4], [11, 5.7]].forEach(([p, c], i) => { const px = (c - 3.5) * SQ, hit = 176.7 + 1.5 * cl((px + 3.4) / 6.2); setP(p, c + .55 * seg(t, hit, hit + .5), 4.4, fall(t, hit, .45), .75) }); player(t, [hx, 1.35, .45], [3.6, .6, -3.8]); go(u, [.5, 3.3, 8.2], [0, 1.0, .4], [.2, 2.9, 7.6], [.1, .9, .6], 44) }],
  // پر نورو نیابتي ډلو د فشار راوړلو: pressed into a corner
  [178.72, (t, u) => { chess({light: {p: [3, 10, 4]}}); const e = sm(u), c = [[0, 4.2, 4.6], [1, 5.2, 5.6], [2, 4.6, 6.4], [11, 5.8, 4.2]]; c.forEach(([p, x, z]) => setP(p, mix(x - 1.2, x + .75 * (x / 5), e), mix(z - .8, z + .3, e))); [[3, 2.6, 4.2], [4, 3.2, 5.6], [5, 3.0, 3.0], [7, 4.6, 2.6]].forEach(([p, x, z]) => setP(p, mix(x - 2.6, x, e), mix(z - 1.2, z, e))); go(u, [-1.2, 4.0, 9.6], [.4, .7, .8], [.2, 3.2, 8.8], [.9, .7, 1.2], 42) }],
  // له وژنو، ربړونو او بېلابېلو تګلارو کار اخلي: the empty chair
  [184.2, (t, u) => { office(['memo'], {light: {p: [1.3, 3.0, 2.0], i: mix(17, 9, u)}}); const fl = .85 + .1 * sin(t * 11) + .05 * sin(t * 23); K.glow.intensity = 1.1 * fl; K.glow.position.set(.27, .94, .16); candle.scale.y = 2.1 * fl; go(u, [.55, 1.35, 1.95], [.05, .96, -.2], [.10, 1.13, 1.12], [.07, .93, -.05], 42); dark = .75 * seg(t, 189.3, 189.9) }]
]


window.shotStarts = shots.map(s => s[0])
window.frame = t => {
  let i = shots.length - 1; while (shots[i][0] > t + 1e-6) i--
  const a = shots[i][0], b = i + 1 < shots.length ? shots[i + 1][0] : 189.97
  for (const k in sets) sets[k].visible = false; K.hideActors(); box0.visible = false; dark = 0
  onDesk.case.position.set(0, top, .05); onDesk.case.rotation.set(0, 0, 0); onDesk.pile.position.set(.36, top, -.02); K.glow.decay = 1.6
  shots[i][1](t, cl((t - a) / (b - a)))
  return K.finish(t, dark)
}
window.frame(0); window.ready = true
