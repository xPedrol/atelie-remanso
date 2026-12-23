// O céu atrás do pátio: vento em linhas que se enrolam e um bando de pombas que desvia do mouse.
import * as THREE from 'three';
import { clamp, sorte } from './tinta.js';
import { SAIDA } from './desenho.js';
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);

// cada traço de vento é uma curvatura ao longo do caminho; o caminho sai da soma dos passos
const CURVAS = [
  { L: 8.2, k: s => s < 4.6 ? .22 * Math.cos(s * .95) : .9 + 6.2 * ((s - 4.6) / 3.6) ** 1.5 },                                   // corre e se enrola na ponta
  { L: 9.5, k: s => .16 * Math.cos(s * .8) + 6.283 * Math.exp(-(((s - 4.1) / .85) ** 2)) / (.85 * 1.7725) },                    // dá uma volta no meio e segue
  { L: 7.4, k: s => s < 3.4 ? -.3 * Math.cos(s * .9 + .5) : -(.8 + 7 * ((s - 3.4) / 4) ** 1.35) },                               // enrola para baixo
  { L: 10.5, k: s => .2 * Math.sin(s * .9) + 6.283 * Math.exp(-(((s - 3) / .7) ** 2)) / (.7 * 1.7725) - 6.283 * Math.exp(-(((s - 6.6) / .8) ** 2)) / (.8 * 1.7725) },
  { L: 6, k: s => .28 * Math.cos(s * 1.1) }
];
function fita({ L, k }) {
  const N = 220, P = [], ds = L / N; let x = 0, y = 0, a = -.05; for (let i = 0; i <= N; i++) { P.push([x, y, a]); a += k(i * ds) * ds; x += Math.cos(a) * ds; y += Math.sin(a) * ds; }
  const p = new Float32Array((N + 1) * 6), n = new Float32Array((N + 1) * 6), t = new Float32Array((N + 1) * 4), ix = [];
  P.forEach(([x, y, a], i) => { for (const s of [0, 1]) { const q = i * 2 + s; p.set([x, y, 0], q * 3); n.set([-Math.sin(a) * (s * 2 - 1), Math.cos(a) * (s * 2 - 1), 0], q * 3); t.set([i / N, s * 2 - 1], q * 2); } if (i) { const q = i * 2; ix.push(q - 2, q - 1, q, q, q - 1, q + 1); } });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('lado', new THREE.BufferAttribute(n, 3)); g.setAttribute('fita', new THREE.BufferAttribute(t, 2)); g.setIndex(ix); return g;
}

