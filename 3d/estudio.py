# Objetos do estúdio, bustos dos mestres, tripé e os estudos das três técnicas (executado dentro de patio.py)
ESTUDIO, ESTUDOS = [], []
def sopa(nome):
    s = Sopa(nome, .008); ESTUDIO.append(s); return s
def poca(S, c, r, M=None, a=0, n=26):
    torno(S, c, [(r, 0), (r * 1.0, .012), (r * .93, .03), (r * .5, .036), (0, .036)], n, M, giro=a, onda=lambda t, z: 1 + .16 * math.sin(t * 3 + a) + .1 * math.sin(t * 5 + 2 * a) + .05 * math.sin(t * 9))
# tubo de tinta espremido
S = sopa('b_tubo'); c = ANIL; M = T(-.12, 0, .2) @ RZ(-.45)
def sec(x, ry, rz, n=14): return [(x, ry * math.cos(TAU * k / n), rz * math.sin(TAU * k / n)) for k in range(n)]
perfis(S, lambda p: c if -.18 < p.x < .3 else '#FFFFFF', [sec(-.72, .2, .012), sec(-.62, .2, .02), sec(-.55, .2, .05), sec(-.18, .19, .13), sec(-.17, .19, .131), sec(.3, .175, .17), sec(.31, .175, .17), sec(.4, .17, .17), sec(.46, .1, .1)], M)
for k in range(3): caixa(S, '#E3EAF5', (.012, .4, .03 + .0 * k), M @ T(-.715 + k * .03, 0, 0))
torno(S, '#FFFFFF', [(.075, 0), (.075, .1), (.05, .1), (.05, .06), (0, .06)], 12, M @ T(.45, 0, 0) @ RY(math.pi / 2))
q = catmull([M @ V((.5, 0, 0)), M @ V((.66, .0, -.07)), M @ V((.78, -.12, -.15)), M @ V((.66, -.34, -.14)), M @ V((.42, -.42, -.14)), M @ V((.3, -.62, -.14)), M @ V((.52, -.72, -.13)), M @ V((.72, -.62, -.12))], 5); tubo(S, c, q, [.05] * (len(q) - 2) + [.035, .008], 9)
torno(S, '#FFFFFF', [(.09, 0), (.095, .02), (.075, .13), (0, .13)], 12, T(-.62, -.5, 0), onda=lambda a, z: 1 if round(a / TAU * 12) % 2 else .92)
# pote com pincéis
S = sopa('b_pinceis'); peca(T(0, 0, 0), .62, .3, P2, [(.42, '#FFFFFF'), (.5, ANIL), (.56, '#FFFFFF'), (.62, ANIL), (1, '#FFFFFF')], 14, s=S)
for k, (cc, tp) in enumerate([('#E8CDA6', ANIL), ('#F0A58F', '#F0C95C'), ('#FFFFFF', '#F0A58F'), (ANIL, '#A9C79A'), ('#F0C95C', '#A99BDD'), ('#E8CDA6', '#FFFFFF')]):
    a = TAU * k / 6 + .3; d = V((math.cos(a) * .3, math.sin(a) * .3, 1)).normalized(); b = V((-math.cos(a) * .05, -math.sin(a) * .05, .2)); L = R.uniform(.72, .98); g = 1.25 if k % 2 else 1
    tubo(S, cc, [b, b + d * L * .6, b + d * L], [.016 * g, .026 * g, .024 * g], 8); tubo(S, '#D6DFED', [b + d * L, b + d * (L + .13)], [.03 * g, .036 * g], 8); tubo(S, tp, [b + d * (L + .13), b + d * (L + .2), b + d * (L + .29), b + d * (L + .36)], [.036 * g, .052 * g, .036 * g, .003], 8)
# paleta em pé
S = sopa('b_paleta'); M = T(0, 0, .56) @ RX(-.3)
n = 34; cont = []
for k in range(n):
    a = TAU * k / n; q = 1 - .34 * math.exp(-((a - 5.35) / .32) ** 2); cont.append((.66 * math.cos(a) * q, .5 * math.sin(a) * q))
