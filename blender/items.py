from food import *
def slab(name, outline, h, face, side, z=0, link=True, uvs=None, bend=0):
    """плоский кусок по контуру: верх/низ с текстурой face, бок side, скруглённый край"""
    n = len(outline); P = np.array(outline, float); c = P.mean(0); mx = np.abs(P - c).max(); e = min(.12, h * .3); vs, uv = [], []
    rows = [(1 - e / mx * 1.0, 0), (1, e), (1, h - e), (1 - e / mx, h)]
    for k, z_ in rows: q = c + (P - c) * k; vs += [(x, y, z + z_) for x, y in q]; uv += [((x - c[0]) / mx / 2 + .5, (y - c[1]) / mx / 2 + .5) for x, y in q]
    # внутренние кольца, чтобы бамп и прогиб работали
    for k in (.66, .33, .02): q = c + (P - c) * k; vs += [(x, y, z + h) for x, y in q]; uv += [((x - c[0]) / mx / 2 + .5, (y - c[1]) / mx / 2 + .5) for x, y in q]
    if bend: vs = [(x, y, zz - bend * ((x - c[0]) ** 2 + (y - c[1]) ** 2)) for x, y, zz in vs]
    B_ = lambda a, b: [(a * n + i, a * n + (i + 1) % n, b * n + (i + 1) % n, b * n + i) for i in range(n)]; fs = B_(0, 1) + B_(1, 2) + B_(2, 3) + B_(3, 4) + B_(4, 5) + B_(5, 6) + [tuple(range(n))[::-1]]
    o = ob(name, vs, fs, face, uv, link=link); o.data.materials.append(mm(side))
    for i, p in enumerate(o.data.polygons): p.material_index = 1 if i < 3 * n else 0
    return o
def loafline(w=5, h=5.2, n=72):
    out = []
    for i in range(n):
        t = 2 * pi * i / n; x, y = math.cos(t), math.sin(t); q = 3.2 if y < 0 else 2.6; r = 1 / (abs(x) ** q + abs(y) ** q) ** (1 / q); X, Y = r * x * w, r * y * h
        if y > .25: X *= 1 + .09 * math.exp(-((y - .55) / .25) ** 2); Y *= 1 + .05 * math.cos(x * 2.2)
        out.append((X * (1 + .012 * math.sin(5 * t)), Y))
    return out
def bread(p=(0, 0, 0), r=(0, 0, 0), h=1.25, dark=1, s=1): return at(slab('bread', loafline(), h, mt('crumb' + str(dark), ['#fff'], img=im('bread' if dark else 'bread0'), rough=.85, bump=.9, bs=5, dist=.12, vor=0), 'crust'), p, r, s)
def egg(p, r=(0, 0, 0), s=1): return rest(at(blob('egg', 'shell', (2.75, 2.15, 2.15), 1, .004, 1, (48, 32), lambda v: V((v.x, v.y * (1 - .13 * v.x), v.z * (1 - .13 * v.x)))), s=s), p[:2], p[2] if len(p) > 2 else 0, r)
def halfegg(p, r=(0, 0, 0)):
    n = 56; R = lambda t: (2.6 * math.cos(t), 2.0 * math.sin(t) * (1 - .13 * math.cos(t))); vs, uv = [], []; rows = [(j / 8) for j in range(9)]
    for q in rows: a = q * pi / 2; vs += [(*(np.array(R(2 * pi * i / n)) * math.sin(a)), -1.95 * math.cos(a)) for i in range(n)]
    base = len(rows); vs += [(*(np.array(R(2 * pi * i / n)) * k), .02) for k in (.96, .55, .02) for i in range(n)]
    fs = [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(base + 2) for i in range(n)]; w = ob('hw', vs, fs, 'white'); y = blob('hy', 'yolkb', (1.22, 1.18, .22), 2, .03, 4, (40, 16)); y.parent = w; y.location = (-.15, 0, 0); return at(w, p, r)
