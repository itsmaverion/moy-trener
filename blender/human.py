"""Сборка тренера в Blender из данных MakeHuman (CC0). Пути: MPFB (data), ARA (assets с кожей, волосами, обувью)."""
import bpy, gzip, json, struct, os, math
import numpy as np
from mathutils import Vector, Matrix
B = os.environ.get('BL', '/tmp/claude-0/s/580028725571/scratchpad/bl')
D = B + '/mp/mpfb2-master/src/mpfb/data/'; A = B + '/npm/ad/package/assets/'

SHOE = os.environ.get('SHOE', 'shoes06'); HAIR = os.environ.get('HAIR', 'short01')
def load_base():
    V, T, F, G, g = [], [], [], [], ''
    for l in open(D + '3dobjs/base.obj'):
        p = l.split()
        if not p: continue
        if p[0] == 'v': V.append([float(x) for x in p[1:4]])
        elif p[0] == 'vt': T.append([float(x) for x in p[1:3]])
        elif p[0] == 'g': g = p[1]
        elif p[0] == 'f': F.append([tuple(int(x) - 1 for x in q.split('/')[:2]) for q in p[1:]]); G.append(g)
    return np.array(V), T, F, G

def target(V, rel, w):
    for l in gzip.open(D + 'targets/' + rel + '.target.gz', 'rt'):
        if l[0] == '#' or not l.strip(): continue
        i, x, y, z = l.split(); V[int(i)] += w * np.array([float(x), float(y), float(z)])

def pack(name):
    b = gzip.open(A + 'proxies/' + name + '.pack').read(); n = struct.unpack('<I', b[4:8])[0]; h = json.loads(b[8:8 + n]); o = 8 + n
    ty = {'Uint32Array': '<u4', 'Float32Array': '<f4', 'Uint8Array': 'u1', 'Uint16Array': '<u2'}
    r = {a['name']: np.frombuffer(b, ty[a['type']], a['length'], o + a['offset']) for a in h['arrays']}; r['meta'] = h['meta']; return r

conv = lambda P: np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1) / 10

def mesh(name, P, faces, uvs=None):
    m = bpy.data.meshes.new(name); m.from_pydata(P.tolist(), [], faces); 
    if uvs is not None:
        l = m.uv_layers.new(name='UV'); l.data.foreach_set('uv', np.array(uvs, 'f').ravel())
    m.polygons.foreach_set('use_smooth', [True] * len(m.polygons)); m.update()
    o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o); return o

