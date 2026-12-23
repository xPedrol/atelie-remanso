// Tinta: pinceladas com cerda e relevo desenhadas em textura (cor + altura), aquarela que escorre no papel
// e a conta que transforma uma imagem numa lista de pinceladas.
import * as THREE from 'three';

export const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
export const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const lerp = (a, b, t) => a + (b - a) * t;
export const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255);
export function sorte(s) { return () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

export const RUIDO = /* glsl */`
float hash(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(hash(i), hash(i+vec2(1,0)), f.x), mix(hash(i+vec2(0,1)), hash(i+vec2(1,1)), f.x), f.y); }
float fbm(vec2 p){ float s = 0., a = .5; for(int i = 0; i < 4; i++){ s += a * vn(p); p = p * 2.03 + 17.1; a *= .5; } return s; }
`;
// trama do linho: altura de fios cruzados
export const LINHO = /* glsl */`
float linho(vec2 p){ vec2 w = p + .22 * vec2(vn(p * .21), vn(p * .21 + 9.)); float a = sin(w.x * 6.2831) * .5 + .5, b = sin(w.y * 6.2831) * .5 + .5; float t = step(.5, fract((floor(w.x) + floor(w.y)) * .5)); return mix(a * (.6 + .4 * b), b * (.6 + .4 * a), t) * (.75 + .5 * vn(floor(p) * vec2(.13, 1.7))); }
`;
const VS_TELA = `out vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }`;
const cam = new THREE.Camera(), plano = new THREE.PlaneGeometry(2, 2);
export class Passe {
  constructor(fs, uniforms, extra = {}) { this.m = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: VS_TELA, fragmentShader: fs, uniforms, depthTest: false, depthWrite: false, ...extra }); this.u = uniforms; this.c = new THREE.Scene(); const q = new THREE.Mesh(plano, this.m); q.frustumCulled = false; this.c.add(q); (Passe.todos ??= []).push(this); }
  roda(r, alvo) { const a = r.getRenderTarget(); r.setRenderTarget(alvo); r.render(this.c, cam); r.setRenderTarget(a); }
}

const MAX = 1500;
const VS = /* glsl */`
in vec2 iPos; in vec4 iDim; in vec4 iCor; in vec2 iMod; uniform float uAsp; out vec2 vP; out vec4 vCor; out vec4 vDim; out vec2 vMod;
void main(){ vP = position.xy; vCor = iCor; vDim = iDim; vMod = iMod; vec2 q = position.xy * iDim.xy; float c = cos(iDim.z), s = sin(iDim.z); q = mat2(c, s, -s, c) * q; q.x /= uAsp; gl_Position = vec4((iPos + q) * 2. - 1., 0., 1.); }`;
// iMod.x: 0 pincelada inteira com fim seco, 1 carimbo contínuo do mouse; iMod.y: distância percorrida
const FS = /* glsl */`precision highp float;
layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; in vec2 vP; in vec4 vCor; in vec4 vDim; in vec2 vMod; uniform float uSeco, uCorpo; ${RUIDO}
void main(){
  float s = vP.x, t = vP.y, sd = vDim.w * 37.; float ao = (vMod.y + s * vDim.x) / vDim.y;
  float fio = vn(vec2(t * 9. + sd, ao * .22 + sd)) * .55 + vn(vec2(t * 23. + sd, ao * .5)) * .45;
  float bd = 1. - smoothstep(.72, 1., abs(t) + (fio - .5) * .35), a;
  if (vMod.x > 1.5) { float d = length(vP) + (vn(normalize(vP + 1e-4) * 1.7 + sd) - .5) * .5; a = 1. - smoothstep(.72, .78, d); fio = .6 + .4 * (1. - d); }
  else if (vMod.x > .5) a = bd * (1. - smoothstep(.55, 1., abs(s))) * smoothstep(.12, .45, fio + .28);
  else { float ini = smoothstep(-1., -.86, s + (fio - .5) * .22); float fim = 1. - smoothstep(.0, .28, s - 1.02 + uSeco * (1. - fio) * 1.1); a = bd * ini * fim; }
  if (a < .01) discard;
  float h = (.28 + .72 * fio) * uCorpo * (.75 + .5 * smoothstep(.45, .85, abs(t))); if (vMod.x > 1.5) h = uCorpo * (.35 + .9 * smoothstep(.8, .55, length(vP))); if (vMod.x < .5) h *= .8 + .45 * smoothstep(.3, .9, s);
  o0 = vec4(vCor.rgb * (.93 + .13 * fio), a * vCor.a); o1 = vec4(h, 0., 0., a * vCor.a); }`;

