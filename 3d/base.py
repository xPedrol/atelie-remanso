# Ferramentas de modelagem low poly: cada "Sopa" junta faces com cor própria e vira um objeto só.
import bpy, bmesh, math, random
from mathutils import Vector as V, Matrix, Quaternion, noise
R = random.Random(7)
TAU = math.tau

def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)
def mix(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))
def cor(c):
    if callable(c): return c
    if isinstance(c, str): return lin(c)
    return c
def T(x=0, y=0, z=0): return Matrix.Translation((x, y, z))
def RZ(a): return Matrix.Rotation(a, 4, 'Z')
def RX(a): return Matrix.Rotation(a, 4, 'X')
def RY(a): return Matrix.Rotation(a, 4, 'Y')
def SC(x, y=None, z=None):
    y = x if y is None else y; z = x if z is None else z
    return Matrix.Diagonal((x, y, z, 1))
def mira(d, cima=(0, 0, 1)):
    """matriz cujo -Z local aponta para d"""
    return V(d).to_track_quat('-Z', 'Y').to_matrix().to_4x4()

class Sopa:
    def __init__(s, nome, jit=.06):
        s.nome, s.jit = nome, jit; s.v = []; s.f = []; s.c = []; s.w = []; s.i = []; s.M = Matrix(); s.grupo = None; s.n = 0
    def add(s, verts, faces, c, M=None, w=0, jit=None):
        """w = quanto a face balança com o vento: número ou função do vértice (no mundo)"""
        M = s.M @ (M if M is not None else Matrix()); b = len(s.v); j = s.jit if jit is None else jit
        P = [M @ V(p) for p in verts]; s.v += P
        flip = M.determinant() < 0; c = cor(c); s.n += 1; ident = (s.grupo if s.grupo is not None else 40 + s.n) * 97 % 251 + 4
        for f in faces:
            f = tuple(reversed(f)) if flip else tuple(f)
            k = c
            if callable(c): k = cor(c(sum((V(verts[i]) for i in f), V()) / len(f)))
            t = 1 + R.uniform(-j, j); s.f.append([b + i for i in f]); s.c.append(tuple(min(1, x * t) for x in k))
            s.i.append(ident); s.w.append([(w(P[i]) if callable(w) else w) for i in f])
    def bm(s, bm, c, M=None, w=0, jit=None):
        bm.verts.index_update()
        s.add([v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces], c, M, w, jit); bm.free()
    def obj(s, mat, origem=None):
        me = bpy.data.meshes.new(s.nome); o0 = V(origem) if origem else V()
        me.from_pydata([p - o0 for p in s.v], [], s.f); me.update()
        a = me.attributes.new('Cor', 'FLOAT_COLOR', 'CORNER'); i = 0
        for f, c, w in zip(s.f, s.c, s.w):
            for k in range(len(f)): a.data[i].color = (*c, w[k]); i += 1
        me.materials.append(mat); o = bpy.data.objects.new(s.nome, me); o.location = o0
        bpy.context.scene.collection.objects.link(o); return o

# ---------- formas ----------
def caixa(S, c, tam, M=None, ch=0, jit=None, w=0):
    b = bmesh.new(); bmesh.ops.create_cube(b, size=1); bmesh.ops.scale(b, vec=tam, verts=b.verts)
    if ch: bmesh.ops.bevel(b, geom=b.edges[:] + b.verts[:], offset=ch, segments=1, affect='EDGES', profile=.5)
    S.bm(b, c, M, w, jit)
def torno(S, c, perfil, seg=10, M=None, w=0, jit=None, giro=0, onda=None):
    vs, fs = [], []; n = len(perfil)
    for i, (r, z) in enumerate(perfil):
        for k in range(seg):
            a = TAU * k / seg + giro; q = r * (onda(a, z) if onda else 1); vs.append((q * math.cos(a), q * math.sin(a), z))
    for i in range(n - 1):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg; fs.append((a, b, b + seg, a + seg))
    if perfil[0][0] > 1e-4: fs.append(tuple(reversed(range(seg))))
    if perfil[-1][0] > 1e-4: fs.append(tuple((n - 1) * seg + k for k in range(seg)))
    S.add(vs, fs, c, M, w, jit)
def bola(S, c, r, M=None, sub=1, amassa=0, w=0, jit=None):
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=1)
    r = (r, r, r) if isinstance(r, (int, float)) else r
    for v in b.verts:
        k = 1 + R.uniform(-amassa, amassa); v.co = V((v.co.x * r[0] * k, v.co.y * r[1] * k, v.co.z * r[2] * k))
    S.bm(b, c, M, w, jit)
