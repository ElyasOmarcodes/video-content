// Shared tools: renderer, lights, model loading, actors, papers, overlay.
import * as T from './lib/three.js'
import {GLTFLoader} from './lib/loaders/GLTFLoader.js'
import {dress} from './general.js'
export {T}
const H = +(new URLSearchParams(location.search).get('h') || window.OUT_H || 1280), W = H * 9 / 16
export const R = new T.WebGLRenderer({antialias: true, preserveDrawingBuffer: true}), S = new T.Scene(), C = new T.PerspectiveCamera(40, 9 / 16, .03, 260)
R.setSize(W, H); R.shadowMap.enabled = true; R.shadowMap.type = T.PCFShadowMap; R.toneMapping = T.ACESFilmicToneMapping
export const V = (...a) => new T.Vector3(...a), pi = Math.PI, {sin, cos, abs, min, max} = Math
export const cl = (x, a = 0, b = 1) => max(a, min(b, x)), sm = x => (x = cl(x), x * x * (3 - 2 * x)), mix = (a, b, t) => a + (b - a) * t
export const seg = (t, a, b) => sm((t - a) / (b - a))
let seed = 405; export const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647

// ---- materials and primitives
const tl = new T.TextureLoader()
export async function tex(n, x = 1, y = 1) { const a = await tl.loadAsync(n); a.wrapS = a.wrapT = T.RepeatWrapping; a.repeat.set(x, y); a.colorSpace = T.SRGBColorSpace; a.anisotropy = 4; return a }
export const mat = (color, o = {}) => new T.MeshStandardMaterial({color, roughness: .85, ...o})
export const put = (p, o, x = 0, y = 0, z = 0, ry = 0) => { p.add(o); o.position.set(x, y, z); o.rotation.y = ry; return o }
export const group = (p, ...a) => put(p, new T.Group(), ...a)
export function mesh(p, g, m, ...a) { const o = put(p, new T.Mesh(g, m.isMaterial ? m : mat(m)), ...a); o.castShadow = o.receiveShadow = true; return o }
export const box = (p, m, x, y, z, a, b, c) => mesh(p, new T.BoxGeometry(a, b, c), m, x, y, z)
export const cyl = (p, m, x, y, z, r, h, r2 = r, n = 20) => mesh(p, new T.CylinderGeometry(r2, r, h, n), m, x, y, z)
export const ball = (p, m, x, y, z, r) => mesh(p, new T.SphereGeometry(r, 20, 14), m, x, y, z)
export function rod(p, m, r = .01) { const o = mesh(p, new T.CylinderGeometry(r, r, 1, 7), m); o.span = (a, b) => { const d = b.clone().sub(a); o.position.lerpVectors(a, b, .5); o.scale.y = max(1e-4, d.length()); o.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); return o }; return o }

// ---- light: one shadow light at a time, one lamp glow, one soft sky
export const sun = new T.DirectionalLight(0xffffff, 1), spot = new T.SpotLight(0xffffff, 1, 0, .6, .6, 1.4), glow = new T.PointLight(0xffb35c, 0, 0, 1.6), hemi = new T.HemisphereLight(0xffffff, 0x444444, 1)
S.add(sun, sun.target, spot, spot.target, glow, hemi)
for (const l of [sun, spot]) { l.castShadow = true; l.shadow.mapSize.set(1536, 1536); l.shadow.normalBias = .02; l.shadow.bias = -.0003 }
const sky = await tex('sky.jpg'); sky.mapping = T.EquirectangularReflectionMapping
S.environment = new T.PMREMGenerator(R).fromEquirectangular(sky).texture
const flat = new T.Color(), fog = new T.Fog(0, 1, 100)
export function light({key = 'spot', p = [2, 4, 3], at = [0, 0, 0], c = 0xffffff, i = 60, cone = .6, soft = .6, area = 8, sky: hs = 0x8fa4c0, ground = 0x2a2420, h = .6, env = .25, bg = 0x0a1018, near = 8, far = 60, lamp = [0, 0, 0], lampI = 0, lampC = 0xffb35c, exp = 1}) {
  spot.visible = key === 'spot'; sun.visible = key === 'sun'
  const l = key === 'spot' ? spot : sun; l.position.set(...p); l.target.position.set(...at); l.color.set(c); l.intensity = i
  if (l === spot) { spot.angle = cone; spot.penumbra = soft; const s = spot.shadow.camera; s.near = .1; s.far = 60 }
  else { const s = sun.shadow.camera; if (s.right !== area) { Object.assign(s, {left: -area, right: area, top: area, bottom: -area, near: .1, far: 90}); s.updateProjectionMatrix() } }
  hemi.color.set(hs); hemi.groundColor.set(ground); hemi.intensity = h; S.environmentIntensity = env
  if (bg === 'sky') { S.background = sky; fog.color.set(0xd8c7b4); S.backgroundIntensity = .8 } else { S.background = flat.set(bg); fog.color.set(bg) }
  fog.near = near; fog.far = far; S.fog = fog; glow.position.set(...lamp); glow.intensity = lampI; glow.color.set(lampC); R.toneMappingExposure = exp
}

