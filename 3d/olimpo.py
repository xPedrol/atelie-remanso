# Ruínas de mármore, templos, casinhas, a bancada e a pomba. Rodar: blender -b -P 3d/olimpo.py
import sys, os
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from base import *
PROJ = os.path.dirname(AQUI)
BR, SO, FU, ANIL, CEU = '#FFFFFF', '#E9EEF7', '#D5DEEE', '#3F6FC6', '#8FB0EE'
VERDES = ['#A9C79A', '#8FB58C', '#BFD8B8', '#7FA682']; LILAS = ['#A99BDD', '#C0B4EA', '#8F80CF']; ROSA = ['#F0A58F', '#F6CFD8', '#E98BA0']
TUDO = []
def sopa(n, j=.008):
    s = Sopa(n, j); TUDO.append(s); return s
esc = lambda l: R.choice(l)

# ---------------------------------------------------------------- peças de coluna
def fuste(S, z0, z1, r0, r1, M=None, nf=16, an=7, lascas=0, quebra=None, funda=.09):
    """tambor canelado; lascas = mordidas da erosão; quebra(a) = altura extra do topo partido"""
    L = [(R.uniform(0, TAU), R.uniform(z0, z1), R.uniform(.16, .34) * (r0 / .34), R.uniform(.5, 1) * funda * (r0 / .34)) for _ in range(lascas)]
    n = nf * 2; vs = []; marca = []
    for i in range(an + 1):
        t = i / an
        for k in range(n):
            a = TAU * k / n; topo = z1 + (quebra(a) if quebra else 0); z = z0 + (topo - z0) * t; r = r0 + (r1 - r0) * t + .025 * r0 * math.sin(math.pi * t); q = r * (1 if k % 2 == 0 else .9); m = 0
            for ca, cz, cr, cd in L:
                da = math.atan2(math.sin(a - ca), math.cos(a - ca)) * r; d = math.hypot(da, z - cz)
                if d < cr: q -= cd * (1 - d / cr) ** .6 * R.uniform(.8, 1.15); m = 1
            vs.append((q * math.cos(a), q * math.sin(a), z)); marca.append(m)
    fs = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(an) for k in range(n)]
    lisas = [f for f in fs if sum(marca[i] for i in f) < 2]; comidas = [f for f in fs if sum(marca[i] for i in f) >= 2]
    g = S.grupo; S.grupo = g if g is not None else 60 + S.n * 3
    S.add(vs, lisas, BR, M, jit=.006)
    if comidas: S.add(vs, comidas, '#EEF2F9', M, jit=.012)
    S.grupo = g; b = an * n; meio = [V(vs[b + k]) for k in range(n)]; zc = sum(p.z for p in meio) / n
    dentro = [(p.x * .5, p.y * .5, zc + (p.z - zc) * .5 + (R.uniform(-.09, .05) * r0 / .34 if quebra else 0)) for p in meio]
    S.add([*meio, *dentro, (0, 0, zc - (.05 if quebra else 0))], [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [(n + k, n + (k + 1) % n, 2 * n) for k in range(n)], SO if quebra else BR, M, jit=.05 if quebra else .005)
    S.add([vs[k] for k in range(n)], [tuple(reversed(range(n)))], SO, M)
def base_col(S, r, M=None, seg=24):
    M = M or Matrix(); caixa(S, BR, (r * 2.9, r * 2.9, r * .36), M @ T(0, 0, r * .18), r * .03)
    torno(S, BR, [(r * 1.36, r * .36), (r * 1.42, r * .47), (r * 1.36, r * .58), (r * 1.16, r * .62), (r * 1.14, r * .7), (r * 1.24, r * .76), (r * 1.2, r * .86), (r * 1.0, r * .9)], seg, M); return r * .9
def capitel(S, r, M):
    """jônico: duas volutas, uma almofada e o ábaco"""
    torno(S, BR, [(r, 0), (r * 1.06, r * .05), (r * 1.06, r * .12), (r * 1.3, r * .34), (r * 1.3, r * .4)], 24, M)
    for s in (-1, 1):
        torno(S, BR, [(r * .4, -r * 1.02), (r * .3, -r * .5), (r * .3, r * .5), (r * .4, r * 1.02)], 14, M @ T(s * r * 1.32, 0, r * .3) @ RX(math.pi / 2))
        for f in (-1, 1):
            q = [(s * (r * 1.32 + (r * .43 * (1 - k / 26)) * math.cos(-s * 0 + 1.57 + k * .52)), f * r * 1.05, r * .3 + r * .43 * (1 - k / 26) * math.sin(1.57 + k * .52)) for k in range(24)]; tubo(S, SO, [M @ V(p) for p in q] if False else q, r * .055, 4, M)
    caixa(S, BR, (r * 2.7, r * 2.1, r * .2), M @ T(0, 0, r * .62), r * .03); caixa(S, BR, (r * 2.95, r * 2.4, r * .13), M @ T(0, 0, r * .78), r * .03); return r * .85
def racha(S, r, z, a, L=.7, M=None):
    p = [];
    for k in range(6): p.append((math.cos(a) * r, math.sin(a) * r, z)); z -= L / 6; a += R.uniform(-.16, .16)
    tubo(S, '#B4C0D8', p, [.004, .009, .011, .009, .007, .002], 4, M)
def cacos(S, n, x0, x1, y0, y1, q=.12):
    for _ in range(n): t = R.uniform(.35, 1) * q; bola(S, esc([BR, SO, BR]), (t * R.uniform(.8, 1.4), t, t * .7), T(R.uniform(x0, x1), R.uniform(y0, y1), t * .45) @ RZ(R.uniform(0, 6)), 1, .22)
def capim(S, x, y, n=9, h=.2):
    S.grupo = 21
    for _ in range(n): a = R.uniform(0, TAU); lamina(S, esc(VERDES), (x + R.uniform(-.08, .08), y + R.uniform(-.08, .08), 0), (math.cos(a), math.sin(a), 0), h * R.uniform(.6, 1.2), .014)
    S.grupo = None
def hera(S, r, z0, z1, a0, voltas, M=None, dens=30, flor=0):
    """trepadeira em espiral pela coluna"""
    M = M or Matrix(); P = [M @ V(((r + .03) * math.cos(a0 + voltas * TAU * k / 40), (r + .03) * math.sin(a0 + voltas * TAU * k / 40), z0 + (z1 - z0) * k / 40 + .05 * math.sin(k * .7))) for k in range(41)]
    tubo(S, '#B7A78F', P, [.016 - .010 * k / 40 for k in range(41)], 5); eixo = M @ V((0, 0, 0)); S.grupo = 23
    for k in range(int(dens * voltas * 2)):
        i = R.randrange(1, 40); p = P[i]; c = M @ V((0, 0, (M.inverted() @ p).z)); n = (p - c).normalized(); t = (P[i + 1] - P[i - 1]).normalized(); d = t * R.uniform(-.6, .8) + n * .35 + t.cross(n) * R.uniform(-1, 1) + V((0, 0, -.35))
        folha(S, esc(VERDES), p, d, n, R.uniform(.1, .17), .72)
    S.grupo = 25
    for _ in range(flor):
        i = R.randrange(8, 41); p = P[i]; c = M @ V((0, 0, (M.inverted() @ p).z)); n = (p - c).normalized()
        for j in range(7): bola(S, esc(LILAS), .05 * (1 - j / 9), T(*(p + n * .06 + V((R.uniform(-.03, .03), R.uniform(-.03, .03), -.05 * j)))), 1, .1)
    S.grupo = None

# ---------------------------------------------------------------- colunas
S = sopa('col_inteira'); z = base_col(S, .34)
for i, (a, b) in enumerate([(z, 1.45), (1.455, 2.6), (2.605, 3.7)]): S.grupo = 61 + i * 7; fuste(S, a, b, .33 - .018 * i, .312 - .018 * i, lascas=[3, 2, 1][i])
S.grupo = None; capitel(S, .285, T(0, 0, 3.7)); racha(S, .315, 2.35, -1.2); capim(S, .45, -.35); hera(S, .32, .3, 2.7, -2.4, 1.6, flor=5)
S = sopa('col_quebrada'); z = base_col(S, .34); S.grupo = 61; fuste(S, z, 1.4, .33, .315, lascas=3); S.grupo = 68
fuste(S, 1.405, 2.25, .315, .3, lascas=2, an=6, quebra=lambda a: .42 * math.cos(a - 2.3) + .1 * math.sin(a * 5) + .07 * math.sin(a * 11)); S.grupo = None
racha(S, .32, 1.9, -1.0, .9); cacos(S, 7, .4, 1.1, -.6, .4, .15); capim(S, -.46, -.3, 12); capim(S, .5, -.42, 7, .15)
S = sopa('col_toco'); z = base_col(S, .34); S.grupo = 61; fuste(S, z, .9, .33, .318, lascas=3, an=5, quebra=lambda a: .2 * math.cos(a - .6) + .08 * math.sin(a * 4) + .05 * math.sin(a * 9)); S.grupo = None
hera(S, .33, .15, .95, .4, .9, flor=2); cacos(S, 5, -1.0, -.45, -.5, .3, .13); capim(S, .5, -.2, 12)
S = sopa('col_caida'); deit = lambda x, y, g, r: T(x, y, r) @ RZ(g) @ RY(math.pi / 2)
S.grupo = 61; fuste(S, -.55, .5, .33, .32, deit(-1.15, 0, .1, .33), lascas=3); S.grupo = 68; fuste(S, -.42, .42, .318, .31, deit(.1, .08, -.12, .32), lascas=2, quebra=lambda a: .16 * math.cos(a - 2) + .06 * math.sin(a * 5)); S.grupo = None
capitel(S, .29, T(1.25, -.1, .36) @ RZ(.5) @ RX(.25) @ RY(1.25)); cacos(S, 9, -.4, 1.9, -.8, -.3, .13); capim(S, -1.75, -.2, 12); capim(S, .7, -.4, 9); hera(S, .33, -.4, .45, 1, 1.1, deit(-1.15, 0, .1, .33))

# ---------------------------------------------------------------- arco em ruína
S = sopa('arco')
for sx, h in ((-1, 5), (1, 5)):
    for i in range(h): caixa(S, BR if i % 2 else SO, (.62 + R.uniform(-.02, .02), .6, .4), T(sx * 1.25, 0, .2 + i * .405) @ RZ(R.uniform(-.02, .02)), .03)
    caixa(S, BR, (.78, .74, .13), T(sx * 1.25, 0, 2.09), .025)
for i in range(13):
    if i in (8, 9, 10): continue
    a0, a1 = math.pi * i / 13, math.pi * (i + .97) / 13; ri, re = .95, 1.52
    if i == 7: re = 1.36
    p = [(q * math.cos(a), y, 2.16 + q * math.sin(a)) for y in (-.29, .29) for a, q in ((a0, ri), (a0, re), (a1, re), (a1, ri))]
    S.add(p, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], BR if i % 2 else SO)
