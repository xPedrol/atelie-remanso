# Pátio do Remanso: mármore, colunas, oliveira, riacho e nuvens, em low poly de desenho. Tudo por código.
# blender -b -P 3d/patio.py -- previa pasta camera... | -- exportar | -- refs
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\', '/')
bpy.ops.wm.read_factory_settings(use_empty=True)

MALVA, NAPOLES, MUSGO, ANIL, CAL, BERIN = '#F7F9FD', '#F0C95C', '#6E9476', '#3F6FC6', '#FDFDFF', '#28324E'
BARRO, MADEIRA, MADCLARA, PALHA = '#F4F6FB', '#D8B58C', '#E8CDA6', '#F3DC9E'
VERDES = ['#8FB58C', '#A9C79A', '#7CA583', '#BFD6A8', '#6E9B80']
LILAS = ['#A99BDD', '#C0B4EA', '#9486D0', '#DAD2F6']
def esc(l): return R.choice(l)

chao, paredes, props, folhas, nuvens = Sopa('chao', .02), Sopa('paredes', .008), Sopa('props', .015), Sopa('folhas', .06), Sopa('nuvens', 0)

# ---------------------------------------------------------------- riacho
RIO = catmull([(4.2, .95, 0), (3.0, .5, 0), (1.95, .1, 0), (1.35, -.75, 0), (.75, -1.55, 0), (-.05, -2.2, 0), (-.5, -3.0, 0), (-.75, -4, 0)], 14)
def rio(x, y):
    """distância ao eixo, lado e posição 0..1 ao longo do rio"""
    bd, bs, bt = 9e9, 1, 0; p = V((x, y, 0))
    for i in range(len(RIO) - 1):
        a, b = RIO[i], RIO[i + 1]; ab = b - a; t = max(0, min(1, (p - a).dot(ab) / ab.length_squared)); d = (p - (a + ab * t)).length
        if d < bd: bd = d; bs = 1 if ab.cross(p - a).z > 0 else -1; bt = (i + t) / (len(RIO) - 1)
    return bd, bs, bt
def meia(t): return .5 + .16 * math.sin(t * 9 + 1) + .22 * math.exp(-((t - .66) / .13) ** 2)
def sm(a, b, x): t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def nivel(t): return -.15 - .16 * sm(.40, .45, t)      # degrau da cascatinha
def terra(x, y):
    d, s, t = rio(x, y); m = meia(t); f = sm(m + .13, m - .2, d)
    n = max(-.015, noise.noise(V((x * .9, y * .9, 3))) * .06)
    ilha = .07 * sm(.7, 1.6, d) if s > 0 and x - y > 2 else 0
    return (n + ilha) * (1 - f) + (nivel(t) - .26 + n * .8) * f

# ---------------------------------------------------------------- terreno e lados do bloco
def terreno():
    N, H = 44, 3.0; g = {}; chao.grupo = 1
    for i in range(N + 1):
        for j in range(N + 1):
            x, y = -H + 6 * i / N, -H + 6 * j / N
            if 0 < i < N: x += R.uniform(-.04, .04)
            if 0 < j < N: y += R.uniform(-.04, .04)
            g[i, j] = V((x, y, terra(x, y)))
    def c(p):
        d, s, t = rio(p.x, p.y); k = d - meia(t)
        if k < -.12: return lin(esc(['#DDE6F0', '#CFDCEA', '#E8EEF5']))
        if k < .1: return lin(esc(['#FBF7EE', '#F5EFE2', '#FFFDF8']))
        v = noise.noise(p * .8 + V((5, 0, 0))); return mix(lin('#B9D3A4'), lin('#D6E6C0'), max(0, min(1, .5 + v)))
    for i in range(N):
        for j in range(N):
            a, b, d, e = g[i, j], g[i + 1, j], g[i + 1, j + 1], g[i, j + 1]
            chao.add([a, b, d, e], [(0, 1, 2), (0, 2, 3)] if (i + j) % 2 else [(0, 1, 3), (1, 2, 3)], c, jit=.03)
    # lados: camadas de pedra branca, com a base quebrada que some nas nuvens
    camadas = [(-.10, '#C9DDB6'), (-.36, '#FFFFFF'), (-.62, '#E6ECF6'), (-.92, '#FFFFFF'), (-1.25, '#DBE4F2')]
    for lado in range(4):
        borda = [g[(k, 0) if lado == 0 else (N, k) if lado == 1 else (N - k, N) if lado == 2 else (0, N - k)] for k in range(N + 1)]
        nn = [V((0, -1, 0)), V((1, 0, 0)), V((0, 1, 0)), V((-1, 0, 0))][lado]; topo = [p.copy() for p in borda]
        for ci, (z, col) in enumerate(camadas):
            baixo = []; paredes.grupo = 10 + ci
            for k, p in enumerate(borda):
                zz = z + .07 * noise.noise(V((k * .3, ci * 7, lado * 3))) - (.35 * max(0, noise.noise(V((k * .23, 40, lado * 5)))) if ci == 4 else 0)
                q = V((p.x, p.y, min(zz, topo[k].z - .02))) + (nn * (-.02 - .05 * R.random() - .03 * ci) if 0 < k < N else V()); baixo.append(q)
            for k in range(0, N):
                a, b, d, e = topo[k], topo[k + 1], baixo[k + 1], baixo[k]; paredes.add([a, e, d, b], [(0, 1, 2), (0, 2, 3)] if k % 2 else [(0, 1, 3), (1, 2, 3)], col, jit=.012)
            topo = baixo
    chao.grupo = paredes.grupo = None
    for k in range(30):
        l = R.choice([0, 0, 1, 1]); u = R.uniform(-2.8, 2.8); z = R.uniform(-1.05, -.35); p = [(u, -2.97, z), (2.97, u, z)][l]
        if terra(p[0], p[1]) - .1 < z: continue
        r = R.uniform(.05, .15); bola(paredes, esc(['#FFFFFF', '#E3EAF5', '#D3DDEE']), (r, r, r * .7), T(*p) @ RZ(R.random() * 6), 1, .16)
# ---------------------------------------------------------------- pedra, capim, flor
PEDRAS = []
def pedra(x, y, r, z=None, musgo=.5, s=None):
    d, _, t = rio(x, y)
    if d < meia(t) + .1: PEDRAS.append((x, y, r))
    s = s or props; z = terra(x, y) if z is None else z; base = lin(esc(['#F4F6FB', '#E3E9F4', '#D6DFED']))
    def c(p): return mix(base, lin('#BFD6A8'), musgo * .8) if p.z > r * .33 else base
    bola(s, c, (r * R.uniform(.9, 1.25), r * R.uniform(.8, 1.1), r * R.uniform(.55, .75)), T(x, y, z + r * .12) @ RZ(R.random() * 6), 1, .15, jit=.07)
def tufo(x, y, n=7, h=.16, cores=None, z=None):
    z = terra(x, y) if z is None else z
    for _ in range(n):
        a = R.random() * TAU; d = V((math.cos(a), math.sin(a), 0)); r = R.random() * .05; hh = h * R.uniform(.6, 1.2)
        lamina(folhas, esc(cores or ['#A9C79A', '#BFD6A8', '#8FB58C', '#CFE0B6']), (x + d.x * r, y + d.y * r, z - .01), d, hh, .009, w=lambda q, z=z: max(0, q.z - z) * 1.3, queda=R.uniform(.2, .8))
def margarida(p, r, petala, miolo='#E9A93F', n=6, incl=.35, w=.2):
    p = V(p); a0 = R.random() * 6; t = V((R.uniform(-incl, incl), R.uniform(-incl, incl), 1)).normalized(); x = t.orthogonal().normalized(); y = t.cross(x)
    for k in range(n):
        a = a0 + TAU * k / n; d = x * math.cos(a) + y * math.sin(a); folha(folhas, petala, p, d + t * .25, t, r, .62, w, .08, .1, .06)
    bola(folhas, miolo, (r * .28, r * .28, r * .2), T(*(p + t * r * .1)), 0, 0, w)
def flor(x, y, h, petala, r=.045, z=None, miolo='#E9A93F'):
    z = terra(x, y) if z is None else z; dx, dy = R.uniform(-.05, .05), R.uniform(-.05, .05); f = lambda q: max(0, q.z - z) * .9
    tubo(folhas, '#8FB58C', [(x, y, z), (x + dx * .4, y + dy * .4, z + h * .6), (x + dx, y + dy, z + h)], [.006, .005, .004], 3, w=f, tampa=False)
    for _ in range(2):
        a = R.random() * 6; folha(folhas, esc(VERDES), (x, y, z + h * R.uniform(.15, .5)), (math.cos(a), math.sin(a), .5), (0, 0, 1), h * .35, .4, f)
    margarida((x + dx, y + dy, z + h), r, petala, miolo, w=h * .9)
def lavanda(x, y, h=.32, n=9, z=None, cores=LILAS):
    z = terra(x, y) if z is None else z; f = lambda q: max(0, q.z - z) * .9
    for _ in range(n):
        a = R.random() * TAU; k = R.uniform(.05, .42); hh = h * R.uniform(.75, 1.15); b = V((x, y, z)); t = b + V((math.cos(a) * k * hh, math.sin(a) * k * hh, hh))
        tubo(folhas, '#A9C79A', [b, t], [.004, .003], 3, w=f, tampa=False); d = (t - b).normalized()
        for i in range(4): bola(folhas, esc(cores), (.013, .013, .017), T(*(t - d * i * .024)), 0, .2, f)
def moita(x, y, r, cores, n=5, z=None, s=None):
    z = terra(x, y) if z is None else z
    for _ in range(n):
        a = R.random() * TAU; k = R.random() * r * .7; q = r * R.uniform(.5, .8); bola(folhas, esc(cores), (q, q, q * .85), T(x + math.cos(a) * k, y + math.sin(a) * k, z + q * .6), 1, .14, .04)