def fried(p=(0, 0, 0), s=1, seed=0, rz=0):
    n, m = 96, 14; vs, fs = [], []
    R = lambda t: 5.0 * (1 + .10 * math.sin(2 * t + seed) + .06 * math.sin(3 * t + 2.1 * seed) + .035 * math.sin(7 * t + seed) + .02 * math.sin(13 * t))
    for j in range(m + 1):
        k = j / m
        for i in range(n): t = 2 * pi * i / n; x, y = R(t) * k * math.cos(t), R(t) * k * math.sin(t); vs.append((x, y, .10 + .52 * (1 - k ** 2.2) ** .8 + .12 * nz((x, y, seed), .5) * (1 - .3 * k) + .16 * k ** 8 * max(0, nz((x, y, seed + 4), .8) + .3)))
    fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)]; uv = [(.5 + .5 * (j / m) * math.cos(2 * pi * i / n), .5 + .5 * (j / m) * math.sin(2 * pi * i / n)) for j in range(m + 1) for i in range(n)]
    if 'i_fw' not in C: r_, a_, x_, y_ = polar(); f_ = fbm(512, 14, 3); c_ = mix(hexs('#fbf7ec') + 0 * x_[..., None], hexs('#fffdf6'), f_); c_ = mix(c_, hexs('#e9c88e'), sm(r_ + .16 * (f_ - .5), .88, .97)); c_ = mix(c_, hexs('#9c5f26'), sm(r_ + .2 * (f_ - .5), .95, 1.03)); C['i_fw'] = image('fw', c_)
    w = ob('fw', vs, fs, mt('fwm', ['#fff'], img=C['i_fw'], rough=.25, sss=.35, sr=(1, .85, .6), bump=.25, bs=2.5, dist=.15, coat=.35), uv, sub=1); so = w.modifiers.new('so', 'SOLIDIFY'); so.thickness = .12
    y = blob('fy', 'yolk', (1.75, 1.72, .98), 1, .01, seed, (48, 28)); y.parent = w; y.location = (.25 * math.sin(seed * 3), .3 * math.cos(seed), .55); return at(w, p, (0, 0, rz), s)
def tslice(p, r=(0, 0, 0), s=1, h=.55): return at(disc('ts', 3.1, h, cut('tomato', bump=.2, bs=3), 'tomskin', wob=.03, seed=rnd.random() * 6), p, r, s)
def cslice(p, r=(0, 0, 0), s=1, h=.32): return at(disc('cs', 1.9, h, cut('cuc', bump=.12, bs=4), 'cucskin', wob=.02, seed=rnd.random() * 6), p, r, s)
def bslice(p, r=(0, 0, 0), s=1, h=.75): return at(disc('bs', 1.55, h, cut('ban', .4, bump=.15, bs=5, coat=0), mt('bside', ['#f1dfa6', '#f8efca'], 2, .5, sss=.3), wob=.035, seed=rnd.random() * 6), p, r, s)
def fan(f, c, R, n, a0, a1, z=.4, tilt=.45, **k):
    for i in range(n): a = a0 + (a1 - a0) * i / max(1, n - 1); f((c[0] + R * math.cos(a), c[1] + R * math.sin(a), z + .25 + .02 * i), (0, 0, 0) if not tilt else tuple((M.Rotation(tilt, 3, V((math.cos(a), math.sin(a), 0))) @ M.Rotation(u(0, 6), 3, 'Z')).to_euler()), **k)
def row(f, p0, p1, n, tilt=.9, z=.4, **k):
    """ломтики внахлёст вдоль линии"""
    d = V((p1[0] - p0[0], p1[1] - p0[1], 0)); ax = V((-d.y, d.x, 0)).normalized()
    for i in range(n): q = V((*p0, z)) + d * (i / max(1, n - 1)); f(tuple(q + V((0, 0, .9 * math.sin(tilt)))), tuple((M.Rotation(-tilt, 3, ax) @ M.Rotation(u(0, 6), 3, 'Z')).to_euler()), **k)