def mat(name, base=None, img=None, rough=.5, alpha=False, sss=0, bump=0, scale=300, nrm=None, tint=None, spec=.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; b = N['Principled BSDF']
    b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec
    if base: b.inputs['Base Color'].default_value = (*base, 1)
    if img:
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(A + 'textures/' + img, check_existing=True); src = t.outputs['Color']
        if tint:
            h = N.new('ShaderNodeHueSaturation'); h.inputs['Hue'].default_value, h.inputs['Saturation'].default_value, h.inputs['Value'].default_value = tint
            L.new(src, h.inputs['Color']); src = h.outputs['Color']
        L.new(src, b.inputs['Base Color'])
        if alpha: L.new(t.outputs['Alpha'], b.inputs['Alpha'])
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (1, .3, .15); b.inputs['Subsurface Scale'].default_value = .012
    if bump:
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 6
        c = N.new('ShaderNodeTexCoord'); L.new(c.outputs['UV'] if img else c.outputs['Object'], n.inputs['Vector'])
        u = N.new('ShaderNodeBump'); u.inputs['Strength'].default_value = bump; u.inputs['Distance'].default_value = .001
        L.new(n.outputs['Fac'], u.inputs['Height']); L.new(u.outputs['Normal'], b.inputs['Normal'])
    return m

def relief():
    """карта рельефа торса: R - спереди, G - сзади; координаты x (|x|<.25) и z (.95..1.5) в исходной позе, высота 0..1 = 0..1 см"""
    n = 700; x = np.linspace(0, .25, n)[None, :]; z = np.linspace(.95, 1.5, n)[:, None]; g = lambda a, s: np.exp(-(a / s) ** 2); st = lambda a, w: 1 / (1 + np.exp(-a / w))
    seg = lambda x0, z0, x1, z1: np.hypot(x - x0 - (x1 - x0) * (t := np.clip(((x - x0) * (x1 - x0) + (z - z0) * (z1 - z0)) / ((x1 - x0) ** 2 + (z1 - z0) ** 2), 0, 1)), z - z0 - (z1 - z0) * t)
    f = np.full((n, n), .5)
    rows = [(1.005, .034, .85), (1.09, .034, .95), (1.150, .030, 1), (1.206, .028, .95)]   # пресс
    for c, h, a in rows: f = f + .42 * a * np.exp(-((x - .034) / .030) ** 4 - ((z - c) / h) ** 4)
    edge = 1.248 + .9 * np.clip(x - .06, 0, 1) ** 1.35 * 1.6
    f = f - .30 * g(z - edge + .004, .012) * st(x - .015, .006) * st(.17 - x, .01) + .28 * g(z - edge - .035, .034) * st(x - .02, .01) * st(.17 - x, .012)  # низ груди
    f = f - .26 * g(x, .008) * st(z - 1.24, .015) * st(1.41 - z, .015)
    f = f - .24 * g(seg(.076, 1.0, .080, 1.21), .011)
    for k in range(4): f = f + .20 * g(seg(.108 + .006 * k, 1.17 + .032 * k, .150 + .006 * k, 1.195 + .032 * k), .010)   # зубчатые
    f = f - .20 * g(seg(.085, .99, .135, 1.04), .012) + .16 * g(seg(.03, 1.428, .17, 1.452), .009) - .16 * g(seg(.05, 1.412, .15, 1.425), .012)
    b = np.full((n, n), .5)
    b = b - .55 * g(x, .012) * st(1.42 - z, .02) + .38 * g(x - .038, .022) * st(1.24 - z, .03)
    b = b + .30 * g(seg(.095, 1.29, .075, 1.42), .022) - .26 * g(seg(.118, 1.265, .068, 1.30), .012) + .22 * g(seg(.06, 1.20, .15, 1.27), .030) - .22 * g(seg(.055, 1.05, .125, 1.20), .014) + .2 * g(seg(.02, 1.30, .06, 1.43), .018) - .15 * g(seg(.035, 1.27, .07, 1.36), .010)
    im = bpy.data.images.new('relief', n, n, float_buffer=True, is_data=True); a = np.ones((n, n, 4), 'f'); a[..., 0] = f; a[..., 1] = b; a[..., 2] = 0; im.pixels.foreach_set(a.ravel()); im.pack(); return im

def add_relief(ob, m, W, k=1.0):
    me = ob.data; n = len(me.vertices); a = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); N0 = np.zeros(n * 3); me.vertices.foreach_get('normal', N0); N0 = N0.reshape(-1, 3)
    a.data.foreach_set('vector', np.stack([np.abs(W[:n, 0]) / .25, (W[:n, 2] - .95) / .55, N0[:, 1]], 1).astype('f').ravel())
    N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; at = N.new('ShaderNodeAttribute'); at.attribute_name = 'rest'; sx = N.new('ShaderNodeSeparateXYZ'); L.new(at.outputs['Vector'], sx.inputs[0])
    im = N.new('ShaderNodeTexImage'); im.image = relief(); im.extension = 'EXTEND'; im.interpolation = 'Cubic'; L.new(at.outputs['Vector'], im.inputs['Vector']); sc = N.new('ShaderNodeSeparateColor'); L.new(im.outputs['Color'], sc.inputs[0])
    def math_(op, a_, b_=None, c=None):
        q = N.new('ShaderNodeMath'); q.operation = op
        for i, v in enumerate((a_, b_, c)):
            if v is None: continue
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: L.new(v, q.inputs[i])
        return q.outputs[0]
    ramp = lambda s_, lo, hi: (lambda q: ([q.inputs[1].__setattr__('default_value', lo), q.inputs[2].__setattr__('default_value', hi), L.new(s_, q.inputs[0])], q.outputs[0])[1])(N.new('ShaderNodeMapRange'))
    front = ramp(math_('MULTIPLY', sx.outputs[2], -1), .1, .6); back = ramp(sx.outputs[2], .1, .6)
    dF = math_('MULTIPLY', math_('SUBTRACT', sc.outputs[0], .5), front); dB = math_('MULTIPLY', math_('SUBTRACT', sc.outputs[1], .5), back)
    fade = math_('MULTIPLY', ramp(sx.outputs[0], 1.0, .75), math_('MULTIPLY', ramp(sx.outputs[1], 0, .06), ramp(sx.outputs[1], 1, .93)))
    h = math_('MULTIPLY', math_('ADD', dF, dB), fade); bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = k; bp.inputs['Distance'].default_value = .012; L.new(h, bp.inputs['Height'])
    old = b.inputs['Normal'].links[0].from_node; L.new(bp.outputs['Normal'], old.inputs['Normal'])
    src = b.inputs['Base Color'].links[0].from_socket; hs = N.new('ShaderNodeHueSaturation'); L.new(src, hs.inputs['Color']); L.new(math_('ADD', 1, math_('MULTIPLY', h, .35)), hs.inputs['Value']); L.new(hs.outputs['Color'], b.inputs['Base Color'])