cacos(S, 9, -1.0, .8, -.9, .2, .2); caixa(S, BR, (.5, .5, .4), T(-.35, -.35, .2) @ RZ(.5) @ RX(.2), .03); capim(S, 1.7, -.3, 12); capim(S, -1.7, -.3, 9)
hera(S, .4, .1, 2.2, 0, 1.1, T(1.25, 0, 0), flor=4)

# ---------------------------------------------------------------- templo pequeno, com o canto direito caído
def col_fina(S, x, y, z, h, r=.105, quebra=None):
    M = T(x, y, z); caixa(S, BR, (r * 2.7, r * 2.7, .05), M @ T(0, 0, .025)); torno(S, BR, [(r * 1.25, .05), (r * 1.25, .1), (r, .12)], 14, M); fuste(S, .12, h - .13, r, r * .86, M, nf=8, an=3, lascas=1, quebra=quebra)
    if not quebra: torno(S, BR, [(r * .86, h - .13), (r * 1.3, h - .06)], 14, M); caixa(S, BR, (r * 2.8, r * 2.8, .06), M @ T(0, 0, h - .03))
S = sopa('templo')
for i, (w, d) in enumerate([(3.7, 3.0), (3.4, 2.7), (3.1, 2.4)]): caixa(S, BR if i % 2 else SO, (w, d, .15), T(0, 0, .075 + i * .15), .015)
for x in (-1.3, -.43, .43): col_fina(S, x, -1.0, .45, 1.55)
col_fina(S, 1.3, -1.0, .45, 1.0, quebra=lambda a: .16 * math.cos(a - 1) + .05 * math.sin(a * 5))
for x in (-1.3, 1.3):
    for y in (-.25, .5, 1.0): col_fina(S, x, y, .45, 1.55)