def jardim():
    for i in range(27): # pedras na margem
        k = R.randrange(14, len(RIO) - 16); p, q = RIO[k], RIO[k + 1]; d = (q - p).normalized(); n = V((-d.y, d.x, 0)); s = R.choice([-1, 1]); t = k / (len(RIO) - 1)
        a = p + n * s * (meia(t) + R.uniform(-.04, .16))
        if abs(a.x) < 2.86 and abs(a.y) < 2.86: pedra(a.x, a.y, R.uniform(.07, .2), min(terra(a.x, a.y), nivel(t) + .02) + .03)
    for x, y, r in [(2.35, -.95, .3), (2.62, -.62, .2), (-1.2, -2.6, .24), (-1.5, -2.72, .15), (.45, -2.55, .26)]: pedra(x, y, r)
    # degrau da cascatinha: três pedras atravessadas
    for k, r in [(-.42, .2), (-.14, .17), (.16, .18), (.42, .21)]:
        i = round(.405 * (len(RIO) - 1)); p = RIO[i]; d = (RIO[i + 1] - p).normalized(); n = V((-d.y, d.x, 0)); a = p + n * k; pedra(a.x, a.y, r, -.24, .15)
    # pedras de passagem
    for k in (-.36, .06, .47):
        i = round(.555 * (len(RIO) - 1)); p = RIO[i]; d = (RIO[i + 1] - p).normalized(); n = V((-d.y, d.x, 0)); a = p + n * k; PEDRAS.append((a.x, a.y, .22))
        torno(props, lambda q: '#FFFFFF' if q.z > .1 else '#D6DFED', [(.17, 0), (.2, .12), (.185, .16)], 7, T(a.x, a.y, -.34) @ RZ(k * 5) @ SC(1.05, .85, 1.35), onda=lambda a, z: 1 + .08 * math.sin(a * 3 + k))
    # capim em toda a grama
    c = 0
    while c < 620:
        x, y = R.uniform(-2.95, 2.95), R.uniform(-2.95, 2.95); d, s, t = rio(x, y); k = d - meia(t)
        if k < .06 or dentro(x, y) > -.05: continue
        if R.random() > .35 + .65 * sm(-.5, .5, noise.noise(V((x * 1.1, y * 1.1, 9)))): continue
        tufo(x, y, R.randint(4, 7), R.uniform(.07, .15) * (1.5 if k < .3 else 1)); c += 1
    # flores da ilha e das margens
    for _ in range(64):
        x, y = R.uniform(.3, 2.9), R.uniform(-2.9, -.7); d, s, t = rio(x, y)
        if s < 0 or d - meia(t) < .16: continue
        flor(x, y, R.uniform(.12, .26), esc(['#FDFDFF', '#FDFDFF', '#F0C95C', '#F5B3A2', '#F6CFD8']), R.uniform(.035, .055))
    for x, y in [(1.15, -2.5), (1.45, -2.72), (2.72, -1.9), (2.5, -2.2), (2.75, -2.3), (-1.75, -2.35), (-2.1, -2.7), (-2.45, -2.3), (2.55, 1.25), (2.8, 1.5)]: lavanda(x, y, R.uniform(.3, .42), 12)
    for x, y, r in [(2.62, -2.68, .26), (1.95, -2.75, .17), (-2.75, -2.78, .2), (2.78, 1.95, .2)]: moita(x, y, r, VERDES[:3])
    for _ in range(26):
        x, y = R.uniform(-2.9, -.9), R.uniform(-2.9, -1.7); d, s, t = rio(x, y)
        if d - meia(t) > .2 and dentro(x, y) < -.08: flor(x, y, R.uniform(.12, .24), esc(['#FDFDFF', '#F6CFD8', '#F0C95C']), .042)
    # taboas no remanso
    for x, y in [(1.62, -1.62), (1.74, -1.5), (1.5, -1.78), (1.4, -1.95), (2.5, .62), (2.68, .74), (2.35, .72)]:
        z = terra(x, y);
        for _ in range(4):
            a = R.random() * 6; lamina(folhas, esc(['#8FB58C', '#A9C79A', '#7CA583']), (x + R.uniform(-.04, .04), y + R.uniform(-.04, .04), z), (math.cos(a), math.sin(a), 0), R.uniform(.45, .75), .014, lambda q, z=z: max(0, q.z - z) * .5, .25)
        h = R.uniform(.55, .75); f = lambda q, z=z: max(0, q.z - z) * .5
        tubo(folhas, '#A9C79A', [(x, y, z), (x + .02, y, z + h)], .006, 3, w=f, tampa=False); torno(folhas, '#C49A78', [(.004, 0), (.02, .02), (.02, .11), (.004, .13)], 6, T(x + .02, y, z + h - .03), w=f)
    # vitórias-régias e uma flor de lótus
    for x, y, r in [(.72, -1.95, .17), (.45, -1.62, .12), (1.02, -1.72, .1), (.26, -2.05, .09)]:
        t = rio(x, y)[2]; z = nivel(t) + .012; n = 9; a0 = R.random() * 6
        folhas.add([(x, y, z)] + [(x + r * math.cos(a0 + 5.7 * k / n), y + r * math.sin(a0 + 5.7 * k / n), z + .008) for k in range(n + 1)], [(0, k + 1, k + 2) for k in range(n)], '#8FB58C', jit=.12)
    z = nivel(.66) + .03
    for an, r, inc, col in [(7, .085, .35, '#F6CFD8'), (6, .07, .9, '#F2D2DA'), (4, .05, 2, '#F8E6EA')]:
        for k in range(an):
            a = TAU * k / an + inc; folha(folhas, col, (.74, -1.93, z), (math.cos(a), math.sin(a), inc), (0, 0, 1), r, .6, 0, .2, -.1, .04)
    bola(folhas, '#E9A93F', .016, T(.74, -1.93, z + .025), 0)

# ---------------------------------------------------------------- piso
def dentro(x, y):
    """positivo dentro do piso de barro"""
    d, s, t = rio(x, y)
    if s > 0: return -1
    return min(d - meia(t) - .34, y + 1.75 + .25 * math.sin(x * 2), 2.4 - x + (y - 1.6) * .15)
def piso():
    L = .43
    for i in range(16):
        for j in range(16):
            x, y = -2.82 + L * (i + .5), 2.82 - L * (j + .5)
            if x > 2.7 or dentro(x, y) < .1 + R.uniform(-.06, .1): continue
            c = lin('#FFFFFF' if (i + j) % 2 else '#E4EBF7')
            caixa(props if False else chao, c, (L - .025, L - .025, .07), T(x, y, .035 + R.uniform(-.006, .006)) @ RZ(R.uniform(-.015, .015)) @ RX(R.uniform(-.012, .012)), .012, jit=.02)
    for _ in range(90): # capim nas frestas da borda
        x, y = R.uniform(-2.8, 2.4), R.uniform(-2.2, 2.6); k = dentro(x, y)
        if 0 < k < .22: tufo(x, y, 4, .08, z=.03)
    chao.grupo = None

# ---------------------------------------------------------------- paredes
YA, XB = 2.84, -2.84
def altA(x): return 2.55 - 1.0 * sm(1.1, 1.9, x) - .25 * sm(2.2, 2.9, x)
def altB(y): return 2.55 - 1.15 * sm(-.75, -1.25, y) - .3 * sm(-1.6, -2.3, y)
def parede(face, alt, u0, u1, lado):
    N, K = round((u1 - u0) / .24), 9; paredes.grupo = 30 if lado == 'A' else 31
    def P(u, h, off): return V((u, YA + off, h)) if lado == 'A' else V((XB - off, u, h))
    def g(off, jit):
        G = {}
        for i in range(N + 1):
            u = u0 + (u1 - u0) * i / N; H = alt(u)
            for k in range(K + 1):
                hz = [0, .27, .52][k] if k < 3 else .52 + (H - .52) * (k - 2) / (K - 2)
                G[i, k] = P(u + (R.uniform(-.05, .05) if 0 < i < N and k > 2 and k < K else 0), hz + (R.uniform(-.04, .04) if 2 < k < K else 0), off + (R.uniform(-.014, .014) if jit and 2 < k < K else (-.022 if jit and k <= 2 else 0)))
        return G
    F, B = g(0, 1), g(.16, 0)
    def c(q):
        return '#DCE7F8' if q.z < .5 else '#7FA6E4' if q.z < .53 else '#FFFFFF'
    for i in range(N):
        for k in range(K):
            a, b, d, e = F[i, k], F[i + 1, k], F[i + 1, k + 1], F[i, k + 1]; fs = [(0, 1, 2), (0, 2, 3)] if (i + k) % 2 else [(0, 1, 3), (1, 2, 3)]
            if lado == 'B': fs = [tuple(reversed(f)) for f in fs]
            paredes.add([a, b, d, e], fs, c, jit=.02)
            a, b, d, e = B[i, k], B[i + 1, k], B[i + 1, k + 1], B[i, k + 1]; paredes.add([a, b, d, e], [(3, 2, 1, 0)] if lado == 'A' else [(0, 1, 2, 3)], '#FFFFFF')
    for i in (0, N):
        vs = [F[i, k] for k in range(K + 1)] + [B[i, k] for k in range(K + 1)]
        fs = [(k, k + 1, K + 2 + k, K + 1 + k) for k in range(K)]
        if (i == 0) == (lado == 'A'): fs = [tuple(reversed(f)) for f in fs]
        paredes.add(vs, fs, '#FFFFFF')
    paredes.grupo = None   # telhas brancas no topo
    u = u0 + .06
    while u < u1 - .02:
        z = alt(u); i = (alt(u + .05) - alt(u - .05)) / .1
        if abs(i) > .9: u += .05; continue
        for s in (-1, 1):
            M = (T(u, YA + .08, z + .075) if lado == 'A' else T(XB - .08, u, z + .075) @ RZ(math.pi / 2)) @ RY(-math.atan(i)) @ RX(s * .42) @ T(0, -s * .02, 0)
            n = 5; r = .072; L = .2; vs = []
            for yy, rr in ((0, r * .82), (-s * -1 * L * -1, r)):
                for k in range(n + 1): a = math.pi * k / n; vs.append((rr * math.cos(a), yy, rr * math.sin(a)))
            fs = [(k, k + 1, n + 2 + k, n + 1 + k) for k in range(n)]; fs += [tuple(reversed(f)) for f in fs]
            paredes.add(vs, fs, esc(['#FFFFFF', '#E9F0FB', '#DCE7F8']), M, jit=.03)
        u += .15

