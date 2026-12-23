// Coreografia. Cada seção com tinta é uma "cena" desenhada na janela da própria seção, num canvas só.
import * as THREE from 'three';
import { clamp, smooth, lerp, hex, faixa, sorte, Passe } from './tinta.js';
const CAM = new THREE.OrthographicCamera();
import { Desenho, malhas } from './desenho.js';
import { fazRuinas } from './ruinas.js';
import { fazPatio } from './patio.js';
import { fazUsada, fazDemao } from './usada.js';
import { fazEstudio } from './estudio.js';
import { fazAbertura, fazGota, fazMistura, fazEstudos, CORES } from './manchas.js';
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const url = new URLSearchParams(location.search), TESTE = url.has('teste'), quieto = matchMedia('(prefers-reduced-motion: reduce)').matches || url.has('quieto'), toque = matchMedia('(hover: none)').matches, baixo = innerWidth < 760 || (navigator.hardwareConcurrency || 8) <= 4;
const corpo = document.body, raiz = document.documentElement; if (quieto) raiz.classList.add('quieto');

// ---------------------------------------------------------------- turmas e reserva
const TURMAS = [['Terça', '19h às 22h', 'Óleo para começar', 'R$ 120', '#F8D9D0'], ['Quarta', '15h às 17h', 'Guache e cor', 'R$ 90', '#FBE9B4'], ['Quinta', '19h às 21h', 'Aquarela', 'R$ 90', '#CFE0FA'], ['Sexta', '16h às 19h', 'Cerâmica e esmalte', 'R$ 140', '#DDD6F6'], ['Sábado', '9h às 12h', 'Pintura à beira do riacho', 'R$ 110', '#D3E6CC']];
const sel = $('.reserva select'); $('.turmas').innerHTML = TURMAS.map(([d, h, n, p, c], i) => `<li><button type="button" data-reserva="${i}" style="--tinta:${c};--f:var(--f${i})" aria-label="Reservar ${n}, ${d}, ${h}, ${p}"><span class="quando">${d}<br>${h}</span><span class="nome">${n}</span><span class="preco">${p}</span></button></li>`).join('');
sel.innerHTML = '<option value="experimental">Aula experimental, R$ 45</option>' + TURMAS.map(([d, h, n, p], i) => `<option value="${i}">${n}, ${d.toLowerCase()} ${h.split(' ')[0]}, ${p}</option>`).join('');
const dlg = $('.reserva'), form = $('form', dlg), feito = $('.feito', dlg);
document.addEventListener('click', e => {
  const b = e.target.closest('[data-reserva]'); if (b) { form.hidden = false; feito.hidden = true; $('.erro').textContent = ''; sel.value = b.dataset.reserva; dlg.showModal(); lenis?.stop(); }
  if (e.target.closest('[data-fecha]') || e.target === dlg) dlg.close();
  const a = e.target.closest('a[href^="#"]'); if (a) { e.preventDefault(); const f = $(a.hash), y = a.hash === '#abertura' ? 0 : f.getBoundingClientRect().top + scrollY; lenis ? lenis.scrollTo(y, { duration: 2.2, force: true }) : scrollTo(0, y); f.tabIndex = -1; f.focus({ preventScroll: true }); }
});
dlg.addEventListener('close', () => lenis?.start());
form.addEventListener('submit', e => { e.preventDefault(); const { nome, contato } = form.elements, er = $('.erro'); if (!nome.value.trim()) { er.textContent = 'Escreva seu nome para a reserva.'; return nome.focus(); } if (contato.value.trim().length < 5) { er.textContent = 'Escreva um WhatsApp ou e-mail para a resposta.'; return contato.focus(); }
  form.hidden = true; feito.hidden = false; $('h2', feito).textContent = `Reservado, ${nome.value.trim().split(' ')[0]}`; $('p', feito).textContent = `${sel.selectedOptions[0].textContent}. Num ateliê de verdade, a confirmação chegaria no contato que você deixou.`; $('h2', feito).focus(); form.reset(); });