def tomato(p, s=1, rz=0):
    def fn(v): t = math.atan2(v.y, v.x); r = math.hypot(v.x, v.y); d = .28 * math.exp(-(r / .3) ** 2) * (1 if v.z > 0 else .4); k = 1 + .035 * math.cos(5 * t) * (.3 + max(0, v.z)); return V((v.x * k, v.y * k, v.z * (1 - d)))
    o = blob('tom', 'tomskin', (3.5, 3.5, 2.9), .6, .02, 2, (64, 40), fn)
    for i in range(5):
        a = 2 * pi * i / 5 + .3; L = tube('cal', [(0, 0, 2.15), (.5 * math.cos(a), .5 * math.sin(a), 2.35), (1.2 * math.cos(a + .1), 1.2 * math.sin(a + .1), 2.62), (1.9 * math.cos(a + .25), 1.9 * math.sin(a + .25), 2.75 + .2 * math.sin(i * 2))], .16, 'dill', taper=lambda t: 1.2 - t); L.parent = o; L.scale = (1, 1, 1)
    q = tube('stem', [(0, 0, 2.1), (0, .05, 2.6), (.15, .1, 3.1), (.3, .2, 3.4)], .2, 'dill'); q.parent = o; return at(o, (p[0], p[1], (p[2] if len(p) > 2 else 0) + 2.75 * s), (0, 0, rz), s)
def cucumber(p, rz=0, s=1, L=7.5, cutend=False):
    def fn(v): x = math.copysign(abs(v.x) ** 1.0, v.x); r = (1 - abs(v.x) ** 5.5) ** .5 if abs(v.x) < 1 else 0; k = math.hypot(v.y, v.z) or 1; return V((x, v.y / k * r, v.z / k * r))
    vs, fs = [], []; n, m = 40, 90; g = random.Random(5); bumps = [(g.uniform(-.9, .9), g.uniform(0, 2 * pi)) for _ in range(120)]
    for j in range(m + 1):
        x = -math.cos(pi * j / m); r = 1.75 * (1 - abs(x) ** 6) ** .5 * (1 - .06 * x)
        for i in range(n): t = 2 * pi * i / n; b = sum(.11 * math.exp(-(((x - bx) * L / .16) ** 2 + ((math.remainder(t - bt, 2 * pi)) * 1.75 / .16) ** 2)) for bx, bt in bumps if abs(x - bx) * L < .5); rr = r * (1 + .02 * math.cos(6 * t)) + b * (r > .8); vs.append((x * L, rr * math.cos(t) + .5 * x * x, rr * math.sin(t)))
    fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)]; o = ob('cuc', vs, fs, 'cucskin'); return at(o, (p[0], p[1], (p[2] if len(p) > 2 else 0) + 1.72 * s), (0, 0, rz), s)
def carrot(p, rz=0, s=1, L=15):
    vs = []; n, m = 32, 70
    for j in range(m + 1):
        x = j / m; r = 1.55 * (1 - x) ** .55 * (1 if x > .03 else (x / .03) ** .4) * (1 + .02 * math.sin(x * 90 + 3 * math.sin(x * 23)) + .03 * nz((x * 5, 0, 0), 1)); r = max(r, .04)
        for i in range(n): t = 2 * pi * i / n; vs.append((x * L, r * math.cos(t) + .35 * math.sin(x * 4), r * math.sin(t)))
    o = ob('car', vs, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)], 'carrot')
    for i in range(6): a = u(0, 6.3); q = tube('ct', [(.1, .25 * math.cos(a), .25 * math.sin(a)), (-.8, .35 * math.cos(a), .35 * math.sin(a)), (-1.8 - u(0, .8), .8 * math.cos(a), .6 * math.sin(a))], .13, 'stem'); q.parent = o
    return at(o, (p[0], p[1], (p[2] if len(p) > 2 else 0) + 1.5 * s), (0, math.radians(4), rz), s)