def janela(x):
    M = T(x, YA, 0); w, h, z = .74, .86, 1.0
    caixa(props, '#BFD2F0', (w, .03, h), M @ T(0, -.012, z + h / 2), jit=0)
    for a, b, c, d in [(0, z - .03, w + .16, .07), (0, z + h + .03, w + .16, .08)]: caixa(props, CAL, (c, .1, d), M @ T(a, -.04, b), .01)
    for s in (-1, 1): caixa(props, CAL, (.07, .08, h), M @ T(s * (w / 2 + .035), -.035, z + h / 2), .01)
    for i in range(1, 3): caixa(props, CAL, (.03, .05, h), M @ T(-w / 2 + w * i / 3, -.02, z + h / 2))
    for i in range(1, 3): caixa(props, CAL, (w, .05, .03), M @ T(0, -.02, z + h * i / 3))
    for s in (-1, 1):   # venezianas abertas
        Q = M @ T(s * (w / 2 + .06), -.06, z + h / 2) @ RZ(s * -.32) @ T(s * .2, 0, 0)
        caixa(props, ANIL, (.4, .035, h + .04), Q, .008)
        for k in range(7): caixa(props, '#6E95DD', (.3, .03, .075), Q @ T(0, -.022, -.36 + k * .12) @ RX(.35), .004)
    # floreira
    caixa(props, BARRO, (.8, .2, .16), M @ T(0, -.17, z - .09), .015); caixa(props, '#C9B8AE', (.74, .15, .02), M @ T(0, -.17, z - .005))
    for _ in range(34):
        px, py = x + R.uniform(-.36, .36), YA - .17 + R.uniform(-.09, .05); hh = R.uniform(.05, .2)
        folha(folhas, esc(VERDES), (px, py, z), (R.uniform(-1, 1), R.uniform(-1, .2), R.uniform(.2, 1.4)), (0, 0, 1), .13, .7, .06)
        if R.random() < .75: margarida((px, py - .03, z + hh), .05, esc(['#F0947C', '#F5B3A2', '#EC8672', '#FDFDFF']), n=5, incl=.9, w=.1)

def porta(y):
    M = T(XB, y, 0) @ RZ(math.pi / 2); w, h = .86, 1.5      # x local ao longo da parede, -y local sai da parede
    n = 8; arco = [(w / 2 * math.cos(math.pi * k / n), h + w / 2 * .75 * math.sin(math.pi * k / n)) for k in range(n + 1)]
    cont = [(w / 2, 0)] + arco + [(-w / 2, 0)]
    props.add([(a * .96, -.03, b * .985) for a, b in cont], [tuple(range(len(cont)))], '#3F6FC6', M, jit=0)
    for i in range(5):  # tábuas
        xx = -w / 2 + w * (i + .5) / 5; topo = h + w / 2 * .75 * math.sqrt(max(0, 1 - (xx / (w / 2)) ** 2)) - .03
        caixa(props, esc(['#4C7BD0', '#5B88D8', '#4473C9']), (w / 5 - .012, .035, topo - .07), M @ T(xx, -.045, topo / 2 + .035), .006)
    for zz in (.4, 1.35): caixa(props, '#355FB0', (w - .06, .03, .1), M @ T(0, -.075, zz), .006)
    bola(props, NAPOLES, .032, M @ T(.3, -.1, .92), 1)
    for a, b in zip(cont[:-1], cont[1:]):  # moldura
        A, B = V((a[0], 0, a[1])), V((b[0], 0, b[1])); d = B - A; caixa(props, CAL, (.13, .12, d.length + .05), M @ T(*((A + B) / 2)) @ T(0, -.05, 0) @ RY(math.atan2(d.x, d.z)) @ T(-.055, 0, 0), .012)
    caixa(props, '#EEF1F7', (1.12, .34, .12), M @ T(0, -.17, .09), .02)

def coluna(x, y, h, r=.13, s=None, M=None):
    s = s or props; M = (M or Matrix()) @ T(x, y, 0); c = '#FFFFFF'
    caixa(s, c, (r * 3, r * 3, .09), M @ T(0, 0, .115), .01); torno(s, c, [(r * 1.4, .16), (r * 1.45, .19), (r * 1.12, .235)], 14, M)
    est = lambda a, z: 1 if round(a / TAU * 20) % 2 else .87
    torno(s, c, [(r * (1.06 - .2 * k / 5), .235 + (h - .43) * k / 5) for k in range(6)], 20, M, onda=est)
    torno(s, c, [(r * .9, h - .195), (r * 1.02, h - .17), (r * 1.45, h - .1)], 14, M); caixa(s, c, (r * 3.1, r * 3.1, .1), M @ T(0, 0, h - .05), .01)
def pergola():
    for x in (-2.55, -1.5, -.32): coluna(x, 1.62, 2.4)
    caixa(props, '#FFFFFF', (2.95, .3, .14), T(-1.48, 1.62, 2.47), .015)
    for x in [-2.7, -2.15, -1.6, -1.05, -.5, -.1]: caixa(props, MADEIRA, (.08, 1.55, .1), T(x, 2.12, 2.59), .012)
    for y in (1.85, 2.2, 2.55): caixa(props, '#E8CDA6', (2.85, .05, .05), T(-1.45, y, 2.665), .008)
# ---------------------------------------------------------------- trepadeiras
def cacho(p, h=.3, cores=LILAS):
    """cacho de glicínia"""
    n = int(h / .026)
    for i in range(n):
        f = i / n; r = .055 * (1 - f) ** .7 + .008; w = .25 + f * .5
        for k in range(4 if f < .5 else 2):
            a = R.random() * TAU; q = V(p) + V((math.cos(a) * r, math.sin(a) * r, -f * h)); bola(folhas, mix(lin(esc(cores)), lin('#F0E6FA'), .35 * (1 - f)), (.022, .022, .018), T(*q) @ RZ(a), 0, .25, w)
def ramo(p, d, passos, n, cores, prender=None, grav=0, flores=0, esp=.012, fl=.105, dens=2, w=.1):
    """cresce um ramo com folhas; prender(p) -> (ponto, normal) mantém o ramo colado na superfície"""
    p, d = V(p), V(d).normalized(); P = [p.copy()]; N = [V(n)]
    for i in range(passos):
        d = (d + V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1))) * .33 + V((0, 0, -grav))).normalized(); p = p + d * .075; nn = V(n)
        if prender: p, nn = prender(p); p = V(p); nn = V(nn)
        P.append(p.copy()); N.append(nn)
    k = len(P); tubo(folhas, '#B49C88', P, [esp * (1 - .7 * i / k) for i in range(k)], 4, tampa=False)
    for i, (q, nn) in enumerate(zip(P, N)):
        for _ in range(dens):
            t = V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1.3, .5))); t = t - nn * t.dot(nn) * .7; q2 = q + nn * R.uniform(.01, .07)
            folha(folhas, esc(cores), q2, t + nn * .25, nn + V((0, 0, .6)), fl * R.uniform(.7, 1.25), .72, w)
        if R.random() < flores: margarida(q + nn * .09, .05, esc(['#FDFDFF', '#F6DDE4', '#FDFDFF']), n=5, incl=.2, w=w)
    return P
HERA = ['#8FB58C', '#A9C79A', '#7CA583', '#9CC0A0']
def trepadeiras():
    def pA(p): return (min(2.9, max(-2.8, p.x)), YA - .03, max(.05, min(altA(p.x) + .1, p.z))), (0, -1, 0)
    def pB(p): return (XB + .03, max(-2.6, min(2.8, p.y)), max(.05, min(altB(p.y) + .1, p.z))), (1, 0, 0)
    for x, n in [(1.75, 6), (2.45, 6), (.72, 5)]:
        for _ in range(n): ramo((x + R.uniform(-.1, .1), YA - .03, .1), (R.uniform(-.7, .7), 0, 1), R.randint(17, 32), (0, -1, 0), HERA, pA, -.12, .13)
    for x in (.9, 1.3, 1.7, 2.1, 2.5):
        for _ in range(3): ramo((x, YA - .03, altA(x) + .05), (R.uniform(-1, 1), 0, -.2), 12, (0, -1, 0), HERA, pA, .1, .25)
    for y, n in [(-.35, 5), (-1.5, 5), (2.55, 4)]:
        for _ in range(n): ramo((XB + .03, y, .1), (0, R.uniform(-.7, .7), 1), R.randint(16, 30), (1, 0, 0), HERA, pB, -.12, .12)
    for y in (-.2, -.7, -1.3, -1.8, 1.0, .3):
        for _ in range(3): ramo((XB + .03, y, altB(y) + .06), (0, R.uniform(-1, 1), -.3), 11, (1, 0, 0), HERA, pB, .12, .2)
    # glicínia sobre a pérgola
    def pP(p): return (min(-.25, max(-2.8, p.x)), min(2.8, max(1.45, p.y)), 2.72 + .05 * math.sin(p.x * 7 + p.y * 5)), (0, 0, 1)
    ramo((-2.72, 2.72, .05), (0, 0, 1), 34, (1, -1, 0), HERA, lambda p: ((-2.72 + .03 * math.sin(p.z * 5), 2.72, min(p.z, 2.6)), (.7, -.7, 0)), -.6, 0, .035)
    for _ in range(26): ramo((R.uniform(-2.7, -.4), R.uniform(1.6, 2.7), 2.66), (R.uniform(-1, 1), R.uniform(-1, 1), 0), R.randint(12, 22), (0, 0, 1), HERA, pP, 0, 0, .014, .12, 2, .06)
    for _ in range(40):
        x, y = R.uniform(-2.7, -.3), R.choice([R.uniform(1.42, 1.62), R.uniform(1.42, 2.6)]); cacho((x, y, 2.5 if y > 1.8 else 2.42), R.uniform(.2, .42))
    for _ in range(12): ramo((R.uniform(-2.7, -.3), 1.45, 2.6), (0, -.3, -1), R.randint(4, 9), (0, -1, 0), HERA, None, .5, 0, .007, .09, 2, .35)