// ---- models
const buf = {}
export async function raw(n) { buf[n] ??= fetch('m/' + n + '.glb').then(r => r.arrayBuffer()); const g = (await new GLTFLoader().parseAsync((await buf[n]).slice(0), '')); return g }
const lib = {}
export async function model(n) {
  if (!lib[n]) { const s = (await raw(n)).scene; s.traverse(o => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; o.material.normalMap && o.material.normalScale.set(.7, .7); o.material.side = T.FrontSide } }); lib[n] = s }
  return lib[n].clone(true)
}
export const place = async (p, n, x = 0, y = 0, z = 0, ry = 0, s = 1) => { const o = await model(n); o.scale.setScalar(s); return put(p, o, x, y, z, ry) }
export const part = (o, name) => { let r; o.traverse(q => { if (q.name.includes(name)) r ??= q }); return r }
export function tint(o, color, k = 1) { o.traverse(q => { if (q.isMesh) { q.material = q.material.clone(); q.material.color.set(color); if (k === 0) q.material.map = null } }); return o }
// the chess files hold a white and a black piece side by side: keep one of them, centred on its base
export async function piece(p, n, side, scale, color) {
  const src = await model(n), g = new T.Group(); src.updateMatrixWorld(true)
  src.traverse(q => { if (!q.isMesh) return
    const ge = q.geometry, P = ge.attributes.position, I = ge.index, id = []
    for (let i = 0; i < I.count; i += 3) { const a = I.getX(i), b = I.getX(i + 1), c = I.getX(i + 2); if ((P.getX(a) + P.getX(b) + P.getX(c)) * side > 0) id.push(a, b, c) }
    const k = ge.clone(); k.setIndex(id); let lo = 9, hi = -9, l2 = 9, h2 = -9; for (const i of id) { const x = P.getX(i), z = P.getZ(i); lo = min(lo, x); hi = max(hi, x); l2 = min(l2, z); h2 = max(h2, z) }
    k.translate(-(lo + hi) / 2, 0, -(l2 + h2) / 2); const m = q.material.clone(); if (color !== undefined) { m.map = null; m.color.set(color); m.roughness = .38; m.roughnessMap = m.metalnessMap = null; m.metalness = 0 }
    const o = new T.Mesh(k, m); o.castShadow = o.receiveShadow = true; g.add(o) })
  g.scale.setScalar(scale); const h = new T.Group(); h.add(g); p.add(h); return h
}