def potato(p, s=1, seed=0, rz=0): return rest(at(blob('pot', 'pot', (3.6, 2.7, 2.3), .9, .16, seed, (48, 32)), s=s), p[:2], (p[2] if len(p) > 2 else 0), (0, 0, rz))
def potwedge(p, rz=0, seed=0, s=1):
    """половинка картофелины срезом вверх"""
    n, m = 48, 10; vs = []
    R = lambda t: 1 + .07 * math.sin(2 * t + seed) + .05 * math.sin(3 * t + 2 * seed)
    for j in range(m + 1): a = j / m * pi / 2; vs += [(3.1 * R(t := 2 * pi * i / n) * math.sin(a) * math.cos(t), 2.3 * R(t) * math.sin(a) * math.sin(t), -2 * math.cos(a)) for i in range(n)]
    k0 = m + 1
    for k in (.96, .7, .35, .02): vs += [(3.1 * R(t := 2 * pi * i / n) * k * math.cos(t), 2.3 * R(t) * k * math.sin(t), .05 + .08 * nz((k * math.cos(t) * 3, k * math.sin(t) * 3, seed), 1.5)) for i in range(n)]
    fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k0 + 3) for i in range(n)]; o = ob('pw', vs, fs, 'pot'); o.data.materials.append(mm('potin'))
    for i, q in enumerate(o.data.polygons): q.material_index = 1 if i >= (m + 0) * n else 0
    return at(o, (p[0], p[1], p[2] + 1.6 * s), (u(-.12, .12), u(-.12, .12), rz), s)
def broccoli(p, s=1, seed=0, r=(0, 0, 0)):
    k = 'broc%d' % (seed % 3)
    if k not in C:
        g = random.Random(seed); vs, fs = [], []; sv, sf = sph(6, 5)
        for _ in range(26):
            th = g.uniform(0, 1.35); ph = g.uniform(0, 2 * pi); d = V((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th))); c = V((0, 0, 1.1)) + V((d.x * 1.75, d.y * 1.75, d.z * 1.35)); R = g.uniform(.55, .8)
            for _ in range(60):
                e = V((g.gauss(0, 1), g.gauss(0, 1), g.gauss(0, 1))).normalized()
                if e.dot(d) < -.35: continue
                q = len(vs); rr = g.uniform(.10, .17); vs += [tuple(c + e * R * g.uniform(.9, 1.06) + V(v) * rr) for v in sv]; fs += [tuple(x + q for x in f) for f in sf]
        o = ob('broc', vs, fs, 'broc', link=False); C[k] = o
    o = inst(C[k], (0, 0, 0)); 
    for i in range(5): a = 2 * pi * i / 5; q = tube('bst', [(0, 0, -1.7), (.05, 0, -.6), (.6 * math.cos(a), .6 * math.sin(a), .3), (1.2 * math.cos(a), 1.2 * math.sin(a), 1.2)], .42, 'stem', taper=lambda t: 1.35 - .7 * t); q.parent = o
    return at(o, p, r, s)
def leaf(p, s=1, rz=0, mat='dill'):
    """веточка укропа/петрушки"""
    for i in range(9):
        t = i / 9; x = t * 2.4
        for sg in (-1, 1): L = (1 - t) * 1.0 + .3; tube('dl', [(p[0] + s * (x * math.cos(rz)), p[1] + s * (x * math.sin(rz)), p[2]), (p[0] + s * ((x + .3 * L) * math.cos(rz) - sg * .4 * L * math.sin(rz)), p[1] + s * ((x + .3 * L) * math.sin(rz) + sg * .4 * L * math.cos(rz)), p[2] + .12 * s), (p[0] + s * ((x + .7 * L) * math.cos(rz) - sg * .9 * L * math.sin(rz)), p[1] + s * ((x + .7 * L) * math.sin(rz) + sg * .9 * L * math.cos(rz)), p[2] + u(.05, .25) * s)], .035 * s, mat, 2)
    tube('ds', [(p[0], p[1], p[2]), (p[0] + s * 1.2 * math.cos(rz), p[1] + s * 1.2 * math.sin(rz), p[2] + .08), (p[0] + s * 2.6 * math.cos(rz), p[1] + s * 2.6 * math.sin(rz), p[2] + .05)], .05 * s, mat, 2)