# ---------------------------------------------------------------- vasos e plantas
VASOS = {'cone': [(.62, 0), (.68, .06), (.92, .82), (1.06, .82), (1.08, 1), (.92, 1), (.88, .88), (0, .86)],
         'bojo': [(.5, 0), (.6, .04), (.95, .4), (1, .62), (.82, .86), (.9, .95), (.88, 1), (.74, 1), (.72, .9), (0, .88)],
         'reto': [(.86, 0), (.9, .03), (.94, .97), (.94, 1), (.82, 1), (.8, .9), (0, .88)]}
def vaso(x, y, r, h, c=BARRO, tipo='cone', z=.07, c2=None, seg=10, s=None):
    pf = VASOS[tipo]; giro = R.random()
    def f(p):
        if p.xy.length < r * .74 and p.z > h * .8: return '#C9B8AE'
        if c2 and .38 * h < p.z < .62 * h: return c2
        return c
    torno(s or props, f, [(a * r, b * h) for a, b in pf], seg, T(x, y, z), giro=giro, jit=.035); return z + h * .88
def gordas(x, y, z, r, n, cores, larg=.6, sobe=1, comp=None):
    for i in range(n):
        a = TAU * i / n * 1.618 * 2 + R.random() * .5; e = R.uniform(.35, 1.5) * sobe; d = V((math.cos(a), math.sin(a), e)); L = (comp or r) * R.uniform(.75, 1.15); t = V((x, y, z)) + d.normalized() * L * .75; f = lambda q: max(0, q.z - z) * .5
        tubo(folhas, '#8FB58C', [(x, y, z), t], [.011, .007], 4, w=f, tampa=False); folha(folhas, esc(cores), t, V((d.x, d.y, d.z * .15)), (0, 0, 1), L * .85, larg, f, .14, .35)
def geranio(x, y, z, r, cores):
    for _ in range(int(150 * r)):
        a = R.random() * TAU; k = R.random() ** .5 * r; h = R.uniform(.02, r * 1.1) * (1 - .4 * k / r); folha(folhas, esc(VERDES), (x + math.cos(a) * k * .6, y + math.sin(a) * k * .6, z + h * .8), (math.cos(a), math.sin(a), .35), (0, 0, 1), r * .55, .85, .08)
    for _ in range(int(60 * r)):
        a = R.random() * TAU; k = R.random() ** .5 * r; margarida((x + math.cos(a) * k, y + math.sin(a) * k, z + r * (1.25 - .55 * k / r) + R.uniform(-.03, .05)), .05, esc(cores), n=5, incl=.7, w=.1)
def hortensia(x, y, z, r, cores):
    for _ in range(22):
        a = R.random() * TAU; folha(folhas, esc(VERDES), (x, y, z + R.uniform(0, r)), (math.cos(a), math.sin(a), .3), (0, 0, 1), r * 1.0, .7, .06)
    for i in range(7):
        a = TAU * i / 6; k = 0 if i == 6 else r * .72; c = V((x + math.cos(a) * k, y + math.sin(a) * k, z + r * (1.35 if i == 6 else 1.0))); q = r * .42; tom = esc(cores)
        for _ in range(34):
            d = V((R.gauss(0, 1), R.gauss(0, 1), R.gauss(.3, 1))).normalized(); folha(folhas, mix(lin(tom), lin(esc(cores)), .4), c + d * q * .82, d.orthogonal() + d * .4, d, q * .52, .95, .07, .05, 0)
def babosa(x, y, z, r, n=16):
    for i in range(n):
        a = i * 2.4; e = .5 + 1.6 * i / n; d = V((math.cos(a), math.sin(a), e)).normalized(); s = V((-d.y, d.x, 0)).normalized() * r * .13; b = V((x, y, z)); L = r * (1.25 - .35 * i / n); t = b + d * L; m = b + d * L * .4; u = V((0, 0, r * .07))
        folhas.add([b - s * .8, b + s * .8, m + s, m - s, t + u, m - u * 1.2], [(0, 1, 2, 3), (3, 2, 4), (1, 0, 5), (5, 2, 1), (0, 3, 5), (5, 4, 2), (3, 4, 5)], esc(['#9CC8B4', '#B4D8C6', '#86B8A2']), jit=.08)
def cipreste(x, y, z, h):
    for i in range(6): f = i / 6; torno(folhas, esc(['#7CA583', '#8FB58C', '#86AE8A']), [(.17 * (1 - f * .75) * h, 0), (.0, h * .34)], 7, T(x, y, z + f * h * .8) @ RZ(i), w=.05 * f, jit=.12)
def samambaia(p, r, n=15):
    for i in range(n):
        a = TAU * i / n + R.random() * .3; d = V((math.cos(a), math.sin(a), 0)); L = r * R.uniform(.8, 1.2)
        for k in range(9):
            f = k / 9; q = V(p) + d * L * f + V((0, 0, .16 * r + .5 * r * math.sin(f * 1.9) - 1.15 * r * f * f)); s = V((-d.y, d.x, 0))
            for m in (-1, 1): folha(folhas, esc(HERA), q, s * m + d * .5 + V((0, 0, -.3)), (0, 0, 1), r * .3 * (1 - f * .75), .42, .1 + f * .35)

def vasos():
    z = vaso(-2.35, 2.32, .24, .42, '#7FA6E4', 'bojo', c2='#F0C95C'); gordas(-2.35, 2.32, z, .8, 15, ['#7CA583', '#8FB58C', '#7CA583'], .55, 1.2, .62)
    z = vaso(.62, 2.45, .2, .34); geranio(.62, 2.45, z, .24, ['#F0947C', '#F5B3A2', '#EC8672'])
    z = vaso(1.08, 2.32, .15, .22, '#F0C95C', 'reto'); babosa(1.08, 2.32, z, .27)
    z = vaso(1.42, 2.5, .17, .4, CAL, 'reto', c2='#DCD5F5'); lavanda(1.42, 2.5, .4, 22, z)
    z = vaso(-2.42, .62, .19, .32); hortensia(-2.42, .62, z, .24, ['#8FB0EE', '#A9C2F2', '#C3D5F8', '#9486D0'])
    z = vaso(-2.1, .32, .12, .17, '#CFE0D6', 'bojo'); babosa(-2.1, .32, z, .16, 12)
    z = vaso(-2.45, -1.55, .2, .36, BARRO, 'bojo'); geranio(-2.45, -1.55, z, .24, ['#F6CFD8', '#FDFDFF', '#F0B4C4'])
    z = vaso(-2.1, -1.72, .13, .2, '#7FA6E4', 'cone'); lavanda(-2.1, -1.72, .26, 14, z)
    z = vaso(-1.15, 2.42, .17, .3, CAL, 'cone', c2=ANIL); cipreste(-1.15, 2.42, z, .95)
    z = vaso(2.0, 1.75, .16, .28, '#DCD5F5', 'bojo'); geranio(2.0, 1.75, z, .2, ['#FDFDFF', '#F0C95C'])
    z = vaso(1.7, 1.55, .1, .15); babosa(1.7, 1.55, z, .15, 11)
    # vasos pendurados na pérgola e na parede
    for x, y, zz, c in [(-.55, 1.72, 1.98, BARRO), (-2.0, 1.72, 1.95, '#F0C95C')]:
        vaso(x, y, .13, .16, c, 'bojo', zz); samambaia((x, y, zz + .14), .34)
        for k in range(3): a = TAU * k / 3; tubo(props, '#CDB99A', [(x + math.cos(a) * .115, y + math.sin(a) * .115, zz + .15), (x, y, 2.5)], .004, 3)
    for y, zz, c in [(-1.15, .95, '#7FA6E4'), (-1.95, .72, BARRO)]:
        vaso(XB + .12, y, .1, .14, c, 'cone', zz); geranio(XB + .12, y, zz + .12, .13, ['#FDFDFF', '#F5B3A2'])

# ---------------------------------------------------------------- cerâmicas, mesa, objetos
def peca(M, h, r, pf, cores, seg=12, riscos=None, s=None):
    """peça de cerâmica: perfil (raio, altura) e faixas de esmalte"""
    def f(p):
        k = p.z / h
        for lim, c in cores:
            if k <= lim: return c
        return cores[-1][1]
    torno(s or props, f, [(a * r, b * h) for a, b in pf], seg, M, jit=.03)