caixa(S, SO, (1.9, 1.5, 1.5), T(0, .35, 1.2)); caixa(S, '#7E97CF', (.52, .04, 1.02), T(0, -.42, .97)); caixa(S, BR, (.66, .05, .09), T(0, -.43, 1.52))
caixa(S, BR, (2.32, .3, .16), T(-.42, -1.0, 2.08), .012); caixa(S, BR, (2.2, .26, .17), T(-.48, -1.0, 2.245), .008); caixa(S, BR, (.28, 2.2, .33), T(-1.3, .05, 2.165), .012); caixa(S, BR, (.28, 1.5, .33), T(1.3, .4, 2.165), .012); caixa(S, BR, (2.8, .28, .33), T(0, 1.02, 2.165), .012)
for i in range(7): caixa(S, CEU, (.11, .03, .15), T(-1.38 + i * .3, -1.14, 2.245))
fr = [(-1.62, 0), (.02, .66), (.36, .53), (.42, .36), (.62, .4), (.7, .16), (.86, .14), (.9, 0)]
def prisma(S, c, pts, y0, y1, M=None):
    n = len(pts); S.add([(x, y0, z) for x, z in pts] + [(x, y1, z) for x, z in pts], [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [((k + 1) % n, k, n + k, n + (k + 1) % n) for k in range(n)], c, M)
prisma(S, BR, fr, -1.2, -1.0, T(0, 0, 2.34)); caixa(S, BR, (3.3, .1, .06), T(-.35, -1.2, 2.36) @ SC(.77, 1, 1)); bola(S, '#F0C95C', (.13, .03, .13), T(-.05, -1.21, 2.62), 2)
prisma(S, SO, [(-1.72, -.03), (-1.72, .05), (.02, .76), (.02, .67)], -1.3, 1.3, T(0, 0, 2.34)); prisma(S, SO, [(.02, .67), (.02, .76), (1.72, .05), (1.72, -.03)], .1, 1.3, T(0, 0, 2.34))
for y in (-.95, -.5, -.05, .4, .85): tubo(S, FU, [(-1.72, y, 2.4), (.02, y, 3.11)], .025, 4)
cacos(S, 12, .7, 2.2, -1.9, -1.35, .2); caixa(S, BR, (.55, .3, .2), T(1.75, -1.75, .13) @ RZ(.6) @ RX(.25), .02); capim(S, -1.9, -1.55, 12); capim(S, 1.2, -1.7, 9)

# ---------------------------------------------------------------- templo redondo aberto
S = sopa('tholos')
for i, r in enumerate((1.75, 1.58, 1.41)): torno(S, BR if i % 2 else SO, [(r, i * .14), (r, i * .14 + .14)], 32)
for k in range(9):
    a = TAU * k / 9 - math.pi / 2 + .35; quebrada = k in (1, 2); col_fina(S, 1.2 * math.cos(a), 1.2 * math.sin(a), .42, [1.7, 1.15, .7][k if quebrada else 0], .1, (lambda a: .12 * math.cos(a) + .05 * math.sin(a * 5)) if quebrada else None)
def setor(S, c, r0, r1, z0, z1, a0, a1, n):
    p = [[(q * math.cos(a), q * math.sin(a), z) for q, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1))] for a in [a0 + (a1 - a0) * i / n for i in range(n + 1)]]; perfis(S, c, p)