// ---------------------------------------------------------------- rolagem e medidas
let lenis = null; if (window.Lenis && !quieto && !toque) lenis = new Lenis({ lerp: .075, wheelMultiplier: .9, infinite: true });
const SEC = Object.fromEntries($$('[data-sec]').map(e => [e.dataset.sec, e])), GEO = {}; let VH = innerHeight, W = innerWidth, FIM = 1, LI = [], EST = [], RUI = [];
function mede() { VH = $('.sonda').offsetHeight || innerHeight; W = raiz.clientWidth; for (const k in SEC) { const r = SEC[k].getBoundingClientRect(); GEO[k] = { y: r.top + scrollY, h: r.height, pino: SEC[k].classList.contains('pino') }; } LI = $$('.turmas li').map(l => ({ b: $('button', l), y: l.getBoundingClientRect().top + scrollY })); EST = $$('.estudo').map(l => { const r = l.getBoundingClientRect(); return { x: r.left, y: r.top + scrollY, s: r.width }; }); RUI = $$('.ruina').map(l => { const r = l.getBoundingClientRect(); return { n: l.dataset.r, x: r.left, y: r.top + scrollY, w: r.width, h: r.height }; }); FIM = raiz.scrollHeight - innerHeight; }
const prog = k => { const g = GEO[k]; return clamp((scrollY - g.y) / Math.max(1, g.h - VH)); };
const topoDe = k => { const g = GEO[k], a = g.y - scrollY; return a > 0 ? a : Math.min(0, a + g.h - VH); };   // onde a janela da seção está na tela
const LAST = new WeakMap(); function poe(el, p, v) { let m = LAST.get(el); if (!m) LAST.set(el, m = {}); if (m[p] === v) return; m[p] = v; p.startsWith('--') ? el.style.setProperty(p, v) : el.style[p] = v; }

async function pinceis() {
  const v = { '--faixa': [420, 40, 3, .2], '--faixa-b': [520, 110, 5, .22], '--f0': [1700, 170, 21, .55], '--f1': [1700, 170, 22, .8], '--f2': [1700, 170, 23, .6], '--f3': [1700, 170, 24, .9], '--f4': [1700, 170, 25, .7] };
  await Promise.all(Object.entries(v).map(async ([k, a]) => raiz.style.setProperty(k, `url(${await faixa(...a)})`)));
  const l = document.createElement('canvas'); l.width = l.height = 420; const g = l.getContext('2d'), im = g.createImageData(420, 420), R = sorte(5), fx = Array.from({ length: 105 }, () => R()), fy = Array.from({ length: 105 }, () => R());
  for (let y = 0; y < 420; y++) for (let x = 0; x < 420; x++) { const a = x >> 2, b = y >> 2, u = (x % 4) / 4, w = (y % 4) / 4; const f = (a + b) % 2 ? Math.sin(u * Math.PI) * (.72 + .28 * Math.sin(w * Math.PI)) * (.86 + .28 * fx[a]) : Math.sin(w * Math.PI) * (.72 + .28 * Math.sin(u * Math.PI)) * (.86 + .28 * fy[b]); const t = 226 + 24 * f + (R() - .5) * 6, i = (y * 420 + x) * 4; im.data[i] = t * .992; im.data[i + 1] = t * .996; im.data[i + 2] = t * 1.006; im.data[i + 3] = 255; } g.putImageData(im, 0, 0); raiz.style.setProperty('--linho', `url(${l.toDataURL('image/png')})`);
}