def build():
    V, T, F, G = load_base()
    M = 'macrodetails/'; P = M + 'proportions/'
    for r, w in [(M + 'caucasian-male-young', 1), (M + 'universal-male-young-maxmuscle-averageweight', .5), (M + 'universal-male-young-maxmuscle-minweight', .5),
                 (P + 'male-young-maxmuscle-averageweight-idealproportions', .6), ('torso/torso-muscle-pectoral-incr', .8), ('torso/torso-vshape-incr', .35), ('arms/l-upperarm-shoulder-muscle-incr', .35), ('arms/r-upperarm-shoulder-muscle-incr', .35), ('torso/torso-muscle-dorsi-incr', .25), ('stomach/stomach-tone-incr', .8)]: target(V, r, w)
    ground = V[:13380, 1].min(); V[:, 1] -= ground; W = conv(V)
    # тело
    fi = [i for i, g in enumerate(G) if g == 'body']; used = 13380
    bf = [[q[0] for q in F[i]] for i in fi]; buv = [T[q[1]] for i in fi for q in F[i]]
    shoe = pack('shoes_' + SHOE); 
    body = mesh('body', W[:used], bf, buv)
    parts = {'body': (body, None)}
    # прокси: каждая вершина = 3 опорные вершины тела + сдвиг
    def proxy(name, p, grow=0):
        R = p['refs'].reshape(-1, 3).astype(int); w = p['weights'].reshape(-1, 3); o = p['offsets'].reshape(-1, 3)
        s = np.array([abs(V[a][k] - V[b][k]) / d for k, (a, b, d) in zip((0, 1, 2), [p['meta']['scale'][0], p['meta']['scale'][1], p['meta']['scale'][2]])]) if 0 else None
        S = p['meta']['scale']; s = np.array([abs(V[S[0][0]][0] - V[S[0][1]][0]) / S[0][2], abs(V[S[1][0]][1] - V[S[1][1]][1]) / S[1][2], abs(V[S[2][0]][2] - V[S[2][1]][2]) / S[2][2]])
        X = (V[R] * w[:, :, None]).sum(1) + o * s
        fs, k = [], 0; uv = p['uvs'].reshape(-1, 2); us = []
        for n in map(int, p['faceSizes']): fs.append(p['faceVerts'][k:k + n].tolist()); us += uv[p['faceUVs'][k:k + n]].tolist(); k += n
        ob = mesh(name, conv(X), fs, us); parts[name] = (ob, (R, w)); return ob
    hair = proxy('hair', pack('hair_' + HAIR)); brow = proxy('brow', pack('eyebrows_eyebrow001')); eyes = proxy('eyes', pack('eyes_high-poly')); shoes = proxy('shoes', shoe); lash = proxy('lash', pack('eyelashes_eyelashes01'))
    # шорты из вспомогательной оболочки
    tf = [i for i, g in enumerate(G) if g == 'helper-tights']; hip = W[13622:13630].mean(0)[2]; knee = W[13838:13846].mean(0)[2]
    lo = knee + (hip - knee) * .42; hi = hip + .075
    sf = [[q[0] for q in F[i]] for i in tf if all(lo < W[q[0]][2] < hi for q in F[i]) and all(abs(W[q[0]][0]) < .32 for q in F[i])]
    ids = sorted({v for f in sf for v in f}); ix = {v: i for i, v in enumerate(ids)}
    from collections import Counter
    ed_ = Counter(tuple(sorted((f[i], f[i - 1]))) for f in sf for i in range(len(f))); bv = {v for e, c in ed_.items() if c == 1 for v in e}; WS = W.copy()
    for v in bv: WS[v][2] = hi if W[v][2] > hip - .02 else lo
    sh = mesh('shorts', WS[ids], [[ix[v] for v in f] for f in sf]); parts['shorts'] = (sh, ids)
    # скелет
    rig = json.load(open(D + 'rigs/standard/rig.default.json')); rig = rig.get('bones', rig)
    VG = json.load(open(D + 'mesh_metadata/basemesh_vertex_groups.json'))
    def pos(j):
        s = j['strategy']
        if s == 'CUBE': a, b = VG[j['cube_name']][0]; return Vector(W[a:b + 1].mean(0))
        if s == 'VERTEX': return Vector(W[j['vertex_index']])
        if s == 'MEAN': return Vector(W[j['vertex_indices']].mean(0))
        return Vector(j['default_position'])
    ar = bpy.data.armatures.new('rig'); ro = bpy.data.objects.new('rig', ar); bpy.context.scene.collection.objects.link(ro); bpy.context.view_layer.objects.active = ro
    bpy.ops.object.mode_set(mode='EDIT')
    for n, b in rig.items():
        e = ar.edit_bones.new(n); e.head = pos(b['head']); e.tail = pos(b['tail']); e.roll = b['roll']
        if (e.tail - e.head).length < 1e-4: e.tail = e.head + Vector((0, 0, .01))
    for n, b in rig.items():
        if b['parent']: ar.edit_bones[n].parent = ar.edit_bones[b['parent']]
    bpy.ops.object.mode_set(mode='OBJECT')
    # веса
    wt = json.load(open(D + 'rigs/standard/weights.default.json'))['weights']; dense = {n: dict((int(i), w) for i, w in l) for n, l in wt.items() if n in rig}
    for name, (ob, ref) in parts.items():
        for n, d in dense.items():
            if ref is None: it = [(i, w) for i, w in d.items() if i < used]
            elif isinstance(ref, list): it = [(ix[i], w) for i, w in d.items() if i in ix]
            else:
                R, w3 = ref; it = [(k, x) for k in range(len(R)) if (x := sum(d.get(int(R[k][c]), 0) * float(w3[k][c]) for c in range(3))) > .002] if any(int(r) in d for r in R.ravel()) else []
            if not it: continue
            vg = ob.vertex_groups.new(name=n)
            for i, w in it: vg.add([i], float(w), 'REPLACE')
        ob.parent = ro; md = ob.modifiers.new('arm', 'ARMATURE'); md.object = ro; md.use_deform_preserve_volume = name in ('body', 'shorts')
    # прячем тело под обувью и шортами
    kill = set(shoe['deleteVerts'].tolist()); vg = body.vertex_groups.new(name='hide'); vg.add([i for i in kill if i < used], 1, 'REPLACE'); mk = body.modifiers.new('hide', 'MASK'); mk.vertex_group = 'hide'; mk.invert_vertex_group = True
    s = sh.modifiers.new('d', 'DISPLACE'); s.strength = .012; s.mid_level = 0
    for o, l in ((body, 2), (sh, 2), (shoes, 1), (hair, 1)): x = o.modifiers.new('sub', 'SUBSURF'); x.levels = 1; x.render_levels = l
    so = sh.modifiers.new('so', 'SOLIDIFY'); so.thickness = .003
    body.data.materials.append(mat('skin', img='skin_young_caucasian_male2_bare.jpg', rough=.58, spec=.35, sss=.12, bump=.25, scale=900, tint=(.5, .98, .90)))
    add_relief(body, body.data.materials[0], W)
    hair.data.materials.append(mat('hair', img=f'hair_{HAIR}.png', rough=.55, alpha=True, tint=(.5, .8, .5))); brow.data.materials.append(mat('brow', img='eyebrows_eyebrow001.png', rough=.8, alpha=True)); lash.data.materials.append(mat('lash', img='eyelashes_eyelashes01.png', alpha=True))
    eyes.data.materials.append(mat('eyes', img='eyes_brown.png', rough=.1)); shoes.data.materials.append(mat('shoes', img=f'outfit_{SHOE}.jpg', rough=.6))
    sh.data.materials.append(mat('shorts', base=(.018, .028, .085), rough=.85, bump=.5, scale=700, spec=.2))
    return ro, parts

