// A tela do final, já usada: borrão de pano, mancha diluída, marca de copo, provas de cor, dedadas, respingos e um pincel largado.
// É desenhada uma vez (e quando a janela muda de tamanho) e copiada para um canvas atrás do texto.
import * as THREE from 'three';
import { Passe, RUIDO, clamp, smooth, hex } from './tinta.js';
import { pincel3d } from './desenho.js';
import { CORES } from './manchas.js';

const V2 = (x, y) => new THREE.Vector2(x, y), MESCLA = { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor };
// a tela vista de cima: o chão da cena 3D é o tecido, com a luz vindo do alto à esquerda. 10 unidades = altura da tela
const E = 10, CIMA = new THREE.Vector3(-.114, 0, .9935), DIR = new THREE.Vector3(-CIMA.z, 0, CIMA.x);
const camera = () => { const c = new THREE.OrthographicCamera(-1, 1, 1, -1, 1, 60); c.up.copy(CIMA); c.position.set(0, 30, 0); c.lookAt(0, 0, 0); return c; };
const enquadra = (c, asp) => { c.left = -asp / 2 * E; c.right = asp / 2 * E; c.top = E / 2; c.bottom = -E / 2; c.updateProjectionMatrix(); c.updateMatrixWorld(); };
const naTela = (v, x, y, asp, alto) => { v.copy(DIR).multiplyScalar((x - asp / 2) * E).addScaledVector(CIMA, (y - .5) * E); v.y = alto; return v; };