def specks(kind, c, R, n, zf, s=.09):
    q = blob('sp', kind, (1, .8, .35), 1.5, .3, 1, (7, 5), link=False)
    for _ in range(n): r, a = R * math.sqrt(rnd.random()), u(0, 6.3); inst(q, (c[0] + r * math.cos(a), c[1] + r * math.sin(a), zf(r) if callable(zf) else zf), (u(-.4, .4), u(-.4, .4), a), s * u(.6, 1.5))
def fillet(p, rz=0, s=1, slices=0, raw=False, h=1.5):
    """жареное филе, slices - нарезано ломтиками"""
    fn = lambda v: V((v.x, v.y * (1 - .28 * v.x - .1 * v.x * v.x), v.z * (1 - .25 * v.x)))
    if not slices: return rest(at(blob('fil', 'raw' if raw else 'chick', (6.6, 3.7, h), .8, .13, 3, (72, 44), fn), s=s), p[:2], p[2], (0, 0, rz))
    import bmesh; g = blob('fil', 'chick', (6.6, 3.5, h), .8, .12, 3, (72, 44), fn, link=False); xs = np.linspace(-6.4, 6.4, slices + 1); R = M.Rotation(rz, 3, 'Z')
    for i in range(slices):
        bm = bmesh.new(); bm.from_mesh(g.data)
        for x, sg in ((xs[i] + .04, -1), (xs[i + 1] - .04, 1)):
            r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(x, 0, 0), plane_no=(sg, 0, .35 * sg), clear_outer=True); e = [q for q in r['geom_cut'] if isinstance(q, bmesh.types.BMEdge)]
            if e:
                for f in bmesh.ops.contextual_create(bm, geom=e)['faces']: f.material_index = 1; f.smooth = False
        me = bpy.data.meshes.new('fs'); bm.to_mesh(me); bm.free(); me.materials.append(mm('chick')); me.materials.append(mm('chin')); o = bpy.data.objects.new('fs', me); bpy.context.scene.collection.objects.link(o); d = (i - (slices - 1) / 2) * .42; off = R @ V((d, 0, 0)); at(o, (p[0] + off.x * s, p[1] + off.y * s, p[2] + h * .86 * s), (0, 0, rz + u(-.04, .04)), s)
def drum(p, rz=0, s=1, tilt=.0):
    """куриная ножка гриль"""
    n, m = 48, 60; vs = []; X = np.linspace(0, 1, m + 1)
    prof = lambda x: (2.75 * math.exp(-((x - .26) / .25) ** 2) + .72 + .0 * x) * min(1, (x / .05 + .0) ** .5 if x < .05 else 1) * (1 if x < .93 else max(.0, 1 - (x - .93) / .07) ** .5) * (1 if x < .75 else 1.0 + .25 * math.exp(-((x - .93) / .05) ** 2))
    for x in X:
        for i in range(n): t = 2 * pi * i / n; r = max(.02, prof(x)); q = 1 + .10 * nz((x * 4, r * math.cos(t) * .6, r * math.sin(t) * .6), 1.2); vs.append((x * 13 - 4, r * q * math.cos(t), r * q * math.sin(t) * .86))
    o = ob('drum', vs, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)], 'skin'); return rest(at(o, s=s), p[:2], p[2], (0, math.radians(8) + tilt, rz))
def cheese_sl(p, rz=0, s=1, r=(0, 0, 0), bend=.004): 
    a = 4.2; q = [(x * a, y * a) for x, y in [(-1 + 2 * i / 10, -1) for i in range(10)] + [(1, -1 + 2 * i / 10) for i in range(10)] + [(1 - 2 * i / 10, 1) for i in range(10)] + [(-1, 1 - 2 * i / 10) for i in range(10)]]
    return at(slab('chs', q, .28, 'cheese', 'cheese', bend=bend), p, (r[0], r[1], rz), s)