export class Pintura {
  constructor(r, w, h, { seco = .5, corpo = 1 } = {}) {
    this.r = r; this.w = w; this.h = h; this.asp = w / h; this.alvo = Pintura.alvo(w, h);
    const g = this.g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    const at = (n, k) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(MAX * k), k); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, a); return a; };
    this.a = [at('iPos', 2), at('iDim', 4), at('iCor', 4), at('iMod', 2)];
    const m = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: VS, fragmentShader: FS, uniforms: { uAsp: { value: this.asp }, uSeco: { value: seco }, uCorpo: { value: corpo } }, transparent: true, depthTest: false, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor });
    this.c = new THREE.Scene(); this.malha = new THREE.Mesh(g, m); this.malha.frustumCulled = false; this.c.add(this.malha); this.fila = [];
  }
  static alvo(w, h) {
    const t = new THREE.WebGLRenderTarget(w, h, { count: 2, type: THREE.HalfFloatType, depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
    t.textures[1].format = THREE.RedFormat; t.textures.forEach(x => { x.colorSpace = THREE.NoColorSpace; x.anisotropy = 8; }); return t;
  }
  get cor() { return this.alvo.textures[0]; } get alt() { return this.alvo.textures[1]; }
  limpa(c, a = 1) { const p = Pintura.liso ??= chapado(); p.u.uC.value.set(...c); p.u.uA.value = a; p.roda(this.r, this.alvo); }
  /** pincelada: {x,y (0..1), l,w (frações da altura), a, s, c:[r,g,b], o, m, d} */
  poe(p) { this.fila.push(p); }
  pinta() {
    const f = this.fila; if (!f.length) return false; const [P, D, C, M] = this.a.map(x => x.array), r = this.r, v = r.getRenderTarget(), ac = r.autoClear; r.autoClear = false; r.setRenderTarget(this.alvo);
    for (let i = 0; i < f.length; i += MAX) {
      const n = Math.min(MAX, f.length - i);
      for (let k = 0; k < n; k++) { const p = f[i + k]; P[k * 2] = p.x; P[k * 2 + 1] = p.y; D[k * 4] = p.l; D[k * 4 + 1] = p.w; D[k * 4 + 2] = p.a; D[k * 4 + 3] = p.s; C[k * 4] = p.c[0]; C[k * 4 + 1] = p.c[1]; C[k * 4 + 2] = p.c[2]; C[k * 4 + 3] = p.o ?? 1; M[k * 2] = p.m || 0; M[k * 2 + 1] = p.d || 0; }
      this.a.forEach(x => { x.clearUpdateRanges(); x.addUpdateRange(0, n * x.itemSize); x.needsUpdate = true; }); this.g.instanceCount = n; r.render(this.c, cam);
    }
    r.setRenderTarget(v); r.autoClear = ac; f.length = 0; return true;
  }
}
const FS_COPIA = `precision highp float; in vec2 vUv; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; uniform sampler2D uC, uH; uniform float uA; void main(){ o0 = vec4(textureLod(uC, vUv, 0.).rgb, uA); o1 = vec4(textureLod(uH, vUv, 0.).r, 0., 0., uA); }`;
export const copia = () => new Passe(FS_COPIA, { uC: { value: null }, uH: { value: null }, uA: { value: 1 } }, { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor });
export const chapado = () => new Passe(`precision highp float; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; uniform vec3 uC; uniform float uA; void main(){ o0 = vec4(uC, uA); o1 = vec4(0.); }`, { uC: { value: new THREE.Vector3(1, 1, 1) }, uA: { value: 1 } });

// ---------------------------------------------------------------- imagem -> pinceladas
export async function imagem(url) { const i = new Image(); i.src = url; await i.decode(); return i; }
export class Ref {
  constructor(img, larg = 240) {
    const w = this.w = larg, h = this.h = Math.round(larg * img.height / img.width), c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(img, 0, 0, w, h);
    const d = g.getImageData(0, 0, w, h).data; this.a = new Float32Array(w * h); this.p = new Float32Array(w * h * 3); this.l = new Float32Array(w * h);
    for (let i = 0; i < w * h; i++) { this.a[i] = d[i * 4 + 3] / 255; for (let k = 0; k < 3; k++) this.p[i * 3 + k] = this.a[i] > .02 ? d[i * 4 + k] / 255 : 1; this.l[i] = .3 * this.p[i * 3] + .59 * this.p[i * 3 + 1] + .11 * this.p[i * 3 + 2]; }
  }
  i(x, y) { return clamp(Math.floor(x * this.w), 0, this.w - 1) + clamp(Math.floor((1 - y) * this.h), 0, this.h - 1) * this.w; }
  em(x, y) { const i = this.i(x, y) * 3; return [this.p[i], this.p[i + 1], this.p[i + 2]]; }
  media(x, y, r) { const o = [0, 0, 0]; let n = 0; for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) { const c = this.em(x + a * r / (this.w / this.h), y + b * r); o[0] += c[0]; o[1] += c[1]; o[2] += c[2]; n++; } return o.map(v => v / n); }
  detalhe(x, y, r) { const m = this.media(x, y, r); let e = 0; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const c = this.em(x + a * r / (this.w / this.h), y + b * r); e += Math.abs(c[0] - m[0]) + Math.abs(c[1] - m[1]) + Math.abs(c[2] - m[2]); } return e / 4; }
  angulo(x, y, r, livre) { const L = (a, b) => this.l[this.i(a, b)], q = this.w / this.h; const gx = L(x + r / q, y) - L(x - r / q, y), gy = L(x, y + r) - L(x, y - r); return Math.hypot(gx, gy) < .035 ? livre(x, y) : Math.atan2(gy, gx) + Math.PI / 2; }
  /** reduz a poucas cores, como quem mistura só alguns potes */
  potes(n = 14) {
    const R = sorte(3), P = this.p, N = P.length / 3; let c = Array.from({ length: n }, () => { const i = Math.floor(R() * N) * 3; return [P[i], P[i + 1], P[i + 2]]; });
    const perto = (r, g, b) => { let m = 9, k = 0; c.forEach((q, j) => { const d = (q[0] - r) ** 2 + (q[1] - g) ** 2 + (q[2] - b) ** 2; if (d < m) { m = d; k = j; } }); return k; };
    for (let it = 0; it < 7; it++) { const s = c.map(() => [0, 0, 0, 0]); for (let i = 0; i < N; i += 3) { const j = perto(P[i * 3], P[i * 3 + 1], P[i * 3 + 2]); s[j][0] += P[i * 3]; s[j][1] += P[i * 3 + 1]; s[j][2] += P[i * 3 + 2]; s[j][3]++; } c = s.map((q, j) => q[3] ? [q[0] / q[3], q[1] / q[3], q[2] / q[3]] : c[j]); }
    for (let i = 0; i < N; i++) { const q = c[perto(P[i * 3], P[i * 3 + 1], P[i * 3 + 2])]; P[i * 3] = q[0]; P[i * 3 + 1] = q[1]; P[i * 3 + 2] = q[2]; } return this;
  }
}
/** camadas de pinceladas, das largas às finas. tam em frações da altura */
export function pincelar(ref, { tam = [.13, .07, .036, .018], corte = [0, .02, .055, .1], comp = 2.4, treme = .05, cobre = 1.15, semente = 5, livre = (x, y) => .2 * Math.sin(x * 5 + y * 3), dens = 1 } = {}) {
  const R = sorte(semente), asp = ref.w / ref.h, saida = [];
  tam.forEach((w, k) => {
    const passo = w * 1.25 / dens, cam = [];
    for (let y = -passo / 2; y < 1 + passo; y += passo) for (let x = -passo; x < asp + passo; x += passo * (k ? 1.5 : 1.7)) {
      const px = clamp((x + (R() - .5) * passo * .6) / asp, 0, 1), py = clamp(y + (R() - .5) * passo * .6, 0, 1); if (ref.a[ref.i(px, py)] < .5) continue; const e = ref.detalhe(px, py, w); if (e < corte[k] * (.7 + R() * .6)) continue;
      const c = ref.media(px, py, w * .3), t = (R() - .5) * treme * 2; const L = w * comp * (e > .14 ? .62 : 1) * (.75 + R() * .5);
      cam.push({ x: px, y: py, l: L, w: w * cobre * (.8 + R() * .4) * .62, a: ref.angulo(px, py, w * .8, livre) + (R() - .5) * .35 + (R() < .5 ? Math.PI : 0), s: R(), c: c.map(v => clamp(v + t + (R() - .5) * treme * .6)), k });
    }
    for (let i = cam.length - 1; i > 0; i--) { const j = Math.floor(R() * (i + 1)); [cam[i], cam[j]] = [cam[j], cam[i]]; }
    saida.push(cam);
  });
  return saida;
}