// ---- actors
const Q = () => new T.Quaternion(), all = [], shared = {}
export async function actor(n, opt = {}) {
  const g = await raw(n), body = g.scene, root = new T.Group(), bones = {}, rest = {}; let first
  body.traverse(o => { if (o.isMesh && !o.isSkinnedMesh) o.visible = false
    if (o.isSkinnedMesh) { o.castShadow = o.receiveShadow = true; o.frustumCulled = false; const key = n + (opt.tone ?? ''); if (!shared[key]) { shared[key] = o.material; o.material.metalness = 0; o.material.side = T.FrontSide; o.material.shadowSide = T.DoubleSide; if (opt.tone !== undefined) o.material.color.set(opt.tone) } o.material = shared[key] } })
  if (n === 'general') dress(body)
  body.traverse(o => { if (o.isBone) { bones[o.name] = o; rest[o.name] = o.quaternion.clone() } })
  if (n.startsWith('civ')) { // long tunic, waistcoat hem and a wool hat
    const col = {civ1: 0xb9ab8c, civ2: 0x6f7f86, civ3: 0x8a7358}[n], cloth = mat(col, {side: T.DoubleSide}), pr = []
    for (let i = 0; i <= 8; i++) pr.push(new T.Vector2(.168 + .036 * i / 8 + .006 * sin(i * 2), 1.02 - .52 * i / 8))
    const sk = new T.Mesh(new T.LatheGeometry(pr, 30), cloth); sk.scale.z = .82; sk.position.z = -.005
    const wool = mat({civ1: 0xb0926c, civ2: 0xd4cab4, civ3: 0x9a8f86}[n], {roughness: 1}), hat = new T.Group(), roll = new T.Mesh(new T.TorusGeometry(.088, .021, 10, 30), wool), top = new T.Mesh(new T.CylinderGeometry(.085, .09, .045, 28), wool)
    roll.rotation.x = pi / 2; top.position.y = .02; hat.add(roll, top); hat.position.set(0, 1.742, -.012); hat.rotation.x = -.12; hat.scale.set(1, 1, 1.18)
    for (const [b, o] of [['Hips', sk], ['Head', hat]]) { o.traverse(q => { if (q.isMesh) q.castShadow = q.receiveShadow = true }); body.add(o); o.updateMatrixWorld(true); body.updateMatrixWorld(true); bones[b].attach(o) }
  }
  const hips0 = bones.Hips.position.clone(); root.add(body); S.add(root); root.visible = false; all.push(root)
  const A = {root, bones, n, mixer: new T.AnimationMixer(body), clips: g.animations}
  const local = o => root.worldToLocal(o.getWorldPosition(V())), fresh = () => root.updateWorldMatrix(true, true)
  A.turn = (name, ax, a) => { const o = bones[name], q = o.parent.getWorldQuaternion(Q()), r = root.getWorldQuaternion(Q()); o.quaternion.premultiply(q.clone().invert().multiply(Q().setFromAxisAngle(ax.clone().normalize().applyQuaternion(r), a)).multiply(q)); o.updateWorldMatrix(false, true); return A }
  A.point = (name, child, to) => { const o = bones[name], d = local(bones[child]).sub(local(o)).normalize(), e = to.clone().normalize(), ax = d.clone().cross(e); if (ax.length() > 1e-3) A.turn(name, ax, d.angleTo(e)); return A }
  A.at = (x, y, z, ry = 0, s = 1) => { root.visible = true; root.position.set(x, y, z); root.rotation.set(0, ry, 0); root.scale.setScalar(s); for (const k in bones) bones[k].quaternion.copy(rest[k]); bones.Hips.position.copy(hips0); fresh(); return A }
  A.arms = (l, r) => { for (const [k, v] of [['Left', l], ['Right', r]]) { const s = k === 'Left' ? 1 : -1; A.point(k + 'Arm', k + 'ForeArm', V(v[0] * s, v[1], v[2])); A.point(k + 'ForeArm', k + 'Hand', V(v[3] * s, v[4], v[5])) } return A }
  A.stand = (t = 0, ph = 0) => { A.arms([.20, -1, -.02, .06, -1, .20], [.20, -1, -.02, .06, -1, .20]); A.turn('Spine02', V(1, 0, 0), .012 * sin(t * 1.7 + ph)); A.turn('Head', V(0, 1, 0), .05 * sin(t * .55 + ph)); return A }
  // reach: put a hand on a point given in the actor's own space
  A.reach = (k, p, pole = V(k === 'Left' ? .5 : -.5, -1, -.4)) => { const a = local(bones[k + 'Arm']), u = local(bones[k + 'ForeArm']).distanceTo(a), l = local(bones[k + 'Hand']).distanceTo(local(bones[k + 'ForeArm'])); const d = p.clone().sub(a), L = min(d.length(), (u + l) * .999); d.normalize(); const pr = pole.clone().addScaledVector(d, -pole.dot(d)).normalize(), x = (u * u - l * l + L * L) / (2 * L); A.point(k + 'Arm', k + 'ForeArm', d.clone().multiplyScalar(x).addScaledVector(pr, Math.sqrt(max(0, u * u - x * x)))); A.point(k + 'ForeArm', k + 'Hand', a.addScaledVector(d, L).sub(local(bones[k + 'ForeArm']))); return A }
  A.sit = (h = .47) => { bones.Hips.position.y += (h + .06 - local(bones.Hips).y) / (local(bones.Hips).y / bones.Hips.position.y || 1); fresh(); for (const k of ['Left', 'Right']) { const s = k === 'Left' ? 1 : -1; A.point(k + 'UpLeg', k + 'Leg', V(.16 * s, -.06, 1)); A.point(k + 'Leg', k + 'Foot', V(.03 * s, -1, .05)) } return A }
  A.walk = (t, speed = 1) => { const c = A.clips.find(q => q.name === 'walk'); if (!A.act) { A.act = A.mixer.clipAction(c); A.act.play() } A.act.enabled = true; const p = bones.Hips.position.clone(); A.mixer.setTime((t * speed) % c.duration); bones.Hips.position.x = p.x; bones.Hips.position.z = p.z; fresh(); return A }
  A.world = n => bones[n].getWorldPosition(V())
  A.at(0, 0, 0); root.visible = false; return A
}
export const hideActors = () => all.forEach(a => a.visible = false)