P1 = [(.45, 0), (.55, .02), (.9, .22), (1, .4), (.85, .6), (.4, .78), (.32, .9), (.44, 1), (.34, 1), (.24, .9), (0, .85)]
P2 = [(.6, 0), (.66, .03), (.95, .5), (1, .72), (.8, .92), (.72, 1), (.6, 1), (.6, .9), (0, .8)]
P3 = [(.35, 0), (.4, .05), (.42, .1), (.85, .5), (1, 1), (.9, 1), (.75, .55), (0, .3)]
P4 = [(.7, 0), (.78, .03), (.8, .5), (.72, .62), (.3, .74), (.28, .95), (.36, 1), (.26, 1), (.2, .9), (0, .8)]
P5 = [(.5, 0), (.8, .12), (1, .35), (.96, .55), (.7, .7), (.62, .74), (.66, .86), (.8, 1), (.7, 1), (.52, .8), (0, .6)]
def ceramicas():
    # prateleiras na parede da esquerda
    for zz in (1.22, 1.68):
        caixa(props, '#E0BF97', (.27, 1.25, .045), T(XB + .15, -.02, zz), .008)
        for y in (-.5, .46): tubo(props, MADEIRA, [(XB + .02, y, zz - .2), (XB + .2, y, zz - .02)], .018, 4)
    linha = [(-.52, .26, .085, P1, [(.35, '#F0A58F'), (.42, CAL), (1, '#3F6FC6')]), (-.28, .17, .09, P2, [(.5, CAL), (.6, '#F0947C'), (1, CAL)]), (-.04, .33, .075, P4, [(.55, '#F0C95C'), (1, '#EDB64E')]), (.2, .14, .1, P3, [(.4, '#A8CFC4'), (1, '#C9E2DA')]), (.44, .24, .09, P5, [(.3, '#DCD5F5'), (.62, '#A99BDD'), (1, '#DCD5F5')])]
    for y, h, r, p, c in linha: peca(T(XB + .16, y, 1.243), h, r, p, c)
    linha = [(-.48, .2, .1, P2, [(1, '#7FA6E4')]), (-.22, .3, .08, P5, [(.35, CAL), (.42, ANIL), (.5, CAL), (.57, ANIL), (1, CAL)]), (.03, .13, .1, P3, [(1, '#F5B3A2')]), (.24, .27, .07, P1, [(.5, '#7CA583'), (1, '#A9C79A')]), (.47, .19, .09, P2, [(.55, '#F0A58F'), (1, '#F0C95C')])]
    for y, h, r, p, c in linha: peca(T(XB + .16, y, 1.703), h, r, p, c)
    # potes grandes no chão
    for x, y, h, r, p, c in [(-1.95, -.98, .52, .2, P1, [(.3, '#3F6FC6'), (.36, CAL), (.42, '#3F6FC6'), (.48, CAL), (1, '#6E95DD')]), (-1.62, -1.2, .34, .17, P2, [(.45, '#F8E3C4'), (.55, '#F0A58F'), (.65, '#F8E3C4'), (1, '#F0A58F')]), (-1.55, -.88, .24, .14, P5, [(.4, '#A8CFC4'), (1, '#B9D3C6')])]:
        peca(T(x, y, .07) @ RZ(R.random()), h, r, p, c, 12)
    # girassóis no pote azul
    for a, h in [(0, .42), (1.3, .5), (2.6, .36), (4, .46), (5.2, .4)]:
        b = V((-1.95, -.98, .55)); t = b + V((math.cos(a) * .15, math.sin(a) * .15, h)); f = lambda q: max(0, q.z - .55) * .35
        tubo(folhas, '#8FB58C', [b, b.lerp(t, .5) + V((0, 0, .04)), t], .009, 4, w=f, tampa=False); margarida(t, .11, '#F0C95C', '#B98A6A', 9, .7, .15)
        folha(folhas, '#8FB58C', b.lerp(t, .5), (math.cos(a + 1), math.sin(a + 1), .4), (0, 0, 1), .14, .6, f)
def mesa(M):
    caixa(props, '#E8CDA6', (.62, 1.12, .05), M @ T(0, 0, .68), .01)
    for i in range(3): caixa(props, '#CDA77C', (.02, 1.12, .004), M @ T(-.155 + i * .155, 0, .706))
    for a in (-1, 1):
        for b in (-1, 1): caixa(props, MADEIRA, (.055, .055, .66), M @ T(a * .25, b * .48, .33), .008)
        caixa(props, MADEIRA, (.03, .92, .07), M @ T(a * .25, 0, .61))
    caixa(props, MADEIRA, (.5, .95, .03), M @ T(0, 0, .2), .006); Z = .706
    # pote de pincéis
    peca(M @ T(.08, .38, Z), .17, .075, [(.85, 0), (.95, .05), (1, 1), (.88, 1), (.85, .3), (0, .3)], [(.5, CAL), (.62, ANIL), (1, CAL)], 10)
    for k in range(8):
        a = TAU * k / 8; d = V((math.cos(a) * .22, math.sin(a) * .22, 1)).normalized(); b = V((.08, .38, Z + .06)); L = R.uniform(.22, .3)
        tubo(props, esc(['#E8CDA6', '#F0947C', '#3F6FC6', '#F0C95C']), [b, b + d * L], .0065, 4, M); tubo(props, '#C9C4C9', [b + d * L, b + d * (L + .03)], .008, 5, M); tubo(props, esc(['#C9B8AE', '#3F6FC6', '#F0947C', '#7CA583']), [b + d * (L + .03), b + d * (L + .065), b + d * (L + .085)], [.009, .011, .002], 5, M)
    # tubos de tinta
    for i, c in enumerate(['#F0947C', '#F0C95C', '#3F6FC6', '#A9C79A', '#A99BDD']):
        Q = M @ T(.17 - (i % 2) * .05, -.02 - i * .07, Z + .018) @ RZ(R.uniform(-.5, .5)); caixa(props, CAL, (.1, .032, .03), Q, .006); caixa(props, c, (.04, .034, .032), Q @ T(-.008, 0, 0), .004); torno(props, c, [(.012, 0), (.012, .022)], 6, Q @ T(.05, 0, 0) @ RY(math.pi / 2))
    # bule, xícara, laranjas
    Q = M @ T(-.13, .1, Z); torno(props, lambda p: CAL if p.z > .035 else '#A8CFC4', [(.05, 0), (.085, .03), (.095, .075), (.07, .12), (.035, .13), (.03, .14), (.012, .15), (.016, .165), (0, .172)], 10, Q)
    tubo(props, CAL, [(0, .08, .06), (0, .13, .085), (0, .155, .13)], [.02, .014, .01], 6, Q); tubo(props, CAL, [(0, -.08, .1), (0, -.14, .1), (0, -.14, .05), (0, -.085, .035)], .009, 5, Q)
    for dx, dy in ((-.1, -.13),): Q = M @ T(dx, dy, Z); torno(props, CAL, [(.07, 0), (.075, .01), (.04, .008), (0, .008)], 10, Q); torno(props, lambda p: '#8A5A3C' if p.z > .03 and p.xy.length < .025 else '#F6CFD8', [(.025, .008), (.045, .06), (.038, .06), (.03, .045), (0, .045)], 10, Q)
    Q = M @ T(-.05, -.38, Z); peca(Q, .09, .14, P3, [(.4, ANIL), (1, '#7FA6E4')])
    for x, y, z in [(-.05, .02, .07), (.05, .03, .075), (0, -.055, .07), (.005, .0, .125)]: bola(props, esc(['#E99A4B', '#EDA85A', '#E38B42']), .043, Q @ T(x, y, z), 1);
    folha(props, '#8FB58C', Q @ V((.005, 0, .165)), (.5, .3, .5), (0, 0, 1), .06)
    # cesto e telas embaixo
    torno(props, PALHA, [(.13, 0), (.17, .16), (.18, .17), (.155, .17), (.12, .05), (0, .05)], 10, M @ T(0, .22, .215));
    for i, c in enumerate(['#F6CFD8', '#7FA6E4', '#F0C95C']): tubo(props, c, [(-.05 + i * .05, .2, .28), (-.07 + i * .07, .22, .48)], .025, 6, M)

def tela(S, M, w, h, prof=.035, cor_l=CAL, frente=None):
    """tela esticada; frente em -Y local"""
    caixa(S, '#EFE7E2', (w, prof, h), M, .005, jit=.01)
    if frente: frente(S, M @ T(0, -prof / 2 - .002, 0), w, h)
def paisagem(cores):
    def f(S, M, w, h):
        n = len(cores); m = 8; ant = [-h * .46] * (m + 1)
        for i, c in enumerate(cores):
            topo = [h * .46 if i == n - 1 else -h * .46 + h * .92 * (i + 1) / n + R.uniform(-.06, .06) * h for _ in range(m + 1)]
            vs = [(-w * .46 + w * .92 * k / m, 0, ant[k]) for k in range(m + 1)] + [(-w * .46 + w * .92 * k / m, 0, topo[k]) for k in range(m + 1)]
            S.add(vs, [(k, k + 1, m + 2 + k, m + 1 + k) for k in range(m)], c, M, jit=.09); ant = topo
    return f
C = V((-.3, 1.0, 1.32)); NQ = V((.35, -.937, 0)).normalized(); UQ = V((-NQ.y, NQ.x, 0)); QW, QH = 1.26, .84; INCL = .09
def cavalete(M):
    """local: frente em -Y, base em z=0"""
    m = '#E0BF97'
    for s in (-1, 1): tubo(props, m, [(s * .42, -.12, .0), (s * .07, .09, 2.02)], [.028, .024], 4)
    tubo(props, m, [(0, .62, 0), (0, .1, 1.95)], [.026, .022], 4)
    caixa(props, MADEIRA, (1.0, .1, .05), M0(M, 0, -.065, .855), .008); caixa(props, m, (.66, .04, .06), M0(M, 0, -.03, .42), .006)
    caixa(props, MADEIRA, (.14, .08, .07), M0(M, 0, .06, 1.79), .008)