S.add([(x, -.03, y) for x, y in cont] + [(x, .03, y) for x, y in cont], [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(k, n + k, n + (k + 1) % n, (k + 1) % n) for k in range(n)], '#F0DAB8', M)
torno(S, '#C9A67C', [(.085, 0), (0, .001)], 14, M @ T(.28, -.031, -.2) @ RX(math.pi / 2))
for i, cc in enumerate([ANIL, '#8FB0EE', '#A9C79A', '#F0C95C', '#F0A58F', '#A99BDD', '#FFFFFF']): a = .5 + i * .62; bola(S, cc, (.095, .05, .085), M @ T(.44 * math.cos(a), -.04, .31 * math.sin(a)), 2, .07)
tubo(S, '#E8CDA6', [(.62, .22, 0), (.18, .16, .95)], [.03, .02], 6); tubo(S, '#E8CDA6', [(-.62, .22, 0), (-.18, .16, .95)], [.03, .02], 6)
# balde tombado
S = sopa('b_balde'); M = T(-.32, 0, .3) @ RZ(.35) @ RY(1.42)
torno(S, lambda p: '#F0C95C' if p.z > .3 and p.xy.length < .235 else ANIL if .2 < p.z < .36 and p.xy.length > .25 else '#FFFFFF', [(.27, 0), (.27, .2), (.27, .36), (.27, .54), (.29, .55), (.29, .59), (.24, .59), (.23, .34), (0, .34)], 18, M)
tubo(S, '#9FB0CC', [M @ V((.28 * math.cos(a), .28 * math.sin(a) , .47 + .32 * math.sin(a / 1.0) ** 2 * 0 + .0)) + V((0, 0, 0)) for a in [x * .26 for x in range(13)]], .012, 5)
poca(S, '#F0C95C', .5, T(.62, .12, 0) @ SC(1.25, .85, 1), .7); perfis(S, '#F0C95C', [[M @ V((.2 * math.cos(a), .2 * math.sin(a), .52)) for a in [TAU * k / 10 for k in range(10)]], [V((.42 + .1 * math.cos(a), .16 * math.sin(a) + .08, .16 + .06 * math.cos(a))) for a in [TAU * k / 10 for k in range(10)]], [V((.52 + .16 * math.cos(a), .2 * math.sin(a) + .1, .02)) for a in [TAU * k / 10 for k in range(10)]]])
for x, y, q in [(1.38, -.18, .07), (1.24, .5, .05), (.9, -.42, .045), (1.52, .2, .035)]: poca(S, '#F0C95C', q, T(x, y, 0), x, 14)
# café e ramo de oliveira
S = sopa('b_cafe'); torno(S, '#FFFFFF', [(.2, 0), (.5, .04), (.56, .085), (.5, .075), (.2, .035), (0, .035)], 20)
torno(S, lambda p: '#A97C5E' if p.xy.length < .27 and p.z > .38 else '#FFFFFF', [(.16, .04), (.2, .06), (.3, .22), (.335, .46), (.3, .46), (.275, .4), (0, .4)], 18)
tubo(S, ANIL, [(.326 * math.cos(TAU * k / 18), .326 * math.sin(TAU * k / 18), .43) for k in range(19)], .02, 5, tampa=False); tubo(S, '#FFFFFF', [(.31, 0, .38), (.46, 0, .39), (.5, 0, .28), (.42, 0, .18), (.27, 0, .17)], .032, 7)
def ramo_oliva(S, p, d, L, n=9, e=1):
    p, d = V(p), V(d).normalized(); up = V((0, 0, 1)); s = d.cross(up).normalized(); P = [p + d * L * k / 6 + up * .05 * math.sin(k * .6) for k in range(7)]; tubo(S, '#BBA999', P, [.014 * e] * 6 + [.005], 5)
    for k in range(n):
        q = p + d * L * (k + .8) / n + up * .05 * math.sin(k * .6); 
        for m in (-1, 1): folha(S, esc(['#A9C9A6', '#BFD8B8', '#97BB9C']), q, s * m + d * .8 + up * R.uniform(.1, .5), up, .19 * e, .34, 0, .08, .06)
        if k % 3 == 1: bola(S, '#8F97D2', (.03 * e, .03 * e, .042 * e), T(*(q + s * .05 - up * .02)), 1)