def studio(res=(640, 640), samples=48, cam=((3.2, -2.6, 1.35), (0, 0, .88)), lens=62):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = samples; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = res; s.render.resolution_percentage = 100
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.75, .8, .9, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .35
    def area(loc, to, size, e, col=(1, 1, 1)):
        l = bpy.data.lights.new('a', 'AREA'); l.energy = e; l.size = size; l.color = col; o = bpy.data.objects.new('a', l); s.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    area((2.6, -2.6, 3.2), (0, 0, 1), 1.4, 210, (1, .95, .88)); area((-2.8, -1.6, 2.2), (0, 0, 1), 2, 60, (.8, .88, 1)); area((-1.2, 2.8, 2.8), (0, 0, 1.1), 1, 190)
    az = math.atan2(-cam[0][0], -cam[0][1]) if False else s.get('az', 0); P = [];  F_ = []
    prof = [(-9, 0)] + [(3.2, 0)] + [(3.2 + 2.4 * math.sin(a), 2.4 - 2.4 * math.cos(a)) for a in [i * math.pi / 32 for i in range(1, 17)]] + [(5.6, 12)]
    for d_, z in prof:
        for x in (-14, 14): P.append((x, d_, z))
    for i in range(len(prof) - 1): F_.append([2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2])
    g = mesh('cyc', np.array(P), F_); g.rotation_euler = (0, 0, -s.get('az', 0)); g.data.materials.append(mat('floor', base=(.34, .36, .40), rough=.8))
    c = bpy.data.cameras.new('c'); c.lens = lens; o = bpy.data.objects.new('c', c); s.collection.objects.link(o); o.location = cam[0]; o.rotation_euler = (Vector(cam[1]) - Vector(cam[0])).to_track_quat('-Z', 'Y').to_euler(); s.camera = o
    return o
def render(p): s = bpy.context.scene; s.render.filepath = p; bpy.ops.render.render(write_still=True)