// ---------------------------------------------------------------- palco
const TEMPO = {}; let G = null; const olhar = { x: 0, y: 0, ax: 0, ay: 0 }, rato = { x: 0, y: 0, em: false, b: false }, carga = v => $('.carga').style.setProperty('--c', v), PALC = Object.values(CORES).map(hex);
async function palco() {
  const cv = $('#gl'), r = new THREE.WebGLRenderer({ canvas: cv, antialias: false, alpha: true, powerPreference: 'high-performance' }); r.outputColorSpace = THREE.LinearSRGBColorSpace; r.setClearColor(0, 0); r.autoClear = false; let dpr = Math.min(devicePixelRatio, baixo ? 1.7 : 2), H = 0, asp = 1;
  carga(.15); const des = new Desenho(r, baixo), op = { baixo, quieto, olimpo: await malhas('olimpo') }, rui = fazRuinas(des, op.olimpo.G, op), pat = await fazPatio(r, des, op); carga(.5); const est = await fazEstudio(r, des, op); carga(.7); const ab = fazAbertura(r, op), go = fazGota(r), mi = fazMistura(r, op), es = await fazEstudos(r, op), fi = fazDemao(r, des), us = fazUsada(r, des), cvU = $('.usada'), cvP = $('.largado'); let usaEm = 0, usaTam = ''; carga(.9);
  function tamanho() { W = raiz.clientWidth; H = cv.clientHeight || innerHeight; mede(); asp = W / VH; r.setPixelRatio(dpr); r.setSize(W, H, false); des.tam(W, VH, dpr); ab.tam(asp); mi.tam(asp); layout(); if (usaTam && usaTam !== W + 'x' + VH) usaEm = T + .25; }
  // a tela usada do final é desenhada uma vez só e copiada para trás do texto
  function usada() { usaEm = 0; usaTam = W + 'x' + VH; const w = Math.round(W * dpr), h = Math.round(VH * dpr); for (const [c, faz] of [[cvU, 'marcas'], [cvP, 'pincel']]) { janela(0, 0, W, VH); r.setRenderTarget(null); r.clear(true, true, false); us[faz](asp, W, VH); c.width = w; c.height = h; c.getContext('2d').drawImage(cv, 0, 0, w, h, 0, 0, w, h); } r.setScissorTest(false); r.clear(true, true, false); }
  const ret = () => asp < .9; let passo = .62, passoM = .3;
  function layout() { passo = ret() ? 1 : .62; passoM = ret() ? 1 : Math.min(.31, 1.05 / asp * .5 + .02); poe(raiz, '--passo', passo * W + 'px'); poe(raiz, '--passo-m', passoM * W + 'px'); const a = $('.area-tela').style; if (ret()) { a.left = 0; a.width = '100%'; a.top = '8%'; a.height = '46%'; } else { a.left = '42%'; a.right = 0; a.top = 0; a.bottom = 0; } }

  // ---------- sua vez ----------
  const vez = est.vez, TEC = [['oleo', 'Óleo'], ['aquarela', 'Aquarela'], ['guache', 'Guache'], ['respingo', 'Respingo']], PIG = [['Azul do riacho', CORES.riacho], ['Azul da noite', '#24355F'], ['Ouro do sol', CORES.sol], ['Verde de oliveira', CORES.oliveira], ['Verde do cipreste', '#3F6B55'], ['Coral da alvorada', CORES.alvorada], ['Barro', '#A9573F'], ['Lilás da glicínia', CORES.glicinia], ['Rosa de nuvem', '#F6CFD8'], ['Cinza de pedra', '#9AA5BD'], ['Branco', '#FFFFFF']];
  const cT = $('.tecs'), cC = $('.cores'), aviso = $('.aviso'); cT.innerHTML = TEC.map(([k, n], i) => `<button type="button" role="radio" aria-checked="${!i}" tabindex="${i ? -1 : 0}" data-k="${k}">${n}</button>`).join(''); cC.innerHTML = PIG.map(([n, c], i) => `<button type="button" role="radio" aria-checked="${!i}" tabindex="${i ? -1 : 0}" aria-label="${n}" title="${n}" style="--c:${c}" data-c="${c}"></button>`).join('') + '<label title="Outra cor"><input type="color" value="#3f6fc6" aria-label="Outra cor"></label>';
  const marca = (g, b) => $$('[role=radio]', g).forEach(x => { x.setAttribute('aria-checked', x === b); x.tabIndex = x === b || (!b && x === $('[role=radio]', g)) ? 0 : -1; }), usa = c => { vez.est.cor = hex(c); vez.pin?.(vez.est.cor); };
  cT.addEventListener('click', e => { const b = e.target.closest('button'); if (b) { marca(cT, b); vez.est.tec = b.dataset.k; } }); cC.addEventListener('click', e => { const b = e.target.closest('button'); if (b) { marca(cC, b); usa(b.dataset.c); } }); $('.cores input').addEventListener('input', e => { marca(cC, null); usa(e.target.value); $('.cores label').style.setProperty('--c', e.target.value); });
  for (const g of [cT, cC]) g.addEventListener('keydown', e => { const d = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key], l = $$('[role=radio]', g), i = l.indexOf(document.activeElement); if (!d || i < 0) return; e.preventDefault(); const n = l[(i + d + l.length) % l.length]; n.focus(); n.click(); });
  $('.tamanho input').addEventListener('input', e => vez.est.tam = e.target.value / 100);
  $('.acoes-tela').addEventListener('click', async e => { const a = e.target.closest('button')?.dataset.a; if (a === 'desfaz') aviso.textContent = vez.desfaz() ? '' : 'Não há nada para desfazer.'; if (a === 'nova') { vez.nova(); aviso.textContent = 'Tela nova. Dá para desfazer.'; } if (a === 'baixa') { const b = await vez.baixa(), l = document.createElement('a'); l.href = URL.createObjectURL(b); l.download = 'minha-pintura-no-remanso.png'; l.click(); setTimeout(() => URL.revokeObjectURL(l.href), 4000); aviso.textContent = 'Pintura baixada.'; } });
  const area = $('.area-tela'); const na = e => { const ty = topoDe('vez'); return vez.acerta(e.clientX / W * 2 - 1, 1 - (e.clientY - ty) / VH * 2); }; let pintando = false;
  area.addEventListener('pointerdown', e => { if (e.button) return; const h = na(e); if (!h) return; e.preventDefault(); area.setPointerCapture(e.pointerId); pintando = true; aviso.textContent = ''; vez.comeca(h); }); area.addEventListener('pointermove', e => { if (!pintando) return; for (const q of e.getCoalescedEvents?.() || [e]) { const h = na(q); if (h) vez.ponto(h); else vez.solta(); } }); for (const n of ['pointerup', 'pointercancel']) area.addEventListener(n, () => { pintando = false; vez.solta(); });

  // ---------- mistura ----------
  const poc = $('.pocas'), NOM = { riacho: 'Azul do riacho', sol: 'Ouro do sol', oliveira: 'Verde de oliveira', alvorada: 'Coral da alvorada', glicinia: 'Lilás da glicínia' }, MIX = { 'riacho+sol': 'verde de mata', 'riacho+oliveira': 'verde de água funda', 'riacho+alvorada': 'cinza de tempestade', 'riacho+glicinia': 'azul de fim de tarde', 'sol+oliveira': 'verde de broto', 'sol+alvorada': 'laranja de caqui', 'sol+glicinia': 'areia', 'oliveira+alvorada': 'terra molhada', 'oliveira+glicinia': 'cinza de lavanda', 'alvorada+glicinia': 'rosa de flor seca' };
  mi.nomeia(mi.B.map(b => NOM[b.n])); poc.setAttribute('role', 'img'); poc.setAttribute('aria-label', 'Cinco poças de tinta: ' + mi.B.map(b => NOM[b.n].toLowerCase()).join(', ')); const resp = $('.mist-r'); let ultPar = '-'; const nm = e => { const ty = topoDe('mistura'); return [(e.clientX / W - .5) * asp, .5 - (e.clientY - ty) / VH]; };
  poc.addEventListener('pointerdown', e => { if (mi.pega(...nm(e))) { poc.setPointerCapture(e.pointerId); e.preventDefault(); poc.style.cursor = 'grabbing'; } }); poc.addEventListener('pointermove', e => { const q = nm(e); mi.levando ? mi.leva(...q) : poc.style.cursor = mi.sobre(...q) ? 'grab' : ''; }); for (const n of ['pointerup', 'pointercancel']) poc.addEventListener(n, () => { mi.solta(); poc.style.cursor = ''; }); poc.addEventListener('touchmove', e => { if (mi.levando) e.preventDefault(); }, { passive: false });

  // ---------- mouse geral ----------
  let ic = 0, andou = 0, px = null, yAnt = 0; const naTela = (e, k) => [e.clientX / W, 1 - (e.clientY - topoDe(k)) / VH];
  addEventListener('pointermove', e => { rato.x = e.clientX; rato.y = e.clientY; rato.em = e.pointerType !== 'touch'; olhar.ax = e.clientX / W * 2 - 1; olhar.ay = e.clientY / H * 2 - 1; andou += Math.hypot(e.movementX || 0, e.movementY || 0); if (andou > 620) { andou = 0; ic = (ic + 1) % 5; } if (Math.abs(topoDe('abertura')) < VH * .8 && !quieto && e.pointerType !== 'touch' && !e.target.closest?.('button,a,dialog')) ab.pinta(...naTela(e, 'abertura'), PALC[ic]); if (px === null && Math.abs(topoDe('patio')) < 4 && Math.hypot(e.movementX || 0, e.movementY || 0) > 0) pat.toca(e.clientX / W * 2 - 1, 1 - (e.clientY - topoDe('patio')) / VH * 2, PALC[ic]); }, { passive: true });
  SEC.abertura.addEventListener('click', e => { ab.respinga(...naTela(e, 'abertura'), PALC[ic = (ic + 1) % 5]); }); document.addEventListener('pointerleave', () => rato.em = false);
  const gir = $('.girar'), gg = pat.gira; let andouG = 0; gir.addEventListener('pointerdown', e => { px = e.clientX; andouG = 0; gir.setPointerCapture(e.pointerId); gg.sel = true; gg.v = 0; }); gir.addEventListener('pointermove', e => { if (px === null) return; const d = -(e.clientX - px) / W * 2.8; andouG += Math.abs(e.clientX - px); gg.a = clamp(gg.a + d, -.75, .6); gg.v = d * 30; px = e.clientX; $('.patio-d').classList.add('usado'); gir.setAttribute('aria-valuenow', Math.round(gg.a * 57)); }); for (const n of ['pointerup', 'pointercancel']) gir.addEventListener(n, e => { if (n === 'pointerup' && px !== null && andouG < 7) pat.clica(e.clientX / W * 2 - 1, 1 - (e.clientY - topoDe('patio')) / VH * 2, PALC[ic = (ic + 1) % 5]); px = null; gg.sel = false; }); gir.addEventListener('keydown', e => { const d = { ArrowLeft: .14, ArrowRight: -.14 }[e.key]; if (d) { e.preventDefault(); gg.a = clamp(gg.a + d, -.75, .6); gir.setAttribute('aria-valuenow', Math.round(gg.a * 57)); } });

  $$('.estudo').forEach((el, i) => { let ux = null, uy = 0; const f = e => { if (quieto) return; const b = el.getBoundingClientRect(), x = (e.clientX - b.left) / b.width, y = 1 - (e.clientY - b.top) / b.height; if (ux !== null) es.mexe(es.E[i], x, y, clamp(x - ux, -.12, .12), clamp(y - uy, -.12, .12)); ux = x; uy = y; }; el.addEventListener('pointermove', f, { passive: true }); el.addEventListener('pointerdown', f, { passive: true }); for (const n of ['pointerleave', 'pointercancel']) el.addEventListener(n, () => { ux = null; es.solta(es.E[i]); }); });
  const noNdc = ty => rato.em && rato.y > ty && rato.y < ty + VH ? { x: rato.x / W * 2 - 1, y: 1 - (rato.y - ty) / VH * 2 } : null;
  tamanho(); addEventListener('resize', tamanho); const gotaT = $('.gota-texto'), tB = $('#bancada .trilho'), tM = $('.trilho-m'), mestres = $$('.mestre'); let T = 0;
  const cenas = {
    abertura: a => ab.desenha(a),
    gota: a => { gotaT.classList.toggle('on', quieto || a.p > .46); rui.gota(a); go.desenha({ ...a, p: quieto ? 1 : clamp(a.p / .82) }); },
    patio: a => { const m = px === null && !quieto ? noNdc(a.ty) : null; m ? pat.aponta(m.x, m.y) : pat.aponta(null); pat.desenha(a); },
    vez: a => vez.desenha({ ...a, mouse: rato.em || pintando ? { x: rato.x / W * 2 - 1, y: 1 - (rato.y - a.ty) / VH * 2, b: pintando } : null }),
    mistura: a => { const p = clamp((scrollY - GEO.mistura.y + VH * .35) / (VH * .9)), par = (rui.mistura(a), mi.desenha({ ...a, p })); const k = par ? `${par.a.n}+${par.b.n}` : ''; if (k !== ultPar) { ultPar = k; if (!par) resp.textContent = resp.dataset.vazio; else { const c = `rgb(${par.c.map(v => Math.round(v * 255))})`; resp.innerHTML = `<i style="--c:${c}"></i>${NOM[par.a.n]} com ${NOM[par.b.n].toLowerCase()} dá <b>${MIX[k]}</b>.`; } } },
    bancada: a => { const m = (1 - passo) / 2, x = smooth(0, 1, clamp((a.p - .04) / .92)) * .35 + clamp((a.p - .04) / .92) * .65, xs = x * 4 * passo; poe(tB, 'transform', `translate3d(${((m - xs) * W).toFixed(1)}px,0,0)`); est.banc.desenha({ ...a, passo, x: xs, mouse: quieto ? null : noNdc(a.ty) }); },
    mestres: a => { const x = ret() ? clamp((a.p - .06) / .88) * 2 : passoM, xt = ret() ? -x : .5 - passoM * 1.5, n = ret() ? [-.05, .3, .66] : [.04, .28, .52]; poe(tM, 'transform', `translate3d(${(xt * W).toFixed(1)}px,0,0)`); mestres.forEach((m, i) => m.classList.toggle('on', quieto || a.p > n[i] + .1)); est.mest.desenha({ ...a, passo: passoM, x, n }); },
    branco: a => { const c = quieto ? 0 : clamp((a.p - .2) / .78), g = quieto ? 0 : smooth(.05, .3, a.p) ** 1.5 * us.sai * VH; poe(cvP, 'transform', `translate3d(${g.toFixed(1)}px,${(-g * .4).toFixed(1)}px,0)`); if (c > 0) fi.desenha({ ...a, cai: c }); }
  };
  function janela(x, y, w, h) { r.setViewport(x, H - y - h, w, h); r.setScissor(x, H - y - h, w, h); r.setScissorTest(true); }
  function quadro(dt) {
    T += dt; des.t.value = T; if (usaEm && T > usaEm) usada(); const k = 1 - Math.exp(-dt * 3.2); olhar.x += ((quieto || toque ? 0 : olhar.ax) - olhar.x) * k; olhar.y += ((quieto || toque ? 0 : olhar.ay) - olhar.y) * k; const y = scrollY; if (!quieto && yAnt > FIM * .7 && y < VH) { ab.recomeca(); $$('#abertura .tela > *').forEach((e, i) => e.animate([{ opacity: 0, offset: 0 }], { duration: 1600, delay: 150 + i * 260, easing: 'cubic-bezier(.22,.7,.12,1)', fill: 'backwards' })); } yAnt = y; const em = Object.keys(SEC).findLast(s => y + VH * .5 >= GEO[s].y) || 'abertura'; if (corpo.dataset.em !== em) corpo.dataset.em = em;
    for (const l of LI) poe(l.b, '--a', (quieto ? 1 : smooth(0, 1, (y + innerHeight * .98 - l.y) / (innerHeight * .42))).toFixed(3));
    r.setRenderTarget(null); r.setScissorTest(false); r.clear(true, true, false); let vivo = 0;
    for (const s in cenas) { const ty = topoDe(s); if (Math.abs(ty) >= VH || GEO[s].y - y > VH) continue; janela(0, ty, W, VH); r.info.reset?.(); const ini = TESTE && performance.now(); cenas[s]({ dt, T, p: prog(s), ty, asp, olhar }); if (TESTE && !(s in TEMPO)) { r.getContext().finish(); TEMPO[s] = Math.round(performance.now() - ini); } vivo++; }
    RUI.forEach(e => { const t = e.y - y; if (!e.w || t > H || t + e.h < 0) return; janela(e.x, t, e.w, e.h); rui.peca(e.n, { asp: e.w / e.h, olhar, passa: clamp((H - t) / (H + e.h)), fx: e.w / W, fy: e.h / VH }); vivo++; });
    EST.forEach((e, i) => { const t = e.y - y; if (t > H || t + e.s < 0) return; janela(e.x, t, e.s, e.s); es.desenha(es.E[i], (H * .92 - t) / (H * .72), dt); vivo++; }); r.setScissorTest(false); return vivo;
  }
  async function aquece() { des.cenas.forEach(([c, k]) => r.compile(c, k)); Passe.todos.forEach(p => r.compile(p.c, CAM)); const o = { dt: .016, T: 0, p: .5, ty: 0, asp, olhar }; let n = 0; for (const s in cenas) { janela(0, H - 4, 4, 4); cenas[s](o); carga(.9 + .1 * ++n / 9); await new Promise(k => setTimeout(k, 0)); } janela(0, H - 4, 4, 4); es.E.forEach(e => es.desenha(e, 0, 0)); for (const e of RUI) rui.peca(e.n, { asp: 1.4, olhar, passa: .5, fx: .1, fy: .1 }); r.setScissorTest(false); r.clear(true, true, false); usada(); ab.recomeca(); }
  return { aquece, quadro, r, get dpr() { return dpr; }, qualidade(v) { dpr = v; tamanho(); }, pat, est, mi, es, ab };
}