b0 = -math.pi / 2 + .35 + TAU * 2.62 / 9; b1 = -math.pi / 2 + .35 + TAU * 9.25 / 9
setor(S, BR, 1.06, 1.34, 2.12, 2.3, b0, b1, 24); setor(S, SO, 1.09, 1.3, 2.3, 2.44, b0 + .06, b1 - .1, 24); setor(S, BR, 1.03, 1.42, 2.44, 2.53, b0 + .16, b1 - .16, 24)
for k in range(17): a = b0 + .2 + (b1 - b0 - .4) * k / 16; caixa(S, CEU, (.03, .1, .11), T(1.305 * math.cos(a), 1.305 * math.sin(a), 2.37) @ RZ(a))
torno(S, BR, [(.32, .42), (.32, .5), (.22, .54), (.2, .95), (.3, 1.0), (.3, 1.08)], 16); perfil_a = [(.0, 1.08), (.1, 1.08), (.12, 1.12), (.2, 1.3), (.19, 1.42), (.09, 1.55), (.08, 1.64), (.13, 1.68)]; torno(S, lambda p: ANIL if 1.27 < p.z < 1.36 else BR, perfil_a, 14)
cacos(S, 9, .7, 2.0, -2.0, -1.5, .18); capim(S, -1.7, -1.0, 12); hera(S, .11, .5, 2.1, 0, 2.4, T(1.2 * math.cos(-math.pi / 2 + .35), 1.2 * math.sin(-math.pi / 2 + .35), 0), 16, 3)