def wedge(p, rz=0, s=1):
    import bmesh; n = 24; A = math.radians(48); vs = [(0, 0, 0), (0, 0, 4.4)] + [(10 * math.cos(-A / 2 + A * i / n), 10 * math.sin(-A / 2 + A * i / n), z) for i in range(n + 1) for z in (0, 4.4)]
    fs = [(0, 2 + 2 * (i + 1), 2 + 2 * i) for i in range(n)] + [(1, 3 + 2 * i, 3 + 2 * (i + 1)) for i in range(n)] + [(2 + 2 * i, 2 + 2 * (i + 1), 3 + 2 * (i + 1), 3 + 2 * i) for i in range(n)] + [(0, 2, 3, 1), (0, 1, 3 + 2 * n, 2 + 2 * n)]
    o = ob('wed', vs, fs, 'cheese', smooth=False); g = random.Random(11); sv, sf = sph(20, 14); hv, hf = [], []
    for _ in range(26):
        x = g.uniform(2, 9.2); y = g.choice([-1, 1]) * x * math.tan(A / 2) + g.uniform(-.2, .2) if g.random() < .6 else g.uniform(-.8, .8) * x * math.tan(A / 2); z = g.uniform(.6, 3.8) if abs(y) > x * math.tan(A / 2) - .3 else 4.4; r_ = g.uniform(.25, .75); c = V((x, y, z))
        h = ob('hole', [tuple(c + V(v) * r_) for v in sv], sf, 'cheese'); h.hide_render = True; md = o.modifiers.new('b', 'BOOLEAN'); md.object = h; md.operation = 'DIFFERENCE'
    bv = o.modifiers.new('bv', 'BEVEL'); bv.width = .08; bv.segments = 2; return at(o, p, (0, 0, rz), s)
def dumpling(p, rz=0, s=1, r=(0, 0)):
    k = 'dumplp'
    if k not in C:
        n, m = 64, 20; vs = []
        for j in range(m + 1):
            q = j / m; rr = q * 2.05; 
            for i in range(n): t = 2 * pi * i / n; pin = max(0, (q - .74) / .26); z = 1.35 * max(0, 1 - (q / .80) ** 2.6) ** .75 if q < .8 else 0; w = pin * .13 * math.sin(11 * t + math.sin(3 * t)); R_ = rr * (1 + .035 * math.sin(3 * t) + pin * .02 * math.sin(11 * t)); vs.append((R_ * math.cos(t), R_ * math.sin(t) * .95, .28 + z + w + .10 * nz((R_ * math.cos(t), R_ * math.sin(t), 0), .9)))
        vs = [(x * 1., y * 1., z + .09 * (y * y) * .55) for x, y, z in vs]; o = ob('dum', vs, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)], 'dough', link=False); so = o.modifiers.new('so', 'SOLIDIFY'); so.thickness = .22; su = o.modifiers.new('su', 'SUBSURF'); su.levels = su.render_levels = 1; C[k] = o
    return inst(C[k], p, (r[0], r[1], rz), s)
def swirl(R, mat, z0=0, H=1.1, turns=2.6, p=(0, 0)):
    n, m = 96, 40; vs = []
    for j in range(m + 1):
        q = j / m
        for i in range(n): t = 2 * pi * i / n; w = .5 + .5 * math.cos(t * 1 - q * turns * 2 * pi); vs.append((q * R * math.cos(t), q * R * math.sin(t), z0 + H * (.55 * w * (1 - q ** 6) * min(1, q * 4) + .45 * (1 - q * q)) + .05 * nz((q * math.cos(t) * 4, q * math.sin(t) * 4, 1), 1.6)))
    o = ob('sw', vs, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)], mat); o.location = (*p, 0); return o
def drizzle(c, R, z, mat='honey', n=16, r=.12, seed=1, dome=0):
    """струйка зигзагом; dome - высота горки под ней"""
    g = random.Random(seed); pts = []
    for i in range(n * 3): t = i / (n * 3 - 1) * 2 - 1; y = t * R; w = math.sqrt(max(0, R * R - y * y)); x = w * math.sin(i * 1.25) * g.uniform(.75, 1); pts.append((c[0] + x, c[1] + y, z + dome * (1 - (x * x + y * y) / R / R)))
    return tube('dz', pts, r, mat, 5)