/** traço contínuo do mouse: devolve carimbos entre dois pontos */
export class Traco {
  constructor() { this.x = null; this.d = 0; this.s = Math.random(); this.ang = 0; }
  solta() { this.x = null; this.s = Math.random(); this.d = 0; }
  ate(x, y, asp, w, faz) {
    if (this.x === null) { this.x = x; this.y = y; return; }
    const dx = (x - this.x) * asp, dy = y - this.y, L = Math.hypot(dx, dy), passo = w * .42; if (L < passo) return;
    const a = Math.atan2(dy, dx); let da = Math.atan2(Math.sin(a - this.ang), Math.cos(a - this.ang)); this.ang += da * .65; const n = Math.min(60, Math.floor(L / passo));
    for (let i = 1; i <= n; i++) { const t = i / n; this.d += L / n; faz(lerp(this.x, x, t), lerp(this.y, y, t), this.ang, this.d, this.s); } this.x = x; this.y = y;
  }
}

// ---------------------------------------------------------------- aquarela
export class Aquarela {
  constructor(r, w, h) {
    this.r = r; this.w = w; this.h = h; this.asp = w / h; const o = { type: THREE.HalfFloatType, depthBuffer: false }; this.t = [new THREE.WebGLRenderTarget(w, h, o), new THREE.WebGLRenderTarget(w, h, o)]; this.vivo = 0; this.fila = [];
    // rgb: quanto pigmento absorve de cada cor; a: água
    this.passo = new Passe(/* glsl */`precision highp float; in vec2 vUv; out vec4 o; uniform sampler2D uT, uBase; uniform vec2 uP; uniform float uCura; ${RUIDO}
      void main(){ float g = fbm(vUv / uP * .035); vec2 q = uP * (1.1 + g * 1.6); vec4 c = texture(uT, vUv); vec4 a = texture(uT, vUv + vec2(q.x, 0.)), b = texture(uT, vUv - vec2(q.x, 0.)), d = texture(uT, vUv + vec2(0., q.y)), e = texture(uT, vUv - vec2(0., q.y));
      float w = c.a; vec2 gr = vec2(a.a - b.a, d.a - e.a); vec3 r = c.rgb; r += ((a.rgb - r) * min(a.a, w) + (b.rgb - r) * min(b.a, w) + (d.rgb - r) * min(d.a, w) + (e.rgb - r) * min(e.a, w)) * .2;
      vec4 f = texture(uT, vUv + gr * uP * 2.2); r = mix(r, f.rgb, smoothstep(.02, .3, w) * .32); w += ((a.a + b.a + d.a + e.a) * .25 - w) * .22 * smoothstep(.0, .25, max(max(a.a, b.a), max(d.a, e.a))) * (.4 + g); w = max(0., w * .986 - .0009); r = mix(r, texture(uBase, vUv).rgb, uCura); o = vec4(max(r, 0.), w); }`, { uT: { value: null }, uBase: { value: null }, uCura: { value: 0 }, uP: { value: new THREE.Vector2(1 / w, 1 / h) } });
    const MX = 400, g = this.g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); this.a = [['iPos', 4], ['iCor', 4]].map(([n, k]) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(MX * k), k); g.setAttribute(n, a); return a; }); this.MX = MX;
    this.c = new THREE.Scene(); const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: { uAsp: { value: this.asp } }, transparent: true, depthTest: false, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor,
      vertexShader: `in vec4 iPos; in vec4 iCor; uniform float uAsp; out vec2 vP; out vec4 vC; out float vS; void main(){ vP = position.xy; vC = iCor; vS = iPos.w; gl_Position = vec4((iPos.xy + position.xy * iPos.z * vec2(1. / uAsp, 1.)) * 2. - 1., 0., 1.); }`,
      fragmentShader: `precision highp float; in vec2 vP; in vec4 vC; in float vS; out vec4 o; ${RUIDO} void main(){ float n = fbm(vP * 2.3 + vS * 91.); float d = length(vP) + (n - .5) * .7; float a = 1. - smoothstep(.5, .8, d); if (a < .01) discard; o = vec4(vC.rgb * (.8 + .4 * n), a * vC.a); }` })); m.frustumCulled = false; this.c.add(m); this.ativo = 0;
  }
  get tex() { return this.t[this.vivo].texture; }
  guarda() { this.base ??= new THREE.WebGLRenderTarget(this.w, this.h, { type: THREE.HalfFloatType, depthBuffer: false }); this.cp ??= new Passe('precision highp float; in vec2 vUv; out vec4 o; uniform sampler2D uT; void main(){ o = texture(uT, vUv); }', { uT: { value: null } }); this.cp.u.uT.value = this.tex; this.cp.roda(this.r, this.base); this.passo.u.uBase.value = this.base.texture; }
  solta() { this.t.forEach(t => t.dispose()); this.base?.dispose(); }
  limpa() { const r = this.r, v = r.getRenderTarget(), k = r.getClearColor(new THREE.Color()), ka = r.getClearAlpha(); r.setClearColor(0, 0); this.t.forEach(t => { r.setRenderTarget(t); r.clear(true, false, false); }); r.setRenderTarget(v); r.setClearColor(k, ka); this.ativo = 1; }
  poe(x, y, raio, cor, o) { this.fila.push([x, y, raio, Math.random(), ...cor.map(v => -Math.log(clamp(v, .04, .985))), o]); this.ativo = 260; }
  passa(n = 2) {
    if (!this.fila.length && this.ativo <= 0) return; const r = this.r, v = r.getRenderTarget(), ac = r.autoClear;
    if (this.fila.length) { const f = this.fila.splice(0, this.MX), [A, B] = this.a.map(a => a.array); f.forEach((p, i) => { A.set(p.slice(0, 4), i * 4); B.set(p.slice(4), i * 4); }); this.a.forEach(a => a.needsUpdate = true); this.g.instanceCount = f.length; r.autoClear = false; r.setRenderTarget(this.t[this.vivo]); r.render(this.c, cam); r.autoClear = ac; }
    for (let i = 0; i < n; i++) { this.passo.u.uT.value = this.t[this.vivo].texture; this.vivo ^= 1; this.passo.roda(r, this.t[this.vivo]); } this.ativo--; r.setRenderTarget(v);
  }
}