// ---- text on paper and on the picture
for (const [f, u] of [['Quds', 'quds_bold.ttf'], ['QudsBlack', 'quds_black.ttf']]) document.fonts.add(await new FontFace(f, `url(${u})`).load())
export function canvasTex(w, h, f) { const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d'); x.direction = 'rtl'; x.textAlign = 'center'; f(x, w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return t }
export const image = u => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = u })
export const portrait = await image('portrait.jpg'), photo = await image('photo.jpg'), logo = await image('logo.png')
export const page = ({title = '', stamp = '', face = null, lines = 9, bg = '#f1e9d6'}) => canvasTex(512, 704, (x, w, h) => {
  x.fillStyle = bg; x.fillRect(0, 0, w, h); x.strokeStyle = '#b9ab8c'; x.lineWidth = 5; x.strokeRect(14, 14, w - 28, h - 28)
  x.fillStyle = '#1c2433'; x.font = '62px QudsBlack'; if (title) x.fillText(title, w / 2, 96)
  let y = title ? 140 : 60; if (face) { x.drawImage(face, 300, y, 168, 210); x.strokeStyle = '#1c2433'; x.lineWidth = 4; x.strokeRect(300, y, 168, 210) }
  x.fillStyle = '#8b8676'; let k = 7; for (let i = 0; i < lines; i++) { k = k * 16807 % 2147483647; const q = face && i < 5, L = (q ? 220 : 420) * (.72 + .28 * (k / 2147483647)); x.fillRect((q ? 270 : 466) - L, y + 14 + i * 46, L, 11) }
  if (stamp) { x.save(); x.translate(200, 560); x.rotate(-.2); x.strokeStyle = x.fillStyle = 'rgba(178,24,30,.9)'; x.lineWidth = 9; x.strokeRect(-150, -62, 300, 116); x.font = '84px QudsBlack'; x.fillText(stamp, 0, 26); x.restore() }
})
export const sheet = (p, map, w, h, ...a) => { const o = mesh(p, new T.BoxGeometry(w, .003, h), [mat(0xe8dfc8), mat(0xe8dfc8), mat(0xffffff, {map, roughness: .95}), mat(0xe8dfc8), mat(0xe8dfc8), mat(0xe8dfc8)][0], ...a); o.material = [0, 1, 2, 3, 4, 5].map(i => i === 2 ? mat(0xffffff, {map, roughness: .95}) : mat(0xe8dfc8)); return o }
export const card = (p, map, w, h, ...a) => { const o = mesh(p, new T.PlaneGeometry(w, h), mat(0xffffff, {map, roughness: .9, side: T.DoubleSide}), ...a); return o }

const out = document.createElement('canvas'); out.width = W; out.height = H; const X = out.getContext('2d'); X.direction = 'rtl'
export const labels = []
export function label(text, at, a = 1, size = 40, color = '#fff') { labels.push({text, at, a, size, color}) }
export function finish(t, dark = 0) {
  R.render(S, C); X.globalAlpha = 1; X.drawImage(R.domElement, 0, 0); const k = W / 720
  const v = X.createRadialGradient(W / 2, H * .46, H * .30, W / 2, H * .46, H * .72); v.addColorStop(0, 'rgba(3,8,18,0)'); v.addColorStop(1, 'rgba(3,8,18,.55)'); X.fillStyle = v; X.fillRect(0, 0, W, H)
  const g = X.createLinearGradient(0, 0, 0, H * .16); g.addColorStop(0, 'rgba(3,10,24,.55)'); g.addColorStop(1, 'rgba(3,10,24,0)'); X.fillStyle = g; X.fillRect(0, 0, W, H * .16)
  if (dark > 0) { X.fillStyle = `rgba(2,5,12,${dark})`; X.fillRect(0, 0, W, H) }
  for (const l of labels) { let x, y; if (l.at.isVector3) { const q = l.at.clone().project(C); x = (q.x + 1) / 2 * W; y = (1 - q.y) / 2 * H } else { x = l.at[0] * W; y = l.at[1] * H }
    X.globalAlpha = cl(l.a); X.font = `${l.size * k}px QudsBlack`; X.textAlign = 'center'; X.lineJoin = 'round'; X.lineWidth = l.size * k * .2; X.strokeStyle = 'rgba(3,12,30,.85)'; X.strokeText(l.text, x, y); X.fillStyle = l.color; X.fillText(l.text, x, y) }
  X.globalAlpha = .96; const lw = 178 * k, lh = lw * logo.height / logo.width; X.drawImage(logo, W - lw - 30 * k, 44 * k, lw, lh)
  X.globalAlpha = .72; X.font = `${23 * k}px Quds`; X.textAlign = 'left'; X.direction = 'rtl'; X.fillStyle = '#fff'; X.fillText('انیمیشن', 32 * k, 44 * k + lh * .62); X.globalAlpha = 1
  labels.length = 0; return out.toDataURL('image/jpeg', .93).split(',')[1]
}