# ---------------------------------------------------------------- casinhas brancas do monte
S = sopa('casas', .006)
def porta_azul(M, w=.34, h=.72):
    n = 8; p = [(-w / 2, 0), (w / 2, 0), (w / 2, h - w / 2)] + [(w / 2 * math.cos(math.pi * k / n), h - w / 2 + w / 2 * math.sin(math.pi * k / n)) for k in range(1, n)] + [(-w / 2, h - w / 2)]
    prisma(S, SO, [(x * 1.28, z * 1.07) for x, z in p], -.035, .02, M); prisma(S, ANIL, p, -.05, .02, M); tubo(S, '#2F55A0', [(0, -.055, .02), (0, -.055, h - .03)], .008, 4, M)
def janelinha(M): caixa(S, SO, (.3, .05, .34), M); caixa(S, ANIL, (.2, .07, .24), M); caixa(S, BR, (.02, .08, .24), M); caixa(S, BR, (.36, .1, .04), M @ T(0, -.02, -.2))
caixa(S, BR, (1.7, 1.5, 1.35), T(-.3, .1, .675), .05); caixa(S, BR, (1.8, 1.6, .1), T(-.3, .1, 1.38), .03); caixa(S, BR, (1.2, 1.25, .95), T(1.1, .0, .475), .05); caixa(S, BR, (1.28, 1.33, .09), T(1.1, .0, .98), .03)
caixa(S, BR, (.95, .9, .8), T(-.75, .55, 1.8), .05); caixa(S, BR, (1.03, .98, .08), T(-.75, .55, 2.22), .03)
torno(S, BR, [(.62, 1.4), (.62, 1.66), (.66, 1.68), (.66, 1.74)], 20, T(.12, .1, 0)); torno(S, '#6E95DD', [(.6, 1.74), (.57, 1.95), (.47, 2.13), (.3, 2.27), (.1, 2.34), (0, 2.35)], 20, T(.12, .1, 0)); torno(S, BR, [(.07, 2.33), (.08, 2.42), (0, 2.5)], 10, T(.12, .1, 0))
porta_azul(T(-.3, -.66, 0), .4, .86); porta_azul(T(1.15, -.635, 0), .32, .66); janelinha(T(-.88, -.66, .82)); janelinha(T(-.75, .09, 1.85)); janelinha(T(.24, -.66, .82))
for i in range(6): caixa(S, BR, (.42, .22, .16 * (i + 1)), T(-1.42, -.5 + i * .22, .08 * (i + 1)))
for sx in (-.17, .17): caixa(S, BR, (.1, .14, .42), T(1.1 + sx, .2, 1.23))
setor(S, BR, .12, .24, -.07, .07, 0, math.pi, 8) if False else None
prisma(S, BR, [(-.24, 0), (-.12, 0), (-.085, .085), (0, .12), (.085, .085), (.12, 0), (.24, 0), (.17, .17), (0, .26), (-.17, .17)], -.07, .07, T(1.1, .2, 1.42)); torno(S, '#F0C95C', [(.075, 1.27), (.05, 1.36), (.02, 1.4)], 10, T(1.1, .2, 0))
S.grupo = 25
for _ in range(130): u = R.random(); p = (.42 + .22 * math.sin(u * 7) + R.uniform(-.1, .1), -.7 + R.uniform(-.06, .03), u * 1.45); folha(S, esc(VERDES + ROSA * 2 + LILAS), p, (R.uniform(-1, 1), -.5, R.uniform(-.6, .5)), (0, -1, .3), R.uniform(.09, .15), .8)
S.grupo = None
for x, y, c in [(-.62, -.86, '#F0A58F'), (.85, -.85, CEU), (1.6, -.8, BR)]:
    torno(S, c, [(.09, 0), (.13, .2), (.145, .2), (.145, .24), (.11, .24), (0, .2)], 10, T(x, y, 0)); S.grupo = 21
    for _ in range(12): a = R.uniform(0, TAU); folha(S, esc(VERDES), (x, y, .22), (math.cos(a), math.sin(a), 1.2), (math.cos(a), math.sin(a), 0), .2, .4)
    S.grupo = None