// ---------------------------------------------------------------- laço
let ult = performance.now(), nf = 0, tf = 0;
function laco(t) {
  requestAnimationFrame(laco); const real = t - ult, dt = Math.min(real / 1000, .05); ult = t; lenis?.raf(t); if (document.hidden || !G) return; const v = G.quadro(dt);
  if (!quieto && !lenis && scrollY >= FIM - 1) scrollTo(0, 1); else if (lenis && !lenis.isScrolling && scrollY >= FIM - 1) lenis.scrollTo(0, { immediate: true, force: true });
  if (v && real < 200 && !TESTE) { nf++; tf += real; if (nf === 90) { if (tf / nf > 24 && G.dpr > .8) G.qualidade(Math.max(.8, G.dpr * .78)); nf = tf = 0; } }
}
(async () => {
  await pinceis(); mede(); addEventListener('load', mede); new ResizeObserver(mede).observe(corpo);
  try { if (url.has('sem3d') || !document.createElement('canvas').getContext('webgl2')) throw 0; const g = await palco(); await g.aquece(); G = g; } catch (e) { if (e) console.error(e); corpo.classList.add('sem3d'); }
  await document.fonts.ready; window.__pronto = true; mede(); carga(1); setTimeout(() => { corpo.classList.remove('carregando'); mede(); }, quieto ? 0 : 500); requestAnimationFrame(laco);
  if (TESTE) window.__G = { G, TEMPO, SEC, GEO, prog, lenis, mede, topoDe, vai(k, p = 0) { mede(); const g = GEO[k], y = Math.min(FIM - 3, g.y + (g.h - VH) * p); lenis ? lenis.scrollTo(y, { immediate: true, force: true }) : scrollTo(0, y); } };
})();