def puddle(p, R, mat, h=.18, seed=0): return at(blob('pud', mat, (R, R, h), 1, 0, seed, (64, 12), lambda v: V((v.x, v.y, v.z)) * 1 if abs(v.z) > .99 else V((v.x * (1 + .14 * math.sin(3 * math.atan2(v.y, v.x) + seed) + .07 * math.sin(5 * math.atan2(v.y, v.x))), v.y * (1 + .14 * math.sin(3 * math.atan2(v.y, v.x) + seed) + .07 * math.sin(5 * math.atan2(v.y, v.x))), v.z))), p)
def salmon(p, rz=0, s=1, r=0, wav=.35):
    n, m = 40, 22; vs, uv = [], []
    for j in range(m + 1):
        for i in range(n + 1): x, y = i / n * 2 - 1, j / m * 2 - 1; w = 1 - .22 * abs(x) ** 3; vs.append((x * 4.2, y * 1.75 * w, wav * math.sin(x * 4.2 + r) * (.6 + .4 * y) + .15 * math.sin(y * 3 + r) + .12 * nz((x * 2, y, r), 1.3))); uv.append((i / n, j / m * .62 + .2))
    o = ob('sal', vs, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)], mt('salm', ['#fff'], img=im('salmon'), rough=.2, sss=.35, sr=(1, .4, .2), bump=.25, bs=2.5, coat=.45), uv); so = o.modifiers.new('so', 'SOLIDIFY'); so.thickness = .28; su = o.modifiers.new('su', 'SUBSURF'); su.levels = su.render_levels = 1; return at(o, p, (0, 0, rz), s)
def avocado(p, rz=0, s=1, which=0):
    if 'avo' not in C:
        bpy.ops.import_scene.gltf(filepath=B + '/avocado.glb'); o = [q for q in bpy.context.selected_objects if q.type == 'MESH'][0]; C['avo'] = o; o.rotation_mode = 'XYZ'; bpy.context.view_layer.update(); mw = o.matrix_world.copy(); o.parent = None; o.data.transform(mw); P = np.array([v.co[:] for v in o.data.vertices]); c = (P.max(0) + P.min(0)) / 2; o.data.transform(M.Translation(-V(c))); o.data.transform(M.Scale(10 / (P.max(0) - P.min(0)).max(), 4)); o.matrix_world = M.Identity(4); print('AVO', P.max(0) - P.min(0)); bpy.context.scene.collection.objects.unlink(o)
    q = C['avo'].copy(); bpy.context.scene.collection.objects.link(q); q.scale = (s,) * 3; return q, rz, p
def lav(p, rz=0, s=1, L=16, R=2.7, cutend=None, z=0):
    """рулет из лаваша; cutend - список начинок на срезе"""
    n, m = 64, 50; vs, uv = [], []; sl = .55 if cutend else 0
    for j in range(m + 1):
        x = -L / 2 + L * j / m; q = j / m; rr = R * (1 - (max(0, .10 - q) / .10) ** 2 * .75) * (1 if cutend else 1 - (max(0, q - .9) / .1) ** 2 * .75)
        for i in range(n + 1): t = 2 * pi * i / n; sp = rr * (1 + .05 * math.sin(t + .5) + .03 * nz((x * .4, math.cos(t), math.sin(t)), 1.4)) + (.18 * (i / n) if 1 else 0); X = x + (sl * math.cos(t) * R * q if cutend else 0); vs.append((X, sp * math.cos(t), sp * math.sin(t) * .86)); uv.append((q * 1.0, i / n))
    fs = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)]
    o = ob('lav', vs, fs, mt('lavm', ['#fff'], img=im('lavash'), rough=.75, bump=.35, bs=2, sss=.1, dist=.15), uv); so = o.modifiers.new('so', 'SOLIDIFY'); so.thickness = .22; so.offset = -1
    if cutend:
        g = random.Random(3); e = ob('lin', [(L / 2 - .25 + sl * math.cos(t) * R * k, R * k * .97 * math.cos(t), R * k * .97 * math.sin(t) * .86) for k in (1, .5, .02) for t in [2 * pi * i / n for i in range(n)]], [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(2) for i in range(n)], 'yog'); e.parent = o
        pts = []
        for k in range(150):
            r_ = R * .84 * math.sqrt(g.random()); t = g.uniform(0, 6.3); f = g.choice(cutend)
            if any((r_ * math.cos(t) - a) ** 2 + (r_ * math.sin(t) - b) ** 2 < .42 for a, b in pts): continue
            pts.append((r_ * math.cos(t), r_ * math.sin(t))); y, zz = pts[-1]; X = L / 2 + sl * y - .1
            q = {'chick': lambda: blob('f', 'chin' if g.random() < .5 else 'chick', (.7, .75, .5), 1.4, .4, k, (20, 14)), 'tuna': lambda: blob('f', 'tuna', (.6, .7, .5), 1.6, .5, k, (20, 14)), 'tomato': lambda: cube('f', 'tomskin', (1, .9, .6), .15, True), 'cuc': lambda: disc('f', .75, .3, cut('cuc'), 'cucskin'), 'cheese': lambda: cube('f', 'cheese', (.8, 1.2, .3), .06, True), 'let': lambda: blob('f', 'lettuce', (.4, 1.1, .16), 2, .5, k, (20, 12))}[f](); q.parent = o; at(q, (X, y, zz * .86), (g.uniform(-1, 1), (pi / 2 if f == 'cuc' else g.uniform(-.4, .4)), 0))
    return at(o, (p[0], p[1], p[2] + R * .84 * s), (0, 0, rz), s)