ramo_oliva(S, (-.75, -.42, .03), (1, -.12, .03), .95)
# ---------------------------------------------------------------- mestres: bustos
def busto(nome, pele, cabelo, roupa, tipo):
    S = sopa(nome); K = T(0, 0, 1.23) @ SC(3.1) @ T(0, -.02, -1.0)
    coluna(0, 0, 1.1, .2, S, T(0, 0, -.07)); torno(S, '#FFFFFF', [(.2, 1.03), (.22, 1.06), (.12, 1.13), (.15, 1.2)], 16)
    S.M = K @ RZ(math.pi)     # a cabeça da pintora olha para +Y; aqui olha para -Y
    sobe = lambda s, f: [(p[0], p[1], p[2] + f * (p[0] / .18) ** 2) for p in s]; perfis(S, roupa, [sobe(anel((0, .008, z), rx, ry, 11), f) for z, rx, ry, f in [(.962, .05, .045, 0), (.975, .12, .08, .012), (1.02, .168, .098, .004), (1.066, .152, .086, 0), (1.106, .082, .064, 0)]], jit=0); perfis(S, '#FFFFFF', [anel((0, .008, 1.09), .088, .07, 14), anel((0, .012, 1.12), .056, .053, 14)])
    perfis(S, pele, [anel((0, .012, 1.09), .05, .05, 10), anel((0, .02, 1.19), .046, .048, 10)]); H = V((0, .035, 1.275)); b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=2, radius=1)
    for v in b.verts: x, y, z = v.co; k = 1 - .16 * max(0, -z) ** 1.5; v.co = V((x * .098 * k, y * .108, z * .122))
    S.grupo = 7; S.bm(b, pele, T(*H), jit=0); S.add([(-.014, .138, 1.262), (.014, .138, 1.262), (0, .164, 1.253), (0, .134, 1.296)], [(0, 1, 2), (1, 3, 2), (3, 0, 2)], pele); S.grupo = None
    up = lambda s, p: T(0, 0, .06) @ V(p)
    for s in (-1, 1):
        tubo(S, '#4A3B4A', [up(s, (s * .02, .137, 1.216)), up(s, (s * .038, .134, 1.208)), up(s, (s * .056, .124, 1.217))], .0042, 4); tubo(S, cabelo, [up(s, (s * .018, .139, 1.25)), up(s, (s * .04, .137, 1.259)), up(s, (s * .06, .124, 1.25))], .0055, 4); bola(S, '#F0A58F', (.017, .005, .011), T(s * .056, .124, 1.243) @ RZ(-s * .45), 1); bola(S, pele, (.012, .02, .027), T(s * .1, .025, 1.27), 1)
    tubo(S, '#C96F5C', [up(1, (-.022, .136, 1.152)), up(1, (0, .14, 1.145)), up(1, (.022, .136, 1.152))], [.003, .0055, .003], 4)
    def calota(k, ab, desce=.075, esc_=1): 
        cs = [];
        for z, k0 in ((.112, ab * .5), (.075, ab), (.04, ab + .07), (0, ab + .18), (-.04, ab + .27), (-desce, ab + .37)):
            rr = math.sqrt(max(.16, 1 - (z / .15) ** 2)); cs.append([(rr * .115 * k * math.sin(k0 * math.pi + (2 - 2 * k0) * math.pi * i / 14), rr * .122 * k * math.cos(k0 * math.pi + (2 - 2 * k0) * math.pi * i / 14) - .004, z) for i in range(15)])
        vs = [p for c_ in cs for p in c_] + [(0, .0, .143 * k)]; fs = [(i * 15 + j, (i + 1) * 15 + j, (i + 1) * 15 + j + 1, i * 15 + j + 1) for i in range(5) for j in range(14)] + [(j, j + 1, 90) for j in range(14)] + [(14, 0, 90)]; S.add(vs, fs + [tuple(reversed(f)) for f in fs], cabelo, T(*H))
    if tipo == 0:   # coque e coroa de oliveira
        calota(1, .13); bola(S, cabelo, (.06, .055, .06), T(0, -.1, 1.33), 1, .06)
        for k in range(17):
            a = -.2 + (math.pi + .4) * k / 16
            for m in (-1, 1): p = V((.122 * math.cos(a), .125 * math.sin(a) + .03, 1.345 - .03 * math.sin(a))); d = V((-math.sin(a), math.cos(a), 0)) * (1 if a > math.pi / 2 else -1); folha(S, esc(['#A9C9A6', '#BFD8B8', '#97BB9C']), p, d * -1 + V((0, 0, m * .55)) + V((math.cos(a), math.sin(a), 0)) * .08, V((math.cos(a), math.sin(a), 0)), .046, .42, 0, .08, .05)
    elif tipo == 1:   # cachos, barba e óculos
        S.grupo = 9
        for k in range(60):
            d = V((R.gauss(0, 1), R.gauss(-.25, 1), R.gauss(.45, .8))).normalized()
            if d.y > .5 and d.z < .62 or d.z < -.45: continue
            q = R.uniform(.03, .042); bola(S, cabelo, q, T(H.x + d.x * .1, H.y + d.y * .108, H.z + d.z * .118) @ RZ(k), 1, .06)
        for k in range(46):
            a = R.uniform(-1.25, 1.25); z = R.uniform(-.125, -.052 - .022 * math.cos(a * 2)); q = R.uniform(.018, .028); rr = .1 * (1 - .8 * max(0, -z - .06) / .1)
            if abs(a) < .32 and z > -.075: continue
            bola(S, cabelo, q, T(math.sin(a) * rr * 1.0, H.y + math.cos(a) * rr * 1.07, H.z + z), 1, .06)
        S.grupo = None
        for s in (-1, 1): tubo(S, ANIL, [V((s * .04 + .029 * math.cos(TAU * k / 12), .146 - .012 * abs(math.cos(TAU * k / 12)) * (s * math.cos(TAU * k / 12) > 0), 1.274 + .027 * math.sin(TAU * k / 12))) for k in range(13)], .004, 4, tampa=False); tubo(S, ANIL, [(s * .069, .134, 1.277), (s * .1, .03, 1.28)], .0035, 4)
        tubo(S, ANIL, [(-.011, .147, 1.278), (.011, .147, 1.278)], .0035, 4)
    else:   # cabelo curto reto, franja, lenço e brincos
        calota(1.05, .1, .115); S.add([(-.085, .098, 1.33), (-.045, .135, 1.318), (0, .146, 1.313), (.045, .135, 1.318), (.085, .098, 1.33), (.07, .07, 1.385), (0, .085, 1.4), (-.07, .07, 1.385)], [(0, 1, 7), (1, 6, 7), (1, 2, 6), (2, 3, 6), (3, 5, 6), (3, 4, 5)], cabelo)
        for s in (-1, 1): perfis(S, cabelo, [[(s * (.098 + .016 * math.cos(TAU * k / 7)), .03 + .05 * math.sin(TAU * k / 7), z) for k in range(7)] for z in (1.33, 1.25, 1.17)]); bola(S, '#F0C95C', .014, T(s * .108, .085, 1.19), 1)
        tubo(S, '#F0A58F', [(.121 * math.cos(a), .126 * math.sin(a) + .028, 1.345 + .02 * math.sin(a)) for a in [TAU * k / 16 for k in range(17)]], .014, 5)
    S.M = Matrix()