export function fazUsada(r, des) {
  const u = { uAsp: { value: 1 }, uK: { value: 1 }, uRes: { value: V2(1, 1) }, uC: { value: ['riacho', 'sol', 'oliveira', 'alvorada', 'glicinia'].map(n => new THREE.Vector3(...hex(CORES[n]))) }, uL: { value: Array.from({ length: 7 }, () => V2(0, 0)) }, uAng: { value: 0 }, uLivre: { value: V2(.4, .3) }, uSo: { value: 0 } };
  const q = new Passe(/* glsl */`precision highp float; in vec2 vUv; out vec4 o; uniform float uAsp, uK, uAng, uSo; uniform vec2 uRes, uL[7], uLivre; uniform vec3 uC[5]; ${RUIDO}
    vec3 C = vec3(1.); float A = 0., H = 0., tra; vec2 p;
    void poe(vec3 c, float a, float h){ a = clamp(a, 0., 1.); C = mix(C, c, a / max(a + A * (1. - a), 1e-4)); A = a + A * (1. - a); H = mix(H, h, a); }
    mat2 gira(float a){ float c = cos(a), s = sin(a); return mat2(c, -s, s, c); }
    // distância até a borda de uma poça (negativa dentro), em frações do raio; raios > 0 solta pontas
    float poca(vec2 d, float s, float raios){ float l = length(d); vec2 n = d / max(l, 1e-4); float R = .78 + .42 * vn(n * 1.3 + s) + .10 * vn(n * 4. + s * 3.) + raios * pow(smoothstep(.5, .95, vn(n * 4.6 + s * 7.)), 1.6); return l - R; }
    void gotas(vec2 c, float r, float s, vec3 cor, float dir, float abre){ for(int i = 0; i < 26; i++){ float f = float(i), h1 = hash(vec2(f, s)), h2 = hash(vec2(f + 9., s * 2.1)), h3 = hash(vec2(f * 1.7, s + 4.)); float a = dir + (h1 - .5) * abre, e = r * (1.35 + 2.6 * h2 * h2); vec2 d = gira(a) * (p - c - vec2(cos(a), sin(a)) * e); float t = r * (.02 + .15 * h3 * h3 * h3) * (1.2 - h2 * .5); float l = length(d / vec2(1. + h2 * 1.1, 1.)) - t; poe(cor * (1. - .16 * smoothstep(-t * .5, 0., l)), smoothstep(.0009, -.0009, l), .6 * smoothstep(0., -t, l)); } }
    // pincelada seca de a até b: os fios falham conforme a tinta acaba
    void trilha(vec2 a, vec2 b, float w, float s, vec3 cor, float forca, float seco, float curva){ vec2 e = b - a; float L = length(e); e /= L; vec2 d = p - a; float x = dot(d, e) / L, y = dot(d, vec2(-e.y, e.x)); y -= curva * L * sin(clamp(x, 0., 1.) * 3.1416); float t = y / w; if(abs(t) > 1.3 || x < -.2 || x > 1.25) return;
      float fio = vn(vec2(t * 8. + s, x * L / w * .22 + s)) * .5 + vn(vec2(t * 24. + s * 2., x * L / w * .5)) * .5, bo = 1. - smoothstep(.80, 1., abs(t) + (fio - .5) * .3), ini = smoothstep(-.03, .02, x + (fio - .5) * .09), gasta = seco * smoothstep(.15, 1.05, x) * 1.05;
      float m = bo * ini * smoothstep(gasta - .1, gasta + .06, fio + .16 * tra) * (1. - smoothstep(.86, 1.12, x + (fio - .5) * .4)); poe(cor * (.9 + .16 * fio), m * forca, .35 * fio + .4 * smoothstep(.7, .95, abs(t))); }
    void main(){ p = vUv * vec2(uAsp, 1.); float k = uK;
      // só a sombra do pincel, para baixo e para a direita: ele fica num canvas próprio, porque sai da tela
      if(uSo > .5){ vec2 e = vec2(cos(uAng), sin(uAng)), d = p - uL[5] - vec2(.010, -.013) * k; float x = dot(d, e) / k, y = abs(dot(d, vec2(-e.y, e.x))) / k, R = .0105 * smoothstep(-.012, .03, x) * (1. - .35 * smoothstep(.2, .42, x)) + .007; float s = (1. - smoothstep(R - .005, R + .006, y)) * smoothstep(-.004, .02, x) * (1. - smoothstep(.436, .446, x)) * .26; o = vec4(vec3(.26, .33, .52) * s, s); return; }
      vec2 fx = vUv * uRes / 4., ff = fract(fx); tra = mod(floor(fx.x) + floor(fx.y), 2.) > .5 ? sin(ff.x * 3.1416) : sin(ff.y * 3.1416);
      vec2 w = (vec2(fbm(p * 7.), fbm(p * 7. + 31.)) - .47); float grao = fbm(p * 38.);
      // encardido leve de tela velha
      poe(vec3(.80, .82, .88), .16 * smoothstep(.46, .72, fbm(p * 2.1 + 4.)), 0.);
      // 0: mancha diluída de ouro, com borda de maré e um segundo anel de água
      { vec2 d = (p + w * .05 * k - uL[0]) / (.2 * k); float l = poca(d, 3., 0.); float m = smoothstep(.012, -.03, l); poe(mix(uC[1], vec3(1., .93, .74), .45), m * (.34 + .34 * exp(min(l, 0.) * 16.) + .22 * (grao - .5)), 0.); float l2 = poca((p + w * .07 * k - uL[0] - vec2(.085, -.055) * k) / (.105 * k), 8., 0.); poe(mix(uC[3], vec3(1., .85, .7), .4), smoothstep(.02, -.04, l2) * (.18 + .42 * exp(min(l2, 0.) * 14.)), 0.); }
      // 1: tinta azul e o borrão de quem tentou limpar com o pano
      { vec2 e = vec2(cos(.2), sin(.2)); trilha(uL[1] - e * .02 * k, uL[1] + e * .33 * k, .068 * k, 2., mix(uC[0], vec3(1.), .42), .62, .62, .035); trilha(uL[1] + vec2(-.01, -.045) * k, uL[1] + vec2(.25, .0) * k, .034 * k, 7., mix(uC[0], vec3(1.), .2), .7, .8, .05); vec2 d = (p + w * .012 * k - uL[1]) / (.066 * k); float l = poca(d, 5.2, .75); float m = smoothstep(.02, -.02, l); poe(uC[0] * (1. - .2 * exp(min(l, 0.) * 9.)), m * .97, .8 * smoothstep(0., -.35, l) + .12 * grao); gotas(uL[1], .066 * k, 3., uC[0], 1.2, 4.6); }
      // 2: copo d'água apoiado duas vezes
      for(int i = 0; i < 2; i++){ vec2 d = p + w * .006 * k - uL[2] - (i == 0 ? vec2(0.) : vec2(.062, -.038) * k); float l = length(d) - .082 * k, a = atan(d.y, d.x), g = vn(vec2(cos(a), sin(a)) * 1.6 + float(i) * 5.), e = (.0022 + .0042 * g) * k; float an = smoothstep(e, e * .3, abs(l)) * smoothstep(.18, .5, g + (i == 0 ? .16 : -.02)); poe(uC[4] * .92, an * (i == 0 ? .62 : .42), 0.); poe(uC[4], .10 * smoothstep(.003, -.003, l) * (.6 + grao), 0.); }
      // 3: provas de cor, uma embaixo da outra
      for(int i = 0; i < 4; i++){ float f = float(i); vec3 c = i == 0 ? uC[2] : i == 1 ? uC[4] : i == 2 ? uC[3] : mix(uC[2], uC[0], .5); vec2 a = uL[3] + vec2(.012 * sin(f * 2.4), -.046 * f) * k; trilha(a, a + vec2(.1 + .028 * sin(f * 1.7 + 1.), .008 * cos(f * 2.)) * k, .0155 * k, 11. + f * 3., c, .93, .85, .03 * sin(f * 3.)); }
      // 4 e 5: dedadas azuis de quem segurou a tela
      for(int i = 0; i < 3; i++){ float f = float(i); vec2 d = gira(.5 - f * .22) * (p - uL[4] - vec2(.036 * f, .012 * f - .01 * f * f) * k) / k; float l = length(d / vec2(.0125, .018)); if(l < 1.3){ float sul = sin(length((d - vec2(.002, -.004)) * vec2(1.25, 1.)) * 3100. + vn(d * 260.) * 3.); poe(mix(uC[0], vec3(1.), .12), (1. - smoothstep(.82, 1.05, l + (vn(d * 420. + f) - .5) * .4)) * smoothstep(-.5, .35, sul) * (.62 - .16 * f), 0.); } }
      // 5: rastro de coral que o pincel deixou ao cair; a ponta dele fica em uL[5]
      { vec2 T = uL[5], e = vec2(cos(uAng), sin(uAng)); trilha(T + e * .035 * k, T - vec2(.2, .012) * k, .025 * k, 4., uC[3], .96, .72, -.09); vec2 d = (p + w * .01 * k - T - e * .012 * k) / (.036 * k); float l = poca(d, 9.4, .35); poe(uC[3] * (1. - .16 * exp(min(l, 0.) * 8.)), smoothstep(.03, -.03, l) * .97, .75 * smoothstep(0., -.4, l)); gotas(T, .04 * k, 8., uC[3], uAng + 3.1416, 2.4); }
      // 6: respingo verde
      { vec2 d = (p + w * .008 * k - uL[6]) / (.03 * k); float l = poca(d, 14.3, .8); poe(uC[2] * (1. - .18 * exp(min(l, 0.) * 7.)), smoothstep(.04, -.04, l) * .96, .75 * smoothstep(0., -.4, l)); gotas(uL[6], .034 * k, 12., uC[2], -.7, 3.2); }
      // pingos miúdos pela tela toda, quase nenhum atrás do texto
      { vec2 g = p / (.058 * k), id = floor(g); float longe = smoothstep(.95, 1.7, length((p - vec2(uAsp * .5, .5)) / uLivre)); for(int y = -1; y <= 1; y++) for(int x = -1; x <= 1; x++){ vec2 c = id + vec2(x, y); float h = hash(c + 3.7); if(h > .17 * longe) continue; float h2 = hash(c * 1.3 + 8.), h3 = hash(c + 21.); vec2 d = (g - c - .2 - .6 * vec2(h2, h3)) * .058 * k; float t = (.0011 + .0044 * h3 * h3 * h3) * k; vec3 cc = uC[int(floor(h2 * 4.99))]; poe(cc * .95, smoothstep(.0008, -.0008, length(d) - t) * .92, .3); } }
      // tinta fina deixa ver a trama; a grossa tem volume
      vec3 n = normalize(vec3(-dFdx(H), -dFdy(H), .55)), Lz = normalize(vec3(-.4, .6, .7)); float vol = smoothstep(.1, .5, H); C *= mix(1., clamp(.42 + .58 * dot(n, Lz) / Lz.z, .72, 1.18), vol); C = mix(C, vec3(1.), pow(max(0., reflect(-Lz, n).z), 30.) * .35 * vol * step(.02, abs(dFdx(H)) + abs(dFdy(H)))); A *= mix(.80 + .24 * tra, 1., smoothstep(.3, .7, H)); A = min(A, 1.);
      o = vec4(C, 1.) * A; }`, u, MESCLA);

  // o mesmo pincel do ateliê, deitado e visto de cima; a luz vem do alto à esquerda, como na tinta
  const luz = des.luz(new THREE.Vector3(), 4, 512), cena = new THREE.Scene(), cam = camera(), pin = pincel3d(des, luz);
  pin.userData.cor(hex(CORES.alvorada).map(v => v * 255)); { const c = pin.children[2].geometry.attributes.cor, h = hex('#4B7FD6').map(v => v * 255); for (let i = 0; i < c.count; i++) c.array.set(h, i * 4); c.needsUpdate = true; }
  cena.add(pin); des.cenas.push([cena, cam]);

  return { sai: 0, marcas(asp, w, h) {
    const ret = asp < .9, k = ret ? Math.min(.72, asp * 1.28) : Math.min(1.12, Math.max(.72, asp / 1.6)), a = ret ? .42 : .38, L = u.uL.value;
    const P = ret ? [[.0, .85], [.1, .13], [asp - .1, .8], [asp * .5 - .09, .895], [asp * .5 + .015, .04], [asp - .34, .155], [asp - .03, .3]]
                  : [[.05 * k, 1 - .23 * k], [.2 * k, .2 * k], [asp - .2 * k, 1 - .36 * k], [.09 * k, .53], [.5 * k, .085 * k], [asp - .56 * k, .15 * k], [asp - .07 * k, .47]];
    P.forEach((q, i) => L[i].set(...q)); u.uAsp.value = asp; u.uK.value = k; u.uAng.value = a; u.uRes.value.set(w, h); u.uLivre.value.set(ret ? asp * .52 : .52, ret ? .26 : .3); u.uSo.value = 0; q.roda(r, null); this.sai = .8 * k;
  }, pincel(asp) {
    const a = u.uAng.value, t = u.uL.value[5], s = .045 * u.uK.value * E; u.uSo.value = 1; q.roda(r, null); enquadra(cam, asp);
    pin.scale.setScalar(s); naTela(pin.position, t.x, t.y, asp, s * .5); pin.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), DIR.clone().multiplyScalar(Math.cos(a)).addScaledVector(CIMA, Math.sin(a)).normalize()); pin.updateMatrixWorld(true); des.render(cena, cam, luz, { sombra: false });
  } };
}