capim(S, -1.7, -.7, 10); cacos(S, 5, 1.4, 2.0, -1.1, -.8, .1)

# ---------------------------------------------------------------- bancada de mármore: um módulo de 4 m que se repete
S = sopa('mesa'); caixa(S, BR, (4.0, 2.3, .13), T(0, .12, -.065)); caixa(S, SO, (4.0, 2.16, .07), T(0, .12, -.165))

# mais coisas para a bancada
S = sopa('x_frascos')
for x, y, h, r, c in [(-.32, .12, .42, .15, '#F0A58F'), (.02, -.1, .34, .16, ANIL), (.36, .14, .5, .13, '#F0C95C'), (.62, -.12, .26, .14, '#A9C79A')]:
    torno(S, lambda p, c=c, h=h: c if .03 < p.z < h * .72 else BR, [(r * .9, 0), (r, .03), (r, h * .72), (r, h * .8), (r * .72, h * .92), (r * .72, h)], 14, T(x, y, 0)); torno(S, '#E8CDA6', [(r * .62, h), (r * .66, h + .09), (r * .6, h + .1)], 12, T(x, y, 0)); caixa(S, BR, (r * 1.1, .01, h * .26), T(x, y - r * .97, h * .36))
S = sopa('x_caderno');
for s in (-1, 1):
    p = [(s * x, y, z) for x, z in ((0, .05), (.12, .085), (.3, .075), (.56, .045)) for y in (-.38, .38)]; q = [(x, y, 0) for x, y, z in p]
    S.add(p + q, [(0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 7, 6), (6, 7, 15, 14), (0, 2, 10, 8), (2, 4, 12, 10), (4, 6, 14, 12), (1, 9, 11, 3), (3, 11, 13, 5), (5, 13, 15, 7)] if s < 0 else [(0, 2, 3, 1), (2, 4, 5, 3), (4, 6, 7, 5), (6, 14, 15, 7), (0, 8, 10, 2), (2, 10, 12, 4), (4, 12, 14, 6), (1, 3, 11, 9), (3, 5, 13, 11), (5, 7, 15, 13)], BR)