def tubo(S, c, pts, raios, seg=6, M=None, w=0, jit=None, tampa=True):
    pts = [V(p) for p in pts]; n = len(pts)
    if isinstance(raios, (int, float)): raios = [raios] * n
    vs, fs = [], []; up = V((0, 0, 1)); x = None
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        if x is None: x = d.cross(up if abs(d.z) < .9 else V((1, 0, 0))).normalized()
        x = (x - d * x.dot(d)).normalized(); y = d.cross(x)
        for k in range(seg):
            a = TAU * k / seg; vs.append(p + (x * math.cos(a) + y * math.sin(a)) * raios[i])
    for i in range(n - 1):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg; fs.append((a, b, b + seg, a + seg))
    if tampa: fs += [tuple(reversed(range(seg))), tuple((n - 1) * seg + k for k in range(seg))]
    S.add(vs, fs, c, M, w, jit)
def perfis(S, c, secs, M=None, tampa=True, jit=None):
    """loft: lista de anéis (cada um uma lista de pontos, mesmo tamanho)"""
    n = len(secs[0]); vs = [p for s in secs for p in s]; fs = []
    for i in range(len(secs) - 1):
        for k in range(n):
            a, b = i * n + k, i * n + (k + 1) % n; fs.append((a, b, b + n, a + n))
    if tampa: fs += [tuple(reversed(range(n))), tuple((len(secs) - 1) * n + k for k in range(n))]
    S.add(vs, fs, c, M, 0, jit)
def folha(S, c, p, d, n, comp, larg=.5, w=0, dobra=.18, curva=.15, jit=.1):
    """folha dobrada no meio: quatro triângulos"""
    d = V(d).normalized(); n = V(n); n = (n - d * n.dot(d)); n = n.normalized() if n.length > 1e-4 else d.orthogonal().normalized(); x = d.cross(n); p = V(p)
    m = p + d * comp * .45; l = comp * larg * .5
    vs = [p, m + x * l + n * comp * dobra, m, m - x * l + n * comp * dobra, p + d * comp - n * comp * curva]
    S.add(vs, [(0, 2, 1), (0, 3, 2), (1, 2, 4), (2, 3, 4)], c, None, w, jit)
def lamina(S, c, p, d, alt, larg, w=0, queda=.3, jit=.14):
    p, d = V(p), V(d); x = V((-d.y, d.x, 0)); x = x.normalized() * larg if x.length > 1e-4 else V((larg, 0, 0)); u = V((0, 0, 1))
    m = p + d * alt * queda * .35 + u * alt * .55; t = p + d * alt * queda * 1.2 + u * alt * (1 - queda * .3)
    S.add([p - x, p + x, m + x * .8, m - x * .8, t], [(0, 1, 2, 3), (3, 2, 4)], c, None, w, jit)
def catmull(P, n=12):
    P = [V(p) for p in P]; o = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for k in range(n):
            t = k / n; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return o + [P[-1]]

# ---------- material: cor chapada (só para as vistas de referência; no site o traço e a luz são do shader) ----------
def chapado(nome='chapado', translucido=0):
    m = bpy.data.materials.new(nome); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for x in list(N): N.remove(x)
    out = N.new('ShaderNodeOutputMaterial'); at = N.new('ShaderNodeVertexColor'); at.layer_name = 'Cor'; df = N.new('ShaderNodeBsdfDiffuse'); L.new(at.outputs[0], df.inputs['Color']); L.new(df.outputs[0], out.inputs[0]); return m
def exporta(sopas, pasta, nome, extra=None):
    """posição em 16 bits (-8..8 m, eixos do three.js), cor e um quarto canal: vento nas folhas, identidade da peça no resto"""
    import numpy as np, json
    blob = bytearray(); D = dict(extra or {}); D['malhas'] = {}
    for s in sopas:
        P, C = [], []
        for f, c, w, i in zip(s.f, s.c, s.w, s.i):
            srgb = [int(max(0, min(1, (12.92 * x if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055))) * 255 + .5) for x in c]
            for k in range(1, len(f) - 1):
                for j in (0, k, k + 1): p = s.v[f[j]]; P.append((p.x, p.z, -p.y)); C.append((*srgb, int(max(0, min(1, w[j])) * 255) if s.nome.startswith('folhas') else i))
        n = len(P); a = np.clip(np.round(np.array(P) / 8 * 32767), -32767, 32767).astype('<i2').tobytes(); a += b'\0' * (-len(a) % 4); D['malhas'][s.nome] = {'o': len(blob), 'c': len(blob) + len(a), 'n': n}; blob += a + np.array(C, np.uint8).tobytes()
    open(f'{pasta}/{nome}.bin', 'wb').write(blob); json.dump(D, open(f'{pasta}/{nome}.json', 'w')); print('EXPORTOU', nome, len(blob), {k: v['n'] // 3 for k, v in D['malhas'].items()})