busto('m_ines', '#C98C6B', '#4E3B4C', '#7FA6E4', 0); busto('m_tome', '#8E5F4A', '#3C3140', '#F3D27A', 1); busto('m_lia', '#F2CDB4', '#C77E5C', '#A9C79A', 2)
# ---------------------------------------------------------------- tripé com a tela (frente em -Y)
TELA = {'w': 1.6, 'h': 1.2, 'y': 1.42, 'z': .034}
S = sopa('tripe'); m = '#E8CDA6'
for s in (-1, 1): tubo(S, m, [(s * .74, .075, 0), (s * .1, .13, 2.35)], [.042, .034], 6)
tubo(S, m, [(0, 1.05, 0), (0, .17, 2.3)], [.04, .032], 6); caixa(S, '#D8B58C', (.3, .12, .12), T(0, .09, 2.24), .015); caixa(S, m, (1.0, .05, .08), T(0, -.04, .46), .01)
caixa(S, '#D8B58C', (1.45, .2, .07), T(0, -.07, .775), .012); caixa(S, m, (1.45, .03, .05), T(0, -.17, .82), .008); caixa(S, '#D8B58C', (.16, .1, .12), T(0, .01, 2.07), .012); caixa(S, m, (.09, .05, 1.5), T(0, .07, 1.55), .008)
caixa(S, '#FFFFFF', (1.6, .066, 1.2), T(0, 0, 1.42), .008)
for x, cc in [(-.5, ANIL), (.42, '#F0A58F')]: tubo(S, '#E8CDA6' if x < 0 else '#FFFFFF', [(x, -.1, .83), (x + .36, -.1, .83)], .014, 6); tubo(S, '#D6DFED', [(x + .36, -.1, .83), (x + .42, -.1, .83)], .018, 6); tubo(S, cc, [(x + .42, -.1, .83), (x + .46, -.1, .83), (x + .52, -.1, .83)], [.018, .024, .003], 6)
S = sopa('banco'); torno(S, m, [(.25, .5), (.27, .52), (.27, .56), (0, .56)], 14)
for k in range(3): a = TAU * k / 3 + .4; tubo(S, '#D8B58C', [(math.cos(a) * .27, math.sin(a) * .27, 0), (math.cos(a) * .16, math.sin(a) * .16, .52)], .026, 6)
for x, y, cc in [(-.1, .06, '#F0C95C'), (.1, .08, ANIL), (.0, -.12, '#A9C79A')]: torno(S, lambda p, cc=cc: cc if p.z > .1 and p.xy.length < .062 else '#FFFFFF', [(.07, 0), (.075, .13), (.062, .13), (.06, .11), (0, .11)], 12, T(x, y, .56))
# ---------------------------------------------------------------- estudos (viram pintura no site)
guarda = folhas; folhas = Sopa('estudo_oleo', .05); S = folhas
peca(T(0, 0, 0), .95, .4, P1, [(.3, ANIL), (.36, '#FFFFFF'), (.42, ANIL), (.48, '#FFFFFF'), (1, '#6E95DD')], 16, s=S)
for a, h, k in [(0, .62, .72), (1.0, 1.02, .5), (2.3, 1.0, .5), (3.3, .55, .74), (4.7, .45, .1), (5.5, 1.3, .06)]:
    b = V((0, 0, .9)); t = b + V((math.cos(a) * k, math.sin(a) * k * .7 - .15, h)); tubo(S, '#8FB58C', [b, b.lerp(t, .5) + V((0, 0, .07)), t], .018, 5); S.M = T(*t) @ RZ(math.cos(a) * .5) @ RX(1.12); margarida((0, 0, 0), .4, esc(['#F3C94B', '#F7DA7C', '#EDB03A']), '#8A5A40', 13, .12); bola(S, '#8A5A40', (.13, .13, .06), T(0, 0, .05), 1); S.M = Matrix(); folha(S, '#8FB58C', b.lerp(t, .5), (math.cos(a + 1), math.sin(a + 1), .4), (0, 0, 1), .32, .6)
ESTUDOS.append((S, 34, 1.05)); folhas = Sopa('estudo_aquarela', .05); hortensia(0, 0, .0, .75, ['#8FB0EE', '#A99BDD', '#C3D5F8', '#C0B4EA', '#F6CFD8']); ESTUDOS.append((folhas, 32, .72))
S = Sopa('estudo_guache', .02); peca(T(-.55, .1, 0), 1.25, .34, P4, [(.5, '#F0C95C'), (1, '#EDB64E')], 14, s=S); peca(T(.12, .2, 0), .95, .4, P5, [(.35, '#FFFFFF'), (.42, ANIL), (.5, '#FFFFFF'), (.57, ANIL), (1, '#DCE7F8')], 14, s=S); peca(T(.72, -.1, 0), .5, .33, P2, [(.5, '#F0A58F'), (.62, '#FFFFFF'), (1, '#F0A58F')], 14, s=S)
for x, y in [(-.1, -.45), (.14, -.55), (.32, -.38)]: bola(S, '#A9C79A' if x < .3 else '#F0A58F', .12, T(x, y, .11), 2)
ramo_oliva(S, (-1.0, -.35, .04), (1, -.25, .02), .75); ESTUDOS.append((S, 31, .55)); folhas = guarda