def M0(M, x, y, z): return T(x, y, z)
def objetos():
    a = math.atan2(NQ.x, -NQ.y); base = T(C.x, C.y, 0) @ RZ(a)
    props.M = base @ T(0, .05, .07); cavalete(None)
    props.M = Matrix(); QM = T(*C) @ RZ(a) @ RX(-INCL); tela(props, QM, QW, QH, .045, frente=paisagem(['#A9C79A', '#C9DDB6', '#8FB0EE', '#C3D5F8', '#F6CFD8', '#FDFDFF']))
    # telas pela casa
    tela(props, T(.02, YA - .06, 1.72) @ RY(.0), .5, .38, .03, frente=paisagem(['#7CA583', '#A9C79A', '#F0C95C', '#DCD5F5', '#F2F4FB']))
    tela(props, T(.42, YA - .05, 1.28), .3, .36, .03, frente=paisagem([ANIL, '#7FA6E4', '#C3D5F8', '#FDFDFF']))
    for x, w, h, i, f in [(-.62, .55, .7, .16, None), (-.42, .42, .5, .24, paisagem(['#A99BDD', '#F0947C', '#F5B3A2', '#F0C95C']))]: tela(props, T(x + .5, YA - .14 - i * .6, h / 2 + .07) @ RX(-i), w, h, .03, frente=f)
    mesa(T(-2.32, -.42, .07))
    # tapete
    n = 13; TM = T(-.86, .18, .072) @ RZ(a); cs = ['#DCD5F5', '#FDFDFF', '#7FA6E4', '#FDFDFF', '#F5B3A2', '#F0C95C', '#DCD5F5', '#F0C95C', '#F5B3A2', '#FDFDFF', '#7FA6E4', '#FDFDFF', '#DCD5F5']
    for i in range(n): caixa(props, cs[i], (1.5 / n, 1.05, .014), TM @ T(-.75 + 1.5 * (i + .5) / n, 0, 0), jit=.03)
    for s in (-1, 1):
        for i in range(22): caixa(props, CAL, (.05, .006, .006), TM @ T(s * .775, -.5 + i * .0476, 0))
    # regador
    Q = T(1.35, 1.95, .07) @ RZ(2.4); torno(props, '#A8CFC4', [(.1, 0), (.11, .02), (.1, .2), (.07, .23), (.05, .23), (0, .2)], 10, Q); tubo(props, '#93BDB2', [(.09, 0, .06), (.24, 0, .2), (.27, 0, .235)], [.02, .013, .012], 5, Q); torno(props, '#93BDB2', [(.012, 0), (.04, .035), (0, .04)], 8, Q @ T(.27, 0, .235) @ RY(.9)); tubo(props, '#93BDB2', [(-.09, 0, .18), (-.19, 0, .17), (-.17, 0, .08), (-.1, 0, .05)], .01, 5, Q)
    # banquinho com potes de tinta ao lado da pintora
    B = T(-.2, -.12, .07); torno(props, '#E0BF97', [(.17, .34), (.18, .35), (.18, .385), (0, .385)], 10, B)
    for k in range(3): t = TAU * k / 3; tubo(props, MADEIRA, [(math.cos(t) * .17, math.sin(t) * .17, 0), (math.cos(t) * .11, math.sin(t) * .11, .35)], .017, 5, B)
    for x, y, c in [(-.07, .05, '#F0947C'), (.06, .07, '#F0C95C'), (.0, -.07, '#7FA6E4')]: torno(props, lambda p, c=c: c if p.z > .05 and p.xy.length < .035 else CAL, [(.04, 0), (.045, .07), (.036, .07), (.034, .055), (0, .055)], 9, B @ T(x, y, .385))
    # lanternas de papel sob a pérgola
    for x, y, z in [(-1.35, 1.6, 2.15)]: torno(props, '#F6E3B0', [(.05, 0), (.13, .07), (.15, .15), (.13, .23), (.05, .3)], 9, T(x, y, z - .15), jit=.02); tubo(props, '#CDB99A', [(x, y, z + .15), (x, y, 2.5)], .004, 3)

# ---------------------------------------------------------------- ipê
def ipe():   # a oliveira
    p = [(2.28, 2.2, -.1), (2.34, 2.12, .4), (2.16, 2.04, .85), (2.26, 1.9, 1.3), (2.12, 1.86, 1.85)]; cs = '#BBA999'
    tubo(props, cs, p, [.17, .115, .1, .08, .05], 7); G = []
    for b, q, r in [((2.18, 2.02, .95), (1.68, 1.7, 1.85), .06), ((2.24, 1.92, 1.25), (2.68, 1.7, 1.95), .05), ((2.2, 1.9, 1.6), (2.3, 2.35, 2.25), .04), ((2.14, 1.88, 1.75), (1.95, 1.5, 2.3), .035)]:
        b, q = V(b), V(q); tubo(props, cs, [b, b.lerp(q, .5) + V((0, 0, -.07)), q], [r, r * .8, r * .45], 5); G.append(q)
    G += [V((2.12, 1.86, 2.3)), V((2.5, 2.05, 2.25)), V((1.8, 1.95, 2.15)), V((2.38, 1.55, 2.2)), V((2.12, 1.75, 2.6)), V((1.5, 1.6, 2.0)), V((2.75, 1.85, 2.15))]
    AM = ['#A9C9A6', '#BFD8B8', '#97BB9C', '#D4E4CB']
    for g in G:
        r = R.uniform(.22, .32); tom = lin(esc(AM)); bola(folhas, tom, (r * 1.15, r * 1.15, r * .72), T(*g) @ RZ(R.random() * 6), 2, .1, .08, .02)
        for _ in range(64):
            d = V((R.gauss(0, 1), R.gauss(0, 1), R.gauss(.1, 1))).normalized(); folha(folhas, esc(AM), g + V((d.x * r * 1.15, d.y * r * 1.15, d.z * r * .72)), d + d.orthogonal() * R.uniform(-.9, .9), d.orthogonal(), .13, .34, .1, .08, .05)
        for _ in range(3):
            d = V((R.gauss(0, 1), R.gauss(0, 1), R.gauss(-.2, .5))).normalized(); bola(folhas, '#7D86C4', (.022, .022, .032), T(*(g + V((d.x * r * 1.18, d.y * r * 1.18, d.z * r * .8)))), 1, 0, .08)
def nuvem(nome, pos, larg, n=9):
    s = Sopa(nome, 0); s.grupo = 3
    for i in range(n):
        f = (i / (n - 1) - .5) * 2; r = larg * (.27 - .13 * abs(f)) * R.uniform(.85, 1.2); bola(s, '#FFFFFF', (r * 1.15, r, r * .82), T(f * larg * .55, R.uniform(-.16, .16) * larg, R.uniform(-.05, .09) * larg - abs(f) * larg * .05), 2, .03)
    s.v = [V(pos) + p for p in s.v]; return s
# ---------------------------------------------------------------- pintora (partes separadas para animar)
PELE, CABELO = '#D39A78', '#5B4252'
P0 = V((-1.0, .02, .085)); FR = (C + UQ * -.05 - P0); FR.z = 0; FR.normalize(); PM = T(*P0) @ RZ(math.atan2(FR.y, FR.x) - math.pi / 2)   # local: frente +Y, direita +X
corpo, cabeca, braco, ante = Sopa('pintora_corpo', .03), Sopa('pintora_cabeca', .025), Sopa('pintora_braco', .03), Sopa('pintora_ante', .03)
OMB, PESC = PM @ V((.185, .035, .985)), PM @ V((0, .01, 1.075)); LB, LA = .27, .60   # braço; cotovelo até a ponta do pincel
def anel(c, rx, ry, seg=12, inc=0, forma=None):
    o = []
    for k in range(seg):
        a = TAU * k / seg; x, y = rx * math.cos(a), ry * math.sin(a); q = forma(a) if forma else 1; o.append((c[0] + x * q, c[1] + y * q * math.cos(inc), c[2] + y * q * math.sin(inc)))
    return o