def sandwich(p, rz=0, s=1):
    """треугольный сэндвич, стоит срезом к камере"""
    T = lambda k=1: [V(q) * k for q in ((-5.5, 0), (5.5, 0), (0, 5.5))]
    def tri(z, h, mat, side, k=1, wav=0):
        a = T(k); out = []
        for i in range(3):
            for j in range(14): q = a[i].lerp(a[(i + 1) % 3], j / 14); out.append((q.x + wav * math.sin(j * 2.1 + i), q.y + wav * math.cos(j * 1.7 + i) - (0 if k == 1 else .1)))
        return slab('sw', out, h, mat, side, z)
    cr = mt('crumb1', ['#fff'], img=im('bread'), rough=.85, bump=.9, bs=5, dist=.12); E = bpy.data.objects.new('e', None); bpy.context.scene.collection.objects.link(E); cs = mt('crumbs', ['#b98a52', '#d9b57c', '#e8cb98'], 3, .85, .8, 6, dist=.15); L = [tri(0, 1.2, cr, cs), tri(1.2, .28, 'lettuce', 'lettuce', 1.05, .22), tri(1.5, .3, 'cheese', 'cheese', 1.02), tri(1.8, .55, 'chin', 'chin', 1.0, .08), tri(2.35, .5, 'tomskin', 'tomskin', .97, .1), tri(2.85, .25, 'lettuce', 'lettuce', 1.06, .25), tri(3.1, 1.2, cr, cs)]
    for q in L: q.parent = E
    return at(E, p, (0, 0, rz), s)
def choco(p, rz=0, s=1, nx=4, ny=3):
    E = cube('cb', 'choc', (nx * 2.3 + .2, ny * 1.7 + .2, .5), .06, True); E.location = (0, 0, 0)
    for i in range(nx):
        for j in range(ny): q = cube('cc', 'choc', (2.05, 1.45, .55), .2, True); q.parent = E; q.location = ((i - (nx - 1) / 2) * 2.3, (j - (ny - 1) / 2) * 1.7, .38)
    return at(E, (p[0], p[1], p[2] + .25), (0, 0, rz), s)
def pack_cot(p, s=1):
    """стаканчик йогурта"""
    o = lathe('cup', [(0, 0), (2.7, 0), (2.8, .15), (3.5, 6.8), (3.75, 6.9), (3.75, 7.05), (3.4, 7.05), (3.3, 6.6), (3.2, 5.9), (0, 5.9)], 'plast', 96); o.location = (*p, 0); return swirl(3.25, 'yog', 5.7, .7, 1.6, p)