export function fazCeu(des, luz, { ave, raminho }, { baixo, quieto }) {
  const g = new THREE.Group(), R = sorte(31), mouse = { x: 99, y: 99, f: 0 }, uM = { value: V3(99, 99, 0) }; let HX = 7, HY = 4.4;
  // ---------- vento ----------
  const geos = CURVAS.map(fita), fitas = Array.from({ length: baixo ? 8 : 16 }, (_, i) => {
    const u = { uCab: { value: 0 }, uRab: { value: .4 }, uGr: { value: .03 }, uM, uE: { value: new THREE.Vector2(1, 1) } }; const m = new THREE.Mesh(geos[i % geos.length], new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.DoubleSide, uniforms: u,
      vertexShader: `in vec3 lado; in vec2 fita; uniform float uCab, uRab, uGr; uniform vec3 uM; out vec2 vF; void main(){ float q = clamp((fita.x - uCab + uRab) / uRab, 0., 1.), g = uGr * pow(sin(3.1416 * q), .55) * (.45 + .55 * q); vec4 w = modelMatrix * vec4(position + lado * g, 1.); vF = vec2(fita.x, q); vec4 v = viewMatrix * w; vec3 d = v.xyz / -v.z - uM; float e = length(d.xy) + 1e-4; v.xy += d.xy / e * exp(-e * e * 700.) * .42 * uM.z; gl_Position = projectionMatrix * v; }`,
      fragmentShader: `precision highp float; ${SAIDA} in vec2 vF; void main(){ if(vF.y <= .001 || vF.y >= .999) discard; o0 = vec4(.60, .70, .88, 1.); o1 = vec4(0.); }` })); m.frustumCulled = false; m.userData.semSombra = true; g.add(m); return { m, u, L: CURVAS[i % CURVAS.length].L, t: -i * .35, dur: 1 };
  });
  const solta = (f, t) => { const e = .62 + R() * .55; f.m.scale.set(e, (R() < .35 ? -1 : 1) * e, 1); f.m.position.set(-HX * (1.02 - R() * 1.1), (R() * 1.7 - .8) * HY, -1.5 - R() * 2); f.dur = 3.6 + R() * 2.2; f.u.uRab.value = .42 + R() * .2; f.u.uGr.value = .026 + R() * .018; f.t = t; };
  // ---------- pombas ----------
  const N = baixo ? 7 : 14, G = new THREE.InstancedBufferGeometry(); G.setAttribute('position', ave.attributes.position); G.setAttribute('cor', ave.attributes.cor); const at = (n, k) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(N * k), k); a.setUsage(THREE.DynamicDrawUsage); G.setAttribute(n, a); return a; }, aP = at('iP', 4), aQ = at('iQ', 4), aB = at('iB', 2); G.instanceCount = N;
  const declV = 'in vec4 iP, iQ; in vec2 iB;', vert = `float ax = abs(p.x), sx = sign(p.x), a1 = iB.x, a2 = iB.x * .7 - iB.y; if(ax > .05){ float i = min(ax, .27) - .05, e = max(0., ax - .27), h = p.y; p.x = sx * (.05 + i * cos(a1) + e * cos(a1 + a2)) ; p.y = h + i * sin(a1) + e * sin(a1 + a2); } p *= iP.w; p += 2. * cross(iQ.xyz, cross(iQ.xyz, p) + iQ.w * p); p += iP.xyz;`;
  const mat = des.cartum(luz, { declV, vert, liso: 1, frag: 'l = l * .45 + .3;' }), bando = new THREE.Mesh(G, mat); bando.frustumCulled = false; bando.userData.semSombra = true; g.add(bando);
  const RN = Math.ceil(N / 9), GR = new THREE.InstancedBufferGeometry(); GR.setAttribute('position', raminho.attributes.position); GR.setAttribute('cor', raminho.attributes.cor); const rP = new THREE.InstancedBufferAttribute(new Float32Array(RN * 4), 4), rQ = new THREE.InstancedBufferAttribute(new Float32Array(RN * 4), 4), rB = new THREE.InstancedBufferAttribute(new Float32Array(RN * 2), 2); GR.setAttribute('iP', rP); GR.setAttribute('iQ', rQ); GR.setAttribute('iB', rB); GR.instanceCount = RN; const ram = new THREE.Mesh(GR, des.cartum(luz, { declV, vert: 'p *= iP.w; p += 2. * cross(iQ.xyz, cross(iQ.xyz, p) + iQ.w * p); p += iP.xyz;' })); ram.frustumCulled = false; ram.userData.semSombra = true; g.add(ram);
  // Voo de viagem. Cada pomba tem velocidade, inércia e um limite de força para virar: não para, não anda para trás e
  // perde velocidade subindo e ganha descendo. O bando segue uma rota só, em V solto.
  const VIAGEM = 3.6, MARGEM = 2.4, CAUDA = 3, grupos = Array.from({ length: baixo ? 1 : 2 }, (_, i) => ({ x: 0, y: 0, v: VIAGEM * (i ? .93 : 1.04), f: R() * 6 }));
  const rota = (q, x) => q.y + Math.sin(x * .33 + q.f) * .3 + Math.sin(x * .74 + q.f * 2.3) * .09;
  const B = Array.from({ length: N }, (_, i) => { const k = Math.floor(i / grupos.length), fila = Math.ceil(k / 2), lado = k % 2 ? 1 : -1, e = .85 + R() * .3; return { gr: grupos[i % grupos.length], k, x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0, az: 0, e, f: R() * 6.28, fase: R() * 6.28, ritmo: 15.5 / Math.sqrt(e), forca: 1, plana: false, troca: R() * 2, susto: 0, sobe: 0, dx: -fila * .78 - R() * .22, dy: lado * fila * .36 + (R() - .5) * .16, dz: -1.4 - lado * fila * .3 + (R() - .5) * .2 }; });
  const poeNaRota = b => { const q = b.gr; b.x = q.x + b.dx; b.y = rota(q, b.x) + b.dy; b.z = b.dz; b.vx = q.v; b.vy = b.vz = b.az = b.susto = b.sobe = 0; };
  let montado = false; const sorteia = () => { grupos.forEach((q, i) => { q.y = (i % 2 ? -.3 : .55) * HY; q.x = (i % 2 ? .75 : -.45) * HX; }); B.forEach(poeNaRota); fitas.forEach((f, i) => solta(f, -i * .3)); if (quieto) fitas.forEach((f, i) => { f.u.uCab.value = .75; f.u.uRab.value = .7; f.fixo = true; }); montado = true; };
  const Fz = V3(), Fx = V3(), Fy = V3(), M = new THREE.Matrix4(), Q = new THREE.Quaternion();
  return {
    g, mouse,
    /** o grupo acompanha a câmera; hx, hy: meia tela no plano do céu */
    passo(dt, T, camera, dist, hx, hy) {
      const mudou = Math.abs(hx - HX) > .8; HX = hx; HY = hy; if (!montado || mudou) sorteia();
      g.quaternion.copy(camera.quaternion); g.position.copy(camera.position).add(Fz.set(0, 0, -dist).applyQuaternion(camera.quaternion)); mouse.f += ((mouse.x < 50 ? 1 : 0) - mouse.f) * Math.min(1, dt * 6); uM.value.set(mouse.x / dist, mouse.y / dist, mouse.f);
      if (!quieto) for (const f of fitas) { f.t += dt; if (f.t < 0) { f.u.uCab.value = -1; continue; } const q = f.t / f.dur; f.u.uCab.value = q * (1 + f.u.uRab.value); if (q > 1) solta(f, -R() * .9); f.m.position.x += dt * .35; }
      const h = Math.min(dt, .04), ritmoTela = clamp(HX / 6, .7, 1.15);
      // o bando inteiro sai pela direita; depois de um intervalo, outro entra pela esquerda em outra altura
      if (!quieto) for (const q of grupos) { q.x += q.v * ritmoTela * h; if (q.x - CAUDA > HX + MARGEM) { q.x = -HX - MARGEM - q.v * R() * 1.6; q.y = (R() * 1.4 - .62) * HY; q.f = R() * 6; for (const b of B) if (b.gr === q) poeNaRota(b); } }
      for (let i = 0; i < N; i++) {
        const b = B[i], q = b.gr, cruz = q.v * ritmoTela; if (!quieto) {
          // manter o lugar no bando: acelera se ficou para trás, alivia se passou; a altura segue a rota logo à frente
          let ax = (cruz + clamp((q.x + b.dx - b.x) * .9, -.9, 1.5) - b.vx) * 1.8, ay = clamp(rota(q, b.x + b.vx * .35) + b.dy - b.y, -1.2, 1.2) * 4.2 - b.vy * 3, az = (b.dz - b.z) * 3 - b.vz * 2.8;
          ax -= b.vy * .9;                                   // subir custa velocidade, descer devolve
          ay += (b.plana ? -.55 : .2) * (1 - b.susto);       // planando afunda um pouco, batendo asa recupera
          for (let j = 0; j < N; j++) { if (j === i) continue; const c = B[j], ex = b.x - c.x, ey = b.y - c.y, ez = b.z - c.z, d2 = ex * ex + ey * ey + ez * ez; if (d2 < .36 && d2 > 1e-5) { const s = (.6 - Math.sqrt(d2)) * 14 / Math.sqrt(d2); ax += ex * s * .5; ay += ey * s; az += ez * s; } if (d2 < 1.6 && c.susto - .35 > b.susto) b.susto += (c.susto - .35 - b.susto) * Math.min(1, h * 10); }
          // enxerga o mouse antes de chegar: calcula o ponto em que passaria mais perto e curva para o lado livre
          const mx = mouse.x - b.x, my = mouse.y - b.y, v2 = b.vx * b.vx + b.vy * b.vy + .01, quando = clamp((mx * b.vx + my * b.vy) / v2, 0, .75), px = b.vx * quando - mx, py = b.vy * quando - my, d = Math.hypot(px, py), raio = 1.35;
          if (d < raio) { const s = (1 - d / raio) * 30 * (1 - quando * .7), lado = Math.abs(py) > .08 ? Math.sign(py) : (i % 2 ? 1 : -1); ay += lado * s; az -= s * .45; ax += s * .12; b.susto += (1 - b.susto) * Math.min(1, h * 12); }
          b.susto = Math.max(0, b.susto - h * .6);
          const a = Math.hypot(ax, ay, az), lim = 5.5 + b.susto * 13; if (a > lim) { const s = lim / a; ax *= s; ay *= s; az *= s; }
          b.vx = clamp(b.vx + ax * h, cruz * .6, cruz * 1.65); const vy = b.vx * .85; b.vy = clamp(b.vy + ay * h, -vy, vy); b.vz = clamp(b.vz + az * h, -1.6, 1.6);
          b.x += b.vx * h; b.y += b.vy * h; b.z = clamp(b.z + b.vz * h, -3.6, .2); b.az += (az - b.az) * Math.min(1, h * 6); b.sobe += (b.vy - b.sobe) * Math.min(1, h * 9);
          // rajadas de batida e trechos curtos planando; subindo ou assustada, só bate asa
          b.troca -= h; if (b.troca < 0) { b.plana = !b.plana; b.troca = b.plana ? .35 + R() * .5 : 1.3 + R() * 1.9; } if (b.plana && (b.susto > .15 || b.sobe > .7)) { b.plana = false; b.troca = 1 + R(); }
          b.forca += ((b.plana ? 0 : clamp(.85 + b.sobe * .16 + b.susto * .3, .55, 1.25)) - b.forca) * Math.min(1, h * 8); b.fase += h * (b.ritmo + clamp(b.sobe, -1, 2) * 1.6 + b.susto * 9);
        }
        // o corpo aponta para onde voa e se inclina para dentro da curva
        const incl = clamp(b.az * .07, -.5, .5); Fz.set(b.vx, b.sobe * .85, b.vz + b.vx * .22).normalize(); Fy.set(0, 1, .5 + incl).normalize(); Fx.crossVectors(Fy, Fz).normalize(); Fy.crossVectors(Fz, Fx); M.makeBasis(Fx, Fy, Fz); Q.setFromRotationMatrix(M);
        // a descida da asa é mais rápida que a subida; na subida a ponta dobra, e o corpo sobe quando a asa desce
        const fa = b.fase - .3 * Math.sin(b.fase), as = Math.sin(fa), sub = Math.cos(fa), a1 = .15 + as * .74 * b.forca, dobra = .1 + b.forca * (sub > 0 ? sub * .75 : sub * .14), y = b.y - as * .035 * b.forca;
        aP.array.set([b.x, y, b.z, b.e], i * 4); aQ.array.set([Q.x, Q.y, Q.z, Q.w], i * 4); aB.array.set([a1, dobra], i * 2);
        if (i % 9 === 0) { const j = i / 9; rP.array.set([b.x, y, b.z, b.e], j * 4); rQ.array.set([Q.x, Q.y, Q.z, Q.w], j * 4); }
      }
      aP.needsUpdate = aQ.needsUpdate = aB.needsUpdate = rP.needsUpdate = rQ.needsUpdate = true;
    }, B
  };
}