def pintora():
    S = corpo; S.M = PM; VEST, AV = '#7FA6E4', '#FFFFFF'
    # banco
    torno(S, '#E0BF97', [(.17, .44), (.185, .455), (.185, .49), (0, .49)], 10)
    for k in range(4): t = TAU * (k + .5) / 4; tubo(S, MADEIRA, [(math.cos(t) * .19, math.sin(t) * .19, 0), (math.cos(t) * .12, math.sin(t) * .12, .45)], .018, 5)
    # saia: do quadril aos joelhos e cai até a canela, com pregas
    pg = lambda a: 1 + .05 * math.sin(a * 6)
    perfis(S, VEST, [anel((0, -.03, .64), .13, .105, 14), anel((0, -.02, .55), .2, .165, 14, .15), anel((0, .1, .53), .225, .125, 14, 1.15), anel((0, .3, .52), .22, .1, 14, 1.35), anel((0, .4, .47), .225, .1, 14, .7, pg), anel((0, .43, .33), .24, .115, 14, .1, pg), anel((0, .45, .17), .265, .15, 14, 0, lambda a: 1 + .1 * math.sin(a * 6))], jit=.05)
    # tronco e gola
    perfis(S, VEST, [anel((0, -.03, .62), .135, .105, 12), anel((0, -.015, .78), .155, .115, 12), anel((0, .0, .92), .175, .115, 12), anel((0, .005, 1.0), .165, .095, 12), anel((0, .01, 1.045), .075, .065, 12)], jit=.04)
    perfis(S, CAL, [anel((0, .01, 1.03), .1, .085, 12), anel((0, .012, 1.06), .06, .055, 12)])
    perfis(S, PELE, [anel((0, .012, 1.04), .047, .047, 8), anel((0, .02, 1.13), .043, .045, 8)])
    # avental: peitilho, colo e queda
    def painel(sec):
        vs = []; n = len(sec[0]); [vs.extend(s) for s in sec]; fs = [(i * n + k, i * n + k + 1, (i + 1) * n + k + 1, (i + 1) * n + k) for i in range(len(sec) - 1) for k in range(n - 1)]; S.add(vs, fs + [tuple(reversed(f)) for f in fs], AV, jit=.03)
    def fx(y, z, w, cv, n=6): return [(w * (2 * k / n - 1), y - cv * (2 * k / n - 1) ** 2, z) for k in range(n + 1)]
    painel([fx(.125, .97, .085, .02), fx(.128, .85, .11, .035), fx(.105, .68, .135, .05), fx(.17, .655, .16, .03), fx(.34, .635, .18, .03)[:]])
    painel([[(x, y, z - .05 * (abs(x) / .19) ** 3) for x, y, z in fx(.1, .665, .15, .0)], [(x, y, z - .05 * (abs(x) / .19) ** 3) for x, y, z in fx(.3, .638, .185, 0)], fx(.46, .575, .19, .04), fx(.525, .47, .19, .05), fx(.56, .33, .195, .06), fx(.61, .2, .2, .07)])
    for x, y, z, c in [(-.06, .565, .4, '#F0947C'), (.07, .59, .29, '#F0C95C'), (.02, .55, .45, '#7FA6E4'), (.1, .43, .605, '#A99BDD'), (-.03, .13, .86, '#F0C95C')]: bola(S, c, (.02, .006, .017) if z < .55 or z > .7 else (.02, .017, .006), T(x, y, z), 1, .15)
    for s in (-1, 1): tubo(S, AV, [(s * .08, .125, .965), (s * .085, .07, 1.045), (s * .07, -.06, 1.03), (-s * .03, -.13, .85), (-s * .09, -.125, .7)], .011, 4)
    tubo(S, AV, anel((0, -.03, .665), .148, .122, 12) + [anel((0, -.03, .665), .148, .122, 12)[0]], .013, 4)
    for s in (-1, 1): folha(S, AV, (0, -.155, .67), (s, -.25, .35), (0, -1, 0), .11, .7, 0, .25, .2); tubo(S, AV, [(0, -.155, .665), (s * .035, -.18, .57), (s * .055, -.185, .49)], [.012, .013, .016], 4)
    # pés com tamancos
    for s in (-1, 1): tubo(S, PELE, [(s * .09, .44, .2), (s * .09, .45, .05)], .034, 6); perfis(S, '#F0A58F', [anel((s * .09, .4, .03), .035, .03, 8, 1.57), anel((s * .09, .5, .035), .047, .035, 8, 1.57), anel((s * .09, .58, .022), .03, .02, 8, 1.57)])
    # braço esquerdo segurando a paleta
    perfis(S, VEST, [anel((-.165, .02, 1.0), .05, .055, 8), anel((-.215, .03, .95), .068, .066, 8), anel((-.24, .05, .84), .072, .068, 8), anel((-.24, .07, .77), .045, .045, 8)])
    tubo(S, PELE, [(-.24, .06, .79), (-.235, .08, .73), (-.19, .2, .74), (-.16, .3, .77)], [.036, .036, .032, .025], 7); bola(S, PELE, (.034, .045, .026), T(-.155, .33, .78), 1)
    Q = T(-.13, .4, .805) @ RX(-.15) @ RY(-.12) @ RZ(.4)
    torno(S, '#E8CDA6', [(.15, 0), (.155, .006), (.15, .012)], 14, Q @ SC(1.25, .9, 1), onda=lambda a, z: 1 - .28 * math.exp(-((a - 4.0) / .35) ** 2))
    for i, c in enumerate(['#FDFDFF', '#F0C95C', '#F0947C', '#DCD5F5', '#A99BDD', '#7FA6E4', '#3F6FC6', '#A9C79A']): a = .1 + i * .42; bola(S, c, (.02, .019, .012), Q @ T(.145 * math.cos(a), .1 * math.sin(a), .014), 1, .2)
    # cabeça
    S = cabeca; S.M = PM; H = V((0, .035, 1.215))
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=2, radius=1)
    for v in b.verts:
        x, y, z = v.co; k = 1 - .16 * max(0, -z) ** 1.5; v.co = V((x * .098 * k, y * .108 * (1 - .06 * max(0, -z)), z * .122))
    S.bm(b, PELE, T(*H), jit=.02)
    S.add([(-.013, .103, 1.2), (.013, .103, 1.2), (0, .127, 1.193), (0, .1, 1.232)], [(0, 1, 2), (1, 3, 2), (3, 0, 2)], '#9C5F42', T(0, .035, 0) @ T(0, 0, 0))
    for s in (-1, 1):
        tubo(S, CABELO, [(s * .022, .134, 1.216), (s * .038, .131, 1.209), (s * .056, .121, 1.217)], .0035, 4); tubo(S, CABELO, [(s * .02, .137, 1.25), (s * .04, .134, 1.258), (s * .058, .122, 1.25)], .004, 4); bola(S, '#D9826C', (.016, .005, .011), T(s * .056, .121, 1.182) @ RZ(-s * .45), 1)
        bola(S, PELE, (.012, .02, .027), T(s * .098, .025, 1.21), 1); bola(S, NAPOLES, .009, T(s * .103, .03, 1.176), 0)
    tubo(S, '#B0523F', [(-.02, .136, 1.152), (0, .139, 1.146), (.02, .136, 1.152)], [.003, .005, .003], 4)
    cs = []   # calota: aberta no rosto, desce até a nuca
    for z, k0 in ((.075, .15), (.04, .22), (0, .33), (-.04, .42), (-.075, .52)):
        rr = math.sqrt(max(.1, 1 - (z / .15) ** 2)); cs.append([(rr * .113 * math.sin(k0 * math.pi + (2 - 2 * k0) * math.pi * k / 12), rr * .121 * math.cos(k0 * math.pi + (2 - 2 * k0) * math.pi * k / 12) - .004, z) for k in range(13)])
    vs = [p for c in cs for p in c] + [(0, .02, .125)]; fs = [(i * 13 + k, (i + 1) * 13 + k, (i + 1) * 13 + k + 1, i * 13 + k + 1) for i in range(4) for k in range(12)] + [(k, k + 1, 65) for k in range(12)] + [(12, 0, 65)]
    S.add(vs, fs + [tuple(reversed(f)) for f in fs], CABELO, T(*H), jit=.12)
    for s in (-1, 1): folha(S, CABELO, H + V((s * .07, .09, .06)), (s * .5, -.1, -1), (s, .6, 0), .1, .5, 0, .1, 0)
    bola(S, CABELO, (.058, .05, .053), T(0, -.105, 1.18), 1, .08, jit=.12); tubo(S, '#F0947C', anel((0, -.082, 1.185), .036, .036, 8, 1.4) + [anel((0, -.082, 1.185), .036, .036, 8, 1.4)[0]], .009, 4)
    # chapéu de palha
    Q = T(0, .02, 1.275) @ RX(.13); on = lambda a, z: 1 + .035 * math.sin(a * 3 + 1)
    torno(S, lambda p: '#3F6FC6' if .012 < p.z < .05 and p.xy.length < .128 else esc(['#E3C27C', '#EBCF90', '#D8B369']), [(.245, -.028), (.255, -.018), (.13, .012), (.121, .05), (.112, .1), (.07, .125), (0, .13)], 14, Q, onda=on, jit=.04); torno(S, '#C9A15C', [(0, .001), (.11, .001), (.245, -.031)], 14, Q, onda=on)
    # braço direito: ombro na origem, estica em -Z
    S = braco; S.M = Matrix(); perfis(S, VEST, [anel((0, 0, .035), .045, .045, 8), anel((0, 0, -.03), .07, .068, 8), anel((0, 0, -.15), .074, .072, 8), anel((0, 0, -.2), .046, .046, 8)]); tubo(S, PELE, [(0, 0, -.18), (0, 0, -LB)], [.036, .034], 7); bola(S, PELE, .034, T(0, 0, -LB), 1)
    S = ante; S.M = Matrix(); tubo(S, PELE, [(0, 0, 0), (0, 0, -.1), (0, 0, -.215)], [.034, .032, .023], 7)
    bola(S, PELE, (.028, .02, .04), T(0, 0, -.25), 1)
    for k in range(3): tubo(S, PELE, [(-.017 + k * .014, .016, -.265), (-.012 + k * .011, .033, -.288), (-.004 + k * .006, .02, -.312)], [.0085, .008, .006], 5)
    tubo(S, PELE, [(.02, .0, -.25), (.024, .016, -.285), (.008, .012, -.31)], [.009, .008, .006], 5)
    tubo(S, '#E8CDA6', [(0, -.03, -.16), (0, .018, -.31), (0, .018, -.47)], [.005, .0085, .007], 6); tubo(S, '#D5CFD4', [(0, .018, -.47), (0, .018, -.52)], .0095, 6); tubo(S, '#F0947C', [(0, .018, -.52), (0, .018, -.56), (0, .018, -LA)], [.011, .014, .002], 6)

def ik(alvo):
    """matrizes do braço e do antebraço para a ponta do pincel chegar ao alvo, com o cotovelo para baixo e para fora"""
    d = V(alvo) - OMB; L = min(d.length, LB + LA - .001); u = d.normalized(); a = (LB * LB - LA * LA + L * L) / (2 * L); h = math.sqrt(max(0, LB * LB - a * a))
    polo = PM.to_3x3() @ V((.55, -.2, -1)); polo = (polo - u * polo.dot(u)).normalized(); cot = OMB + u * a + polo * h; pt = OMB + u * L
    return T(*OMB) @ mira(cot - OMB), T(*cot) @ mira(pt - cot)