// ---------------------------------------------------------------- a volta ao começo: uma demão de branco e a tela fica nova
/** trincha larga em poucos lados: comprimento em +Y, largura 1 em X, cerdas na origem */
function trincha(des, luz) {
  const g = new THREE.Group(), mat = des.cartum(luz), LADO = [[-1, -.5], [-.82, -1], [.82, -1], [1, -.5], [1, .5], [.82, 1], [-.82, 1], [-1, .5]];
  const peca = (aneis, id) => { const P = [], C = [], poe = (a, k, j) => { const [y, w, e, c] = a, h = hex(c); P.push(LADO[j][0] * w, y, LADO[j][1] * e); C.push(h[0] * 255, h[1] * 255, h[2] * 255, id); };
    for (let i = 0; i < aneis.length - 1; i++) for (let j = 0; j < 8; j++) { const k = (j + 1) % 8, a = aneis[i], b = aneis[i + 1]; for (const [q, v] of [[a, j], [b, j], [b, k], [a, j], [b, k], [a, k]]) poe(q, 0, v); }
    for (const a of [aneis[0], aneis.at(-1)]) for (let j = 1; j < 7; j++) for (const v of [0, j, j + 1]) poe(a, 0, v);
    const b = new THREE.BufferGeometry(); b.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); b.setAttribute('cor', new THREE.BufferAttribute(new Uint8Array(C), 4, true)); const m = new THREE.Mesh(b, mat); m.frustumCulled = false; m.userData.semSombra = true; g.add(m); };
  peca([[0, .5, .035, '#FFFFFF'], [.13, .495, .07, '#FFFFFF'], [.14, .495, .072, '#EAD9B4'], [.36, .47, .095, '#E3CD9F']], 60);
  peca([[.34, .485, .105, '#D6DFED'], [.52, .485, .105, '#D6DFED']], 110);
  peca([[.5, .45, .09, '#EBC48E'], [.66, .4, .09, '#EBC48E'], [.86, .17, .08, '#EBC48E'], [1.05, .12, .075, '#EBC48E'], [1.5, .15, .08, '#E4B87D'], [1.7, .12, .07, '#E4B87D'], [1.76, .05, .04, '#E4B87D']], 160);
  return g;
}
export function fazDemao(r, des) {
  const MX = 6, u = { uAsp: { value: 1 }, uN: { value: 4 }, uS: { value: Array(MX).fill(-9) }, uFim: { value: 0 }, uB: { value: new THREE.Vector4(0, 0, 0, 0) }, uTam: { value: .3 } };
  // cada faixa vai de um lado ao outro, alternando; a volta seguinte cobre a beirada da anterior
  const q = new Passe(/* glsl */`precision highp float; in vec2 vUv; out vec4 o; uniform float uAsp, uN, uS[${MX}], uFim, uTam; uniform vec4 uB; ${RUIDO}
    float meio(float i, float x){ return 1. - (i + .5) / uN + .010 * sin(x * 2.3 + i * 1.9) + (mod(i, 2.) < .5 ? -1. : 1.) * .022 * (x / uAsp - .5); }
    vec2 faixa(float i, vec2 p){ return vec2(mod(i, 2.) < .5 ? p.x : uAsp - p.x, (p.y - meio(i, p.x)) / (uTam * .5)); }
    float cerda(float i, vec2 f){ return vn(vec2(f.y * 17. + i * 7.3, f.x * 1.1 + i)) * .55 + vn(vec2(f.y * 46. + i * 3.1, f.x * 2.3)) * .45; }
    float alt(float i, vec2 p){ vec2 f = faixa(i, p); float b = (abs(f.y) - .93) / .05; return .55 * cerda(i, f) + .8 * exp(-b * b); }
    void main(){ vec2 p = vUv * vec2(uAsp, 1.); float a = 0., topo = -1., esc = 0.;
      for(int k = 0; k < ${MX}; k++){ float i = float(k); if(i >= uN || uS[k] < -.5) break; vec2 f = faixa(i, p); if(abs(f.y) > 1.3) continue; float fio = cerda(i, f), frente = uS[k] - f.x + (fio - .5) * .06, lado = 1. - abs(f.y) - (fio - .5) * .14;
        // no fim de cada passada a tinta vai acabando e a tela usada ainda aparece entre as cerdas
        float falta = .33 * smoothstep(.35, 1., f.x / uAsp) * smoothstep(.1, .5, abs(f.y) + .2), m = smoothstep(0., .008, frente) * smoothstep(0., .035, lado) * smoothstep(falta - .07, falta + .05, fio);
        esc = max(esc * (1. - m), smoothstep(-.018, .0, frente) * smoothstep(-.10, .0, lado) * .14); if(m > .5) topo = i; a = a + m * (1. - a); }
      vec3 c = vec3(1.); if(topo > -.5){ float e = .0012, h = alt(topo, p); vec3 n = normalize(vec3((h - alt(topo, p + vec2(e, 0.))) / e * .0075, (h - alt(topo, p + vec2(0., e))) / e * .0075, 1.)), L = normalize(vec3(-.4, .6, .7)); c = mix(vec3(.79, .85, .945), vec3(1.), clamp(.86 + .62 * (dot(n, L) / L.z - 1.), 0., 1.)); }
      c = mix(c, vec3(1.), uFim); a = max(a, uFim); vec4 s = vec4(c * a, a); s += vec4(.35, .42, .6, 1.) * esc * (1. - a) * (1. - uFim);
      // sombra da trincha: cresce para longe das cerdas, porque o cabo está mais alto
      if(uB.w > .5){ vec2 g = vec2(cos(uB.z), sin(uB.z)), d = p - uB.xy; float x0 = max(0., dot(d, g)); d -= vec2(.62, -.8) * (.012 + .16 * x0); float x = dot(d, g) / uTam, y = abs(dot(d, vec2(-g.y, g.x))) / uTam, b = .02 + .05 * clamp(x, 0., 1.5), R = mix(.47, .13, smoothstep(.5, .74, x)); float m = (1. - smoothstep(R - b, R + b, y)) * smoothstep(-.02, .05, x) * (1. - smoothstep(1.32, 1.46, x)) * .17; s = vec4(mix(s.rgb, vec3(.26, .33, .52) * 1., m), s.a + m * (1. - s.a)); }
      if(s.a < .003) discard; o = s; }`, u, MESCLA);
  const luz = des.luz(new THREE.Vector3(), 4, 256), cena = new THREE.Scene(), cam = camera(), tr = trincha(des, luz), X = new THREE.Vector3(), Y = new THREE.Vector3(), Z = new THREE.Vector3(), M = new THREE.Matrix4(); cena.add(tr); des.cenas.push([cena, cam]);
  return { desenha({ cai, asp }) {
    const N = asp < .9 ? 5 : 4, tam = 1.3 / N, L = tam * 1.5, pos = clamp(cai / .88) * N, i = Math.min(N - 1, Math.floor(pos)), v = pos - i, S = u.uS.value; for (let k = 0; k < MX; k++) S[k] = k > pos || k >= N ? -9 : clamp(pos - k) * (asp + .1 + L) - L;
    const vai = i % 2 === 0, x = vai ? S[i] : asp - S[i], y = 1 - (i + .5) / N + .010 * Math.sin(x * 2.3 + i * 1.9) + (vai ? -1 : 1) * .022 * (x / asp - .5), ang = vai ? -.2 : Math.PI + .2, tem = v > 0 && v < 1 && cai < .88;
    u.uAsp.value = asp; u.uN.value = N; u.uTam.value = tam; u.uFim.value = smooth(.87, .985, cai); u.uB.value.set(x, y, ang, tem ? 1 : 0); q.roda(r, null); if (!tem) return;
    const t = .58; Y.copy(DIR).multiplyScalar(Math.cos(ang)).addScaledVector(CIMA, Math.sin(ang)).multiplyScalar(Math.cos(t)); Y.y = Math.sin(t); X.copy(DIR).multiplyScalar(-Math.sin(ang)).addScaledVector(CIMA, Math.cos(ang)); Z.crossVectors(X, Y); tr.quaternion.setFromRotationMatrix(M.makeBasis(X, Y, Z)); tr.scale.setScalar(tam * .97 * E); naTela(tr.position, x, y, asp, .4); tr.updateMatrixWorld(true); enquadra(cam, asp); des.render(cena, cam, luz, { sombra: false });
  } };
}