/** faixa de pincel em PNG (branco com transparência), para máscaras de texto e das turmas */
export function faixa(w, h, semente, seco = .5) {
  const R = sorte(semente), c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'), n = Math.round(h * .62); g.strokeStyle = '#fff'; g.lineCap = 'round';
  const f1 = R() * 6, f2 = R() * 6;
  for (let i = 0; i < n; i++) {
    const t = i / (n - 1), bd = Math.min(1, Math.min(t, 1 - t) * 9); const y0 = h * .07 + h * .86 * t, ini = w * (.004 + R() * .014 + (1 - bd) * .018 * R()), sorteado = R(); const fim = w * (1 - .006 - seco * (.02 + .2 * sorteado ** 2.4) - (1 - bd) * .05 * R());
    g.lineWidth = h / n * (1.3 + R() * 1.6); g.globalAlpha = .82 + R() * .18; g.beginPath(); const amp = h * .018;
    for (let x = ini; x <= fim; x += w / 60) { const y = y0 + amp * Math.sin(x / w * 5 + f1) + amp * .6 * Math.sin(x / w * 11 + f2 + t); x === ini ? g.moveTo(x, y) : g.lineTo(x, y); } g.stroke();
    if (sorteado > .8) { g.globalAlpha = .5; g.lineWidth *= .6; g.beginPath(); g.moveTo(fim + w * .01, y0); g.lineTo(fim + w * (.012 + .03 * R()), y0 + amp); g.stroke(); }
  }
  return new Promise(ok => c.toBlob(b => ok(URL.createObjectURL(b))));
}