# ---------------------------------------------------------------- gato no muro
rabo = Sopa('gato_rabo', .03); GATO = V((XB - .06, -1.62, 0))
def gato():
    z = altB(GATO.y) + .13; M = T(GATO.x, GATO.y, z) @ RZ(-math.pi / 2 - .5) @ SC(1.15); S = props; c = '#EFA95E'; c2 = '#CB7A3B'; f = lambda p: c2 if math.sin(p.z * 70 + p.y * 30) > .45 and p.y < .06 else c
    perfis(S, f, [anel((0, -.09, .0), .075, .1, 10), anel((0, -.085, .07), .085, .1, 10), anel((0, -.04, .16), .068, .075, 10), anel((0, .0, .24), .05, .05, 10)], M, jit=.05)
    for s in (-1, 1): tubo(S, c, [(s * .03, .02, .18), (s * .032, .045, .0)], [.028, .02], 6, M); bola(S, CAL, (.022, .032, .014), M @ T(s * .032, .055, .008), 1); bola(S, c, (.04, .07, .05), M @ T(s * .065, -.05, .04), 1)
    bola(S, CAL, (.04, .03, .055), M @ T(0, .035, .17), 1); H = M @ T(0, .035, .29); bola(S, f, (.066, .058, .056), H, 2)
    for s in (-1, 1): S.add([(s * .058, .0, .03), (s * .018, .005, .052), (s * .046, .0, .1), (s * .04, .025, .04)], [(0, 1, 2), (1, 3, 2), (3, 0, 2)] if s < 0 else [(1, 0, 2), (3, 1, 2), (0, 3, 2)], c2, H); tubo(S, BERIN, [(s * .015, .056, .008), (s * .026, .055, .003), (s * .037, .048, .009)], .0028, 4, H)
    bola(S, CAL, (.026, .02, .017), H @ T(0, .047, -.02), 1); bola(S, '#C4614F', (.006, .005, .005), H @ T(0, .067, -.01), 0)
    rabo.M = Matrix(); o = V((XB + .03, GATO.y + .1, z + .03)); tubo(rabo, lambda p: c2 if math.sin(p.z * 60) > .2 else c, [(0, 0, 0), (.06, 0, -.05), (.09, 0, -.2), (.06, 0, -.34), (.02, 0, -.4)], [.024, .023, .021, .02, .012], 7); return o

# ================================================================ montar
terreno(); piso(); parede(None, altA, -3, 2.95, 'A'); parede(None, altB, -2.6, 2.84, 'B')
janela(-1.72); porta(1.42); pergola(); jardim(); vasos(); trepadeiras(); ceramicas(); objetos(); ipe(); pintora(); RABO = gato()
NUV = [nuvem('nuvem_a', (-1.2, -2.6, -1.75), 3.6, 11), nuvem('nuvem_b', (2.5, .4, -1.7), 3.4, 11), nuvem('nuvem_c', (-3.1, 1.4, -1.3), 2.2, 8), nuvem('nuvem_d', (2.2, -3.0, -2.1), 2.6, 8), nuvem('nuvem_e', (3.7, 2.9, 1.5), 1.1, 6), nuvem('nuvem_f', (-3.7, -2.6, .55), .9, 6)]
def poda(S, fora):
    k = []
    for i, f in enumerate(S.f):
        a, b, c = (S.v[j] for j in f[:3]); n = (b - a).cross(c - a); n = n.normalized() if n.length > 1e-9 else n
        if not fora(n, sum((S.v[j] for j in f), V()) / len(f)): k.append(i)
    S.f, S.c, S.w, S.i = [S.f[i] for i in k], [S.c[i] for i in k], [S.w[i] for i in k], [S.i[i] for i in k]
poda(chao, lambda n, p: n.z < -.5)
O = {}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'estudio.py'), encoding='utf8').read())
# água: malha em faixa, u atravessa (0..1), v em metros ao longo do rio; cai na borda do bloco
def agua():
    vs, uvs, fs, ex = [], [], [], []; K = 10; P = []; acc = 0
    fim = [i for i, p in enumerate(RIO) if p.y >= -3.0][-1]; ini = [i for i, p in enumerate(RIO) if p.x <= 3.0][0]
    A = RIO[ini - 1].lerp(RIO[ini], (3.0 - RIO[ini - 1].x) / (RIO[ini].x - RIO[ini - 1].x)); Bp = RIO[fim].lerp(RIO[fim + 1], (RIO[fim].y + 3.0) / (RIO[fim].y - RIO[fim + 1].y))
    pts = [(A, (ini - .5) / (len(RIO) - 1))] + [(RIO[i], i / (len(RIO) - 1)) for i in range(ini, fim + 1)] + [(Bp, (fim + .5) / (len(RIO) - 1))]
    fino = []
    for (p, t), (q, s) in zip(pts[:-1], pts[1:]):
        for k in range(3): fino.append((p.lerp(q, k / 3), t + (s - t) * k / 3))
    fino.append(pts[-1]); n = len(fino); ant = None
    for i, (p, t) in enumerate(fino):
        d = (fino[min(i + 1, n - 1)][0] - fino[max(i - 1, 0)][0]).normalized(); x = V((-d.y, d.x, 0))
        if i == 0: x = V((0, 1, 0)) * (1 if x.y > 0 else -1)
        if i == n - 1: x = V((1, 0, 0)) * (1 if x.x > 0 else -1)
        if ant is not None: acc += (p - ant).length
        ant = p; m = meia(t) + .07
        for k in range(K + 1):
            q = p + x * m * (2 * k / K - 1); q.x = min(q.x, 3.0); q.y = max(q.y, -3.0); q.z = nivel(t); vs.append(q); uvs.append((k / K, acc)); ex.append((sm(.38, .46, t) * sm(.52, .45, t), 0))
    zc = nivel(1)
    for j in range(1, 15):   # queda na borda
        f = j / 14; h = .08 * math.sin(min(1, f * 3) * math.pi / 2)
        for k in range(K + 1): b = vs[(n - 1) * (K + 1) + k]; g = (2 * k / K - 1); vs.append(V((b.x - g * .1 * f, -3.0 - h - .03 * f, zc - f * 1.35))); uvs.append((k / K, acc + f * 1.35)); ex.append((.6, f))
    N = n + 14
    for i in range(N - 1):
        for k in range(K): a = i * (K + 1) + k; fs.append((a, a + K + 1, a + K + 2, a + 1))
    me = bpy.data.meshes.new('agua'); me.from_pydata(vs, [], fs); u = me.uv_layers.new(name='UVMap'); e = me.uv_layers.new(name='Extra')
    for l in me.loops: u.data[l.index].uv = uvs[l.vertex_index]; e.data[l.index].uv = ex[l.vertex_index]
    o = bpy.data.objects.new('agua', me); bpy.context.scene.collection.objects.link(o); me.update()
    if me.polygons[0].normal.z < 0: me.flip_normals()
    m = bpy.data.materials.new('agua'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*lin('#6FA7C4'), 1); b.inputs['Alpha'].default_value = .62; b.inputs['Roughness'].default_value = .15; me.materials.append(m)
    return o, acc
O['agua'], COMP = agua()

def dados():
    g = lambda v: [round(v[0], 4), round(v[2], 4), round(-v[1], 4)]; m = O['agua'].data; blob = []
    for l in m.loop_triangles: pass
    return {'quadro': {'c': g(C), 'n': g(NQ), 'u': g(UQ), 'w': QW, 'h': QH}, 'ombro': g(OMB), 'lb': LB, 'la': LA, 'polo': g(PM.to_3x3() @ V((.55, -.2, -1))), 'frente': g(PM.to_3x3() @ V((0, 1, 0))), 'pescoco': g(PESC), 'rabo': g(RABO), 'agua': {'comp': round(COMP, 3)}, 'pedras': [[round(x, 3), round(-y, 3), round(q, 3)] for x, y, q in PEDRAS], 'xicara': g(T(-2.32, -.42, .07) @ V((-.1, -.13, .77)))}
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['exportar']
if args[0] == 'exportar':
    import numpy as np
    cabeca.v = [p - PESC for p in cabeca.v]; TODAS = [chao, paredes, props, folhas, corpo, cabeca, braco, ante, rabo] + NUV
    exporta(TODAS, PROJ + '/modelos', 'patio', dados()); exporta(ESTUDIO, PROJ + '/modelos', 'estudio', {'tela': TELA})
    me = O['agua'].data; me.calc_loop_triangles(); nl = len(me.loops); u = np.empty(nl * 2, np.float32); me.uv_layers[0].uv.foreach_get('vector', u); e = np.empty(nl * 2, np.float32); me.uv_layers[1].uv.foreach_get('vector', e); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); vi = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', vi)
    t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('loops', t); P = co.reshape(-1, 3)[vi][:, [0, 2, 1]] * [1, 1, -1]; np.hstack([P, u.reshape(-1, 2), e.reshape(-1, 2)])[t].astype('<f4').tofile(PROJ + '/modelos/agua.bin')
if args[0] in ('refs', 'previa'):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'GPU'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
    for d in pr.devices: d.use = d.type == 'OPTIX'
    MAT = chapado(); sun = bpy.data.lights.new('sol', 'SUN'); sun.energy = 3.1; sun.angle = .02; sun.color = (1, .95, .86); so = bpy.data.objects.new('sol', sun); so.rotation_euler = V((-.62, .78, -1.02)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(so)
    w = bpy.data.worlds.new('ceu'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.78, .84, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8; sc.view_settings.view_transform = 'Standard'; cy.samples = 48; cy.use_denoising = True; sc.render.film_transparent = True; sc.render.image_settings.color_mode = 'RGBA'; O['agua'].hide_render = True
    def camera(p, l, f):
        c = bpy.data.cameras.new('c'); c.sensor_fit = 'VERTICAL'; c.angle = math.radians(f); o = bpy.data.objects.new('c', c); o.location = p; o.rotation_euler = (V(l) - V(p)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o); sc.camera = o
    os.makedirs(PROJ + '/3d/saida', exist_ok=True)
    for s, alt, z in ESTUDOS:
        o = s.obj(MAT); camera((1.2, -4.2, 2.1), (0, 0, z), alt); sc.render.resolution_x = sc.render.resolution_y = 1000; sc.render.filepath = f'{PROJ}/3d/saida/{s.nome}.png'; bpy.ops.render.render(write_still=True); o.hide_render = True
