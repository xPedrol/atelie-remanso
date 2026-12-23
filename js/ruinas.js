// O Olimpo ao fundo: colunas, templos e casinhas de mármore, sumindo na névoa conforme se afastam.
import * as THREE from 'three';
import { clamp } from './tinta.js';
const V3 = (x, y, z) => new THREE.Vector3(x, y, z), F = 9 * Math.PI / 180;
export function lente(c, asp, alt, x, y, sobe = .3, gira = 0) { const d = alt / 2 / Math.tan(F); c.fov = 18; c.aspect = asp; c.position.set(x + d * Math.cos(sobe) * Math.sin(gira), y + d * Math.sin(sobe), d * Math.cos(sobe) * Math.cos(gira)); c.near = Math.max(1, d - 8); c.far = d + 24; c.lookAt(x, y, 0); c.updateProjectionMatrix(); return d; }

export function fazRuinas(des, G, { quieto }) {
  /** itens: [modelo, x (fração da meia tela), y, z, escala, giro] */
  function paisagem(itens, raio) {
    const cena = new THREE.Scene(), camera = new THREE.PerspectiveCamera(), luz = des.luz(V3(0, 1, -1), raio, 2048), mat = des.cartum(luz), O = itens.map(q => { const m = new THREE.Mesh(G[q[0]], mat); m.frustumCulled = false; m.rotation.y = q[5] || 0; cena.add(m); return m; }), chao = des.chao(luz, 0, 60); cena.add(chao); des.cenas.push([cena, camera]); let wAnt = 0;
    return (W, k, extra) => { const mudou = Math.abs(W - wAnt) > .01; wAnt = W; if (mudou) itens.forEach((q, i) => { O[i].position.set(q[1] * W / 2, q[2], q[3]); O[i].scale.setScalar(q[4] * k); }); return { cena, camera, luz, sombra: mudou, ...extra }; };
  }
  const pg = paisagem([['col_inteira', -.86, 0, -.6, 1, .5], ['col_quebrada', -.6, 0, .9, .95, 0], ['col_inteira', -.5, 0, -4.4, 1, 0], ['col_quebrada', .5, 0, -4.2, 1.05, 2.2], ['col_caida', .62, 0, 1.1, .9, -.2], ['col_inteira', .9, 0, -.8, 1, -.7]], 8);
  const pm = paisagem([['casas', -.76, 0, -1.6, 1.0, .35], ['tholos', .78, 0, -2.2, 1.0, 0], ['col_toco', -.36, 0, -.4, .8, 0], ['col_quebrada', .44, 0, -5, 1, 0], ['col_inteira', -.3, 0, -6.4, 1.05, 0], ['col_inteira', .16, 0, -6.4, 1.05, 0]], 8);
  // peças soltas ao lado dos textos
  const VISTA = { templo: [4.6, 1.3, .2, 7], casas: [3.7, 1.05, .24, 6, -.4], col_toco: [2.1, .52, .24, 4], col_caida: [2.5, .5, .26, 5], arco: [4.4, 1.8, .16, 6] }, soltas = {};
  return {
    gota({ asp, olhar }) { const alt = asp < .9 ? 7 : 5, W = alt * asp, c = pg(W, asp < .9 ? .8 : 1), d = lente(c.camera, asp, alt, olhar.x * .3, asp < .9 ? 2.4 : 2.02, .13); des.render(c.cena, c.camera, c.luz, { sombra: c.sombra, nevoa: [d - 1.5, d + 8, .74], fino: .72 }); },
    mistura({ asp, olhar }) { const alt = asp < .9 ? 8 : 5.6, W = alt * asp, c = pm(W, asp < .9 ? .75 : 1), d = lente(c.camera, asp, alt, olhar.x * .35, asp < .9 ? 2.6 : 1.75, .13); des.render(c.cena, c.camera, c.luz, { sombra: c.sombra, nevoa: [d - 8, d + 4, .84], fino: .72 }); },
    peca(nome, { asp, olhar, passa, fx, fy }) {
      const [alt, y, sobe, raio, x = 0] = VISTA[nome], s = soltas[nome] ??= (() => { const cena = new THREE.Scene(), luz = des.luz(V3(0, 1, 0), raio, 1024), m = new THREE.Mesh(G[nome], des.cartum(luz)); m.frustumCulled = false; cena.add(m, des.chao(luz, 0, 40)); return { cena, luz, camera: new THREE.PerspectiveCamera(), a: 0 }; })();
      const alvo = quieto ? .3 : .3 + olhar.x * -.45 + (passa - .5) * .7; s.a += (alvo - s.a) * .08; if (quieto) s.a = alvo; const d = lente(s.camera, asp, alt * Math.max(1, 1.15 / asp), x, y, sobe, clamp(s.a, -.9, 1)); des.render(s.cena, s.camera, s.luz, { sombra: false, nevoa: [d - 6, d + 9, .5], fx, fy });
    }
  };
}