caixa(S, ANIL, (1.2, .82, .02), T(0, 0, .006)); L = lambda c, pts, r=.008: tubo(S, c, pts, r, 4)
L(CEU, [(-.5, -.12, .06), (-.38, .1, .078), (-.3, .02, .084), (-.2, .2, .088), (-.08, -.12, .084)], .012); L('#8FB58C', [(-.5, -.16, .058), (-.3, -.14, .082), (-.08, -.16, .082)], .012); bola(S, '#F0C95C', (.04, .04, .01), T(-.42, .2, .075), 1)
for k in range(5): L('#C3CDE0', [(.1, .22 - k * .1, .088), (.3, .22 - k * .1, .082), (.42 + .05 * (k % 2), .22 - k * .1, .068)], .005)
tubo(S, '#F0C95C', [(.1, -.52, .03), (.62, -.44, .03)], .026, 6); tubo(S, '#E8CDA6', [(.62, -.44, .03), (.7, -.428, .03)], [.026, .003], 6)
S = sopa('x_limoes')
torno(S, lambda p: ANIL if .16 < p.z < .24 and p.xy.length > .4 else BR, [(.16, 0), (.18, .05), (.4, .16), (.52, .3), (.49, .3), (.36, .17), (0, .1)], 20)
for x, y, z in [(-.18, -.1, .26), (.14, -.14, .27), (.02, .16, .27), (0, 0, .43)]: M = T(x, y, z) @ RZ(x * 9) @ RY(1.2); bola(S, '#F0C95C', (.15, .15, .19), M, 2, .02); bola(S, '#F0C95C', (.04, .04, .05), M @ T(0, 0, .19), 1)
S.grupo = 21
for a in (0, 1.1, 2.5, 4): folha(S, esc(VERDES), (.12 * math.cos(a), .12 * math.sin(a), .5), (math.cos(a), math.sin(a), .3), (0, 0, 1), .24, .5)
S.grupo = None
S = sopa('x_anfora'); torno(S, lambda p: ANIL if .52 < p.z < .6 or .86 < p.z < .9 or p.z > 1.33 else '#F0A58F' if .66 < p.z < .8 else BR, [(.15, 0), (.17, .05), (.1, .1), (.2, .3), (.33, .52), (.36, .6), (.37, .66), (.36, .8), (.31, .86), (.28, .9), (.14, 1.08), (.11, 1.2), (.115, 1.33), (.19, 1.38), (.19, 1.42), (.13, 1.42), (.1, 1.3), (0, 1.28)], 20)
for s in (-1, 1): tubo(S, BR, catmull([(s * .11, 0, 1.28), (s * .3, 0, 1.3), (s * .38, 0, 1.1), (s * .3, 0, .88)], 4), .026, 6)
for k in range(9):
    a = k * .7 + .2; d = V((math.cos(a) * .45, math.sin(a) * .35, 1)).normalized(); b = V((0, 0, 1.35)); h = R.uniform(.35, .75); tubo(S, '#9DB88E', [b, b + d * h * .6 + V((0, 0, .03)), b + d * h], .012, 4); S.grupo = 23
    for j in range(7): q = b + d * h * (.35 + j * .1); folha(S, esc(VERDES), q, d * .7 + V((math.cos(a + j * 2.4), math.sin(a + j * 2.4), 0)), (0, 0, 1), .15, .36)
    S.grupo = None
    if k % 3 == 0: bola(S, '#7D6FC0', .035, T(*(b + d * h * .8 + V((.03, 0, -.04)))), 1)
