// Desenho: low poly com cor chapada, sombra dura em dois tons, hachura e linha de nanquim que treme de leve.
import * as THREE from 'three';
import { RUIDO, Passe, hex } from './tinta.js';
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
export const SOL = V3(.62, 1.02, .78).normalize();

export async function malhas(nome) {
  const [D, b] = await Promise.all([fetch(`modelos/${nome}.json`).then(r => r.json()), fetch(`modelos/${nome}.bin`).then(r => r.arrayBuffer())]), G = {};
  for (const [k, m] of Object.entries(D.malhas)) { const q = new Int16Array(b, m.o, m.n * 3), p = new Float32Array(m.n * 3); for (let i = 0; i < p.length; i++) p[i] = q[i] / 32767 * 8; const g = G[k] = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('cor', new THREE.BufferAttribute(new Uint8Array(b, m.c, m.n * 4), 4, true)); }
  return { D, G };
}
export const SAIDA = `layout(location=0) out vec4 o0; layout(location=1) out vec4 o1;`;
export const LUZ = /* glsl */`uniform sampler2D uSombra; uniform mat4 uLuzM; uniform vec3 uSol; uniform float uDpr;
float luzEm(vec3 w, vec3 n){ vec4 s = uLuzM * vec4(w + n * .02, 1.); vec3 q = s.xyz / s.w * .5 + .5; if(q.x < 0. || q.x > 1. || q.y < 0. || q.y > 1.) return 1.; float a = 0.; vec2 e = 2.1 / vec2(textureSize(uSombra, 0)); for(int i = 0; i < 12; i++){ float k = float(i) + .5, g = k * 2.39996; a += step(q.z - .0026, textureLod(uSombra, q.xy + vec2(cos(g), sin(g)) * sqrt(k / 12.) * e, 0.).r); } return a / 12.; }
float hachura(){ vec2 p = gl_FragCoord.xy / uDpr; float d = (p.x + p.y) * .13 + vn(p * .035) * 1.1; return smoothstep(.5, .92, abs(fract(d) - .5) * 2.) * smoothstep(.25, .6, vn(p * vec2(.05, .02) + 3.)); }
vec3 tons(vec3 base, float l, float s){ float lit = smoothstep(-.02, .16, l) * smoothstep(.22, .78, s); vec3 som = base * vec3(.76, .835, .965) * (1. - .06 * hachura()); return mix(som, base * (.955 + .05 * floor(clamp(l, 0., .99) * 3.) / 2.), lit); }
`;
const VERT_FOLHA = `float f = cor.a; float r = sin(uT * .7 + p.x * .9 + p.z * .6) * .6 + sin(uT * 1.7 + p.x * 2.3 - p.z * 1.9) * .4, b = sin(uT * 3.1 + p.x * 17. + p.y * 13. + p.z * 11.); p += f * vec3(.12 * r + .025 * b, .018 * b, .07 * r + .02 * b);`;
const TINTA = { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor };
export class Desenho {
  constructor(r, baixo) {
    // desenha maior que a tela (até o dobro) e reduz no fim: é isso que tira o serrilhado da linha
    this.r = r; this.baixo = baixo; this.cenas = []; const suave = t => { t.minFilter = t.magFilter = THREE.LinearFilter; t.colorSpace = THREE.NoColorSpace; };
    this.alvo = new THREE.WebGLRenderTarget(4, 4, { count: 2, samples: baixo ? 4 : 2 }); this.alvo.textures[1].type = THREE.HalfFloatType; this.alvo.textures.forEach(suave); this.tinta = new THREE.WebGLRenderTarget(4, 4, { depthBuffer: false }); suave(this.tinta.texture);
    this.mSombra = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide, colorWrite: false }); this.t = { value: 0 }; this.dpr = { value: 1 }; this.esc = { value: new THREE.Vector2(1, 1) };
    this.junta = new Passe(/* glsl */`precision highp float; in vec2 vUv; out vec4 o; uniform sampler2D uC, uD; uniform vec2 uPx, uEsc; uniform vec3 uNev; uniform float uT, uEsp; ${RUIDO}
      float dif(vec4 a, vec4 b){ float fa = step(.47, a.z), fb = step(.47, b.z), m = max(a.w, b.w); if(m < .001) return 0.; float dd = abs(a.w - b.w) / m; if(fa + fb > 1.5) return smoothstep(.02, .04, dd) * .16; float id = step(.0008, abs(a.z - b.z)); if(min(a.w, b.w) < .001) return fa + fb > .5 ? .55 : 1.; float n = smoothstep(.32, .5, length(a.xy - b.xy)); return max(id * (fa + fb > .5 ? .2 : 1.), max(smoothstep(.05, .08, dd) * (fa + fb > .5 ? .25 : 1.), n * .7 * (1. - max(fa, fb)))); }
      void main(){ vec2 uv = vUv * uEsc; float tq = floor(uT * 4.) * 5.7; vec2 q = uv / uPx * .02 / max(1., uEsp); vec2 u = uv + (vec2(vn(q + tq), vn(q + 40. - tq)) - .5) * uPx * uEsp * 1.3; vec4 d = texture(uD, u); float a = 0., pz = d.w > .001 ? d.w : 1e4;
      for(int i = 0; i < 8; i++){ float g = float(i) * .7854 + .39; vec4 v = texture(uD, u + vec2(cos(g), sin(g)) * uPx * uEsp); a += dif(d, v); if(v.w > .001) pz = min(pz, v.w); }
      a = smoothstep(.05, .46, a / 8.) * (.74 + .36 * vn(q * 1.7 + 9.)); a = min(a, 1.); vec4 c = texture(uC, uv); vec3 cor = c.a > .001 ? c.rgb / c.a : vec3(1.); float al = max(c.a, a), nv = pz > 9e3 ? uNev.z * step(.01, uNev.z) * .8 : uNev.z * smoothstep(uNev.x, uNev.y, pz);
      o = vec4(mix(mix(cor, vec3(.235, .305, .47), a * .9), vec3(1.), nv) * al, al); }`, { uC: { value: this.alvo.textures[0] }, uD: { value: this.alvo.textures[1] }, uPx: { value: new THREE.Vector2() }, uEsc: this.esc, uNev: { value: V3(0, 1, 0) }, uT: this.t, uEsp: { value: 1 } });
    this.reduz = new Passe(`precision highp float; in vec2 vUv; out vec4 o; uniform sampler2D uC; uniform vec2 uEsc, uPx; void main(){ vec2 u = vUv * uEsc; o = (texture(uC, u + uPx * vec2(.9, .35)) + texture(uC, u + uPx * vec2(-.35, .9)) + texture(uC, u - uPx * vec2(.9, .35)) + texture(uC, u - uPx * vec2(-.35, .9))) * .25; }`, { uC: { value: this.tinta.texture }, uEsc: this.esc, uPx: { value: new THREE.Vector2() } }, TINTA);
  }
  tam(w, h, dpr) {
    const teto = Math.sqrt((this.baixo ? 2.6e6 : 7.2e6) / (w * h)), e = Math.max(.8, Math.min(dpr * (dpr > 1.4 ? 1.35 : 2), teto)); this.e = e; const W = Math.round(w * e), H = Math.round(h * e); this.alvo.setSize(W, H); this.tinta.setSize(W, H);
    this.junta.u.uPx.value.set(1 / W, 1 / H); this.dpr.value = e; this.esp = (this.baixo ? .46 : .6) * e; const k = Math.max(0, Math.min(1, e / dpr - .6)); this.reduz.u.uPx.value.set(k / W, k / H); this.w = w; this.h = h;
  }
  /** câmera de sombra que cobre uma esfera */
  luz(c, raio, lado = 2048) { const k = new THREE.OrthographicCamera(-raio, raio, raio, -raio, .1, raio * 4); k.position.copy(c).addScaledVector(SOL, raio * 2); k.lookAt(c); k.updateMatrixWorld(); k.updateProjectionMatrix(); return { cam: k, rt: null, lado, m: new THREE.Matrix4().multiplyMatrices(k.projectionMatrix, k.matrixWorldInverse) }; }
  uniforms(luz, extra = {}) { return { uSombra: { value: null }, uLuzM: { value: luz.m }, uSol: { value: SOL }, uDpr: this.dpr, uT: this.t, ...extra }; }
  /** material de desenho. modo: 0 sempre com cor, 1 inunda a partir de um ponto, 2 escorre de cima.
      declV/vert mexem em p (posição) antes da câmera; declF/frag mexem em c (cor) antes da luz */
  cartum(luz, { folha = 0, modo = 0, extra = {}, declV = '', vert = '', declF = '', frag = '', liso = 0 } = {}) {
    const u = this.uniforms(luz, { uOrig: { value: V3(0, 0, 0) }, uRaio: { value: 99 }, ...extra }); const m = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.DoubleSide, uniforms: u, vertexShader: /* glsl */`in vec4 cor; out vec3 vW; out vec4 vC; out float vZ; uniform float uT; ${declV}
      void main(){ vec3 p = position; ${folha ? VERT_FOLHA : ''} ${vert} vec4 w = modelMatrix * vec4(p, 1.); vW = w.xyz; vC = cor; vec4 v = viewMatrix * w; vZ = -v.z; gl_Position = projectionMatrix * v; }`, fragmentShader: /* glsl */`precision highp float; ${SAIDA} in vec3 vW; in vec4 vC; in float vZ; uniform vec3 uOrig; uniform float uRaio, uT; ${RUIDO}${LUZ}${declF}
      void main(){ vec3 n = normalize(cross(dFdx(vW), dFdy(vW))); if(dot(n, cameraPosition - vW) < 0.) n = -n; float l = dot(n, uSol); ${folha ? 'l = l * .75 + .22;' : ''} float s = luzEm(vW, n); vec3 c = vC.rgb;
      ${modo === 1 ? `float d = distance(vW, uOrig) + (fbm(vW.xz * 1.7 + vW.y) - .5) * 2.2; float m = smoothstep(0., .08, uRaio - d); float bd = m * (1. - smoothstep(.0, .5, uRaio - d)); c = mix(vec3(.995), mix(c, c * c, bd * .5), m);` : ''}${modo === 2 ? `float an = atan(vW.z - uOrig.z, vW.x - uOrig.x); float d = uOrig.y - vW.y - (vn(vec2(an * 4.5, 3.)) * .34 + vn(vec2(an * 13., 8.)) * .14) * smoothstep(0., .4, uRaio); float m = smoothstep(0., .015, uRaio - d); float bd = m * (1. - smoothstep(.0, .07, uRaio - d)); c = mix(vec3(.985, .99, 1.), mix(c, c * .86, bd), m);` : ''}
      ${frag} o0 = vec4(tons(c, l, s), 1.); vec3 vn_ = mat3(viewMatrix) * n; o1 = vec4(${folha ? 'vec2(0.), 1.' : liso ? 'vec2(0.), vC.a * .45' : 'vn_.xy, vC.a * .45'}, vZ); }` }); m.luz = luz; return m;
  }
  /** chão invisível que só mostra a sombra */
  chao(luz, y = 0, tam = 14) { const m = new THREE.Mesh(new THREE.PlaneGeometry(tam, tam).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: this.uniforms(luz), vertexShader: 'out vec3 vW; void main(){ vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }', fragmentShader: `precision highp float; ${SAIDA} in vec3 vW; ${RUIDO}${LUZ} void main(){ float s = smoothstep(.15, .85, 1. - luzEm(vW, vec3(0., 1., 0.))); if(s < .01) discard; o0 = vec4(vec3(.845, .89, .965) * (1. - .05 * hachura()), 1.) * s; o1 = vec4(0.); }` })); m.position.y = y; m.material.luz = luz; m.renderOrder = -1; m.userData.semSombra = true; return m; }
  /** nevoa: [perto, longe, quanto some no branco]; fx, fy: fração do quadro que a janela ocupa */
  render(cena, camera, luz, { sombra = true, nevoa = null, fx = 1, fy = 1, fino = 1 } = {}) { // fino < 1: fundo desenhado com menos pontos
    const r = this.r; if (!luz.rt) { const d = new THREE.DepthTexture(luz.lado, luz.lado); d.type = THREE.UnsignedIntType; luz.rt = new THREE.WebGLRenderTarget(luz.lado, luz.lado, { depthTexture: d }); sombra = true; cena.traverse(o => { if (o.material?.uniforms?.uSombra) o.material.uniforms.uSombra.value = d; }); }
    const k = r.getClearColor(new THREE.Color()), ka = r.getClearAlpha(), ac = r.autoClear; r.autoClear = true; r.setClearColor(0, 0);
    if (sombra) { const esc = []; cena.traverse(o => { if (o.userData.semSombra && o.visible) { o.visible = false; esc.push(o); } }); cena.overrideMaterial = this.mSombra; r.setRenderTarget(luz.rt); r.render(cena, luz.cam); cena.overrideMaterial = null; esc.forEach(o => o.visible = true); }
    const W = this.alvo.width, H = this.alvo.height, w = Math.ceil(W * Math.min(1, fx) * fino), h = Math.ceil(H * Math.min(1, fy) * fino); this.junta.u.uEsp.value = this.esp * fino; this.dpr.value = this.e * fino; this.alvo.viewport.set(0, 0, w, h); this.tinta.viewport.set(0, 0, w, h); this.esc.value.set(w / W, h / H); this.junta.u.uNev.value.set(...(nevoa || [0, 1, 0]));
    r.setRenderTarget(this.alvo); r.render(cena, camera); this.junta.roda(r, this.tinta); r.setRenderTarget(null); r.autoClear = false; r.setClearColor(k, ka); this.reduz.roda(r, null); r.autoClear = ac;
  }
}
export function pincel3d(des, luz) { // ponta na origem, cabo em +Y, medidas em "larguras de pincel"
  const g = new THREE.Group(), mat = des.cartum(luz), P = (pts, c, id, s = 10) => { const l = new THREE.LatheGeometry(pts.map(q => new THREE.Vector2(...q)), s).toNonIndexed(), n = l.attributes.position.count, a = new Uint8Array(n * 4), h = hex(c); for (let i = 0; i < n; i++) a.set([h[0] * 255, h[1] * 255, h[2] * 255, id], i * 4); l.setAttribute('cor', new THREE.BufferAttribute(a, 4, true)); const m = new THREE.Mesh(l, mat); m.userData.semSombra = true; g.add(m); return m; };
  const ponta = P([[0, 0], [.35, .3], [.5, .8], [.42, 1.3]], '#3F6FC6', 60); P([[.42, 1.25], [.5, 1.4], [.44, 2.6], [.38, 2.7]], '#D6DFED', 110); P([[.36, 2.65], [.52, 3.6], [.44, 5.4], [.26, 9.4], [.3, 9.7], [0, 9.9]], '#FFFFFF', 160);
  g.userData.cor = c => { const a = ponta.geometry.attributes.cor; for (let i = 0; i < a.count; i++) a.array.set(c, i * 4); a.needsUpdate = true; }; return g;
}