S = sopa('x_cabeca')   # fragmento de estátua servindo de modelo
torno(S, BR, [(.3, 0), (.32, .05), (.2, .1), (.18, .2)], 18); b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=2, radius=1)
for v in b.verts: x, y, z = v.co; k = 1 - .2 * max(0, -z) ** 1.5; v.co = V((x * .27 * k, y * .3, z * .35))
S.grupo = 7; S.bm(b, BR, T(0, 0, .72)); S.add([(-.035, -.29, .72), (.035, -.29, .72), (0, -.365, .69), (0, -.28, .83)], [(0, 2, 1), (1, 2, 3), (3, 2, 0)], BR); S.grupo = None
torno(S, BR, [(.13, .18), (.125, .45)], 14, T(0, .03, 0))
for s in (-1, 1): tubo(S, '#8FA2C8', [(s * .05, -.283, .745), (s * .1, -.277, .725), (s * .155, -.25, .745)], .011, 4); tubo(S, FU, [(s * .045, -.285, .82), (s * .1, -.28, .845), (s * .165, -.245, .82)], .014, 4)
tubo(S, '#8FA2C8', [(-.06, -.28, .565), (0, -.29, .553), (.06, -.28, .565)], .011, 4); S.grupo = 9
for _ in range(130):
    d = V((R.gauss(0, 1), R.gauss(.35, 1), R.gauss(.5, .8))).normalized()
    if d.y < -.45 and d.z < .55 or d.z < -.35: continue
    bola(S, esc([BR, SO]), R.uniform(.055, .075), T(d.x * .27, d.y * .3, .72 + d.z * .34), 1, .06)
S.grupo = None

# ---------------------------------------------------------------- pomba (voa para -Y; a envergadura é o X)
S = sopa('ave', .004); S.grupo = 5
an = lambda y, rx, rz, z, n=8: [(rx * math.cos(TAU * k / n), y, z + rz * math.sin(TAU * k / n)) for k in range(n)]
perfis(S, BR, [an(.3, .02, .012, .015), an(.18, .055, .045, .01), an(.02, .085, .08, 0), an(-.12, .075, .075, .01), an(-.2, .05, .052, .035), an(-.255, .052, .05, .05), an(-.3, .03, .03, .045)]); S.grupo = 8
S.add([(-.018, -.295, .05), (.018, -.295, .05), (0, -.295, .028), (0, -.37, .032)], [(0, 1, 3), (1, 2, 3), (2, 0, 3)], '#F0B95C'); S.grupo = 12
for k in range(5): a = (k - 2) * .2; c, s = math.cos(a), math.sin(a); S.add([(s * .02 - .02, .26, .015), (s * .02 + .02, .26, .015), (s * .26 + .038 * c, .26 + c * .24, .02), (s * .27, .26 + c * .27, .02), (s * .26 - .038 * c, .26 + c * .24, .02)], [(0, 1, 2, 3, 4)], BR if k % 2 else '#DCE5F5')
for s in (-1, 1):
    S.grupo = 15 if s > 0 else 18; bola(S, '#28324E', .011, T(s * .042, -.262, .065), 1); q = lambda pts, c: S.add([(s * x, y, z) for x, y, z in pts], [tuple(range(len(pts)))] if s > 0 else [tuple(reversed(range(len(pts))))], c)
    q([(.04, -.13, .04), (.27, -.19, .04), (.27, .1, .035), (.04, .12, .035)], BR); q([(.27, -.19, .04), (.43, -.11, .04), (.43, .06, .035), (.27, .1, .035)], BR)
    q([(.04, .12, .035), (.27, .1, .035), (.25, .19, .03), (.18, .165, .03), (.13, .2, .03), (.07, .165, .03)], '#D3DEF4'); q([(.27, .1, .035), (.43, .06, .035), (.44, .13, .03), (.37, .125, .03), (.33, .175, .03), (.25, .19, .03)], '#D3DEF4')
    q([(.43, -.11, .04), (.63, -.01, .03), (.56, .03, .03), (.59, .08, .03), (.5, .075, .03), (.44, .13, .03), (.43, .06, .035)], CEU)
S.grupo = None
S = sopa('raminho'); tubo(S, '#8FB58C', [(-.1, -.375, .03), (0, -.37, .028), (.13, -.38, .01)], .006, 4); S.grupo = 21
for x in (-.09, -.04, .04, .08, .12):
    for u in (-1, 1): folha(S, esc(VERDES), (x, -.375, .025), (.5 if x > 0 else -.5, -.2, u), (0, -1, 0), .07, .5)
exporta(TUDO, PROJ + '/modelos', 'olimpo')
