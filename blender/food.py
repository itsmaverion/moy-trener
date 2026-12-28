"""Продукты и тарелки для приложения. Единица = 1 см. Сканы: YCB (CC BY 4.0), авокадо: Khronos glTF Sample Assets."""
import bpy, os, sys, math, random
import numpy as np
from mathutils import Vector as V, Matrix as M, noise as NZ
B = os.environ.get('BL', '/tmp/claude-0/s/580028725571/scratchpad/bl'); pi = math.pi
C = {}      # кэш материалов и мешей
rnd = random.Random(7)
u = lambda a, b: rnd.uniform(a, b)
def lin(h): h = h.lstrip('#'); return tuple(((c / 12.92) if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)))
# материалы -----------------------------------------------------------------
def mt(name, cols, scale=1.5, rough=.5, bump=0, bs=8, sss=0, sr=(1, .5, .3), spec=.5, trans=0, ior=1.45, vor=0, rand=0, coat=0, img=None, detail=6, dist=.1, lohi=(.35, .65), alpha=None, grill=0):
    """cols - цвета от тёмного к светлому, смешаны шумом; vor - пятна; rand - разброс яркости между экземплярами"""
    if name in C: return C[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; I = b.inputs; tc = N.new('ShaderNodeTexCoord').outputs['Object']
    oi = N.new('ShaderNodeObjectInfo'); mp = N.new('ShaderNodeVectorMath'); mp.operation = 'ADD'; L.new(tc, mp.inputs[0]); mlt = N.new('ShaderNodeMath'); mlt.operation = 'MULTIPLY'; mlt.inputs[1].default_value = 50; L.new(oi.outputs['Random'], mlt.inputs[0]); L.new(mlt.outputs[0], mp.inputs[1]); co = mp.outputs[0]
    if img: t = N.new('ShaderNodeTexImage'); t.image = img; uv = N.new('ShaderNodeTexCoord'); L.new(uv.outputs['UV'], t.inputs[0]); src = t.outputs['Color']
    elif len(cols) == 1: r = N.new('ShaderNodeRGB'); r.outputs[0].default_value = (*lin(cols[0]), 1); src = r.outputs[0]
    else:
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; L.new(co, n.inputs['Vector']); r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
        while len(e) < len(cols): e.new(.5)
        for i, c in enumerate(cols): e[i].position = lohi[0] + (lohi[1] - lohi[0]) * i / (len(cols) - 1); e[i].color = (*lin(c), 1)
        L.new(n.outputs['Fac'], r.inputs[0]); src = r.outputs[0]
    if rand: h = N.new('ShaderNodeHueSaturation'); q = N.new('ShaderNodeMapRange'); q.inputs[3].default_value = 1 - rand; q.inputs[4].default_value = 1 + rand; L.new(oi.outputs['Random'], q.inputs[0]); L.new(q.outputs[0], h.inputs['Value']); L.new(src, h.inputs['Color']); src = h.outputs[0]
    if grill:
        w = N.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = .23; w.inputs['Distortion'].default_value = 1.6; w.inputs['Detail Scale'].default_value = .8; mpp = N.new('ShaderNodeMapping'); mpp.inputs['Rotation'].default_value = (0, 0, .55); L.new(tc, mpp.inputs[0]); L.new(mpp.outputs[0], w.inputs['Vector']); g1 = N.new('ShaderNodeMapRange'); g1.inputs[1].default_value = .72; g1.inputs[2].default_value = .95; g1.inputs[4].default_value = grill; L.new(w.outputs['Fac'], g1.inputs[0]); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(g1.outputs[0], mx.inputs['Factor']); L.new(src, mx.inputs['A']); mx.inputs['B'].default_value = (*lin('#4a2410'), 1); src = mx.outputs['Result']
    L.new(src, I['Base Color']); I['Roughness'].default_value = rough; I['Specular IOR Level'].default_value = spec; I['IOR'].default_value = ior; I['Transmission Weight'].default_value = trans; I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = .15
    if sss: I['Subsurface Weight'].default_value = sss; I['Subsurface Radius'].default_value = sr; I['Subsurface Scale'].default_value = .35
    if bump:
        n = N.new('ShaderNodeTexVoronoi' if vor else 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = bs; L.new(co, n.inputs['Vector'])
        if not vor: n.inputs['Detail'].default_value = 6
        k = N.new('ShaderNodeBump'); k.inputs['Strength'].default_value = bump; k.inputs['Distance'].default_value = dist; L.new(n.outputs['Distance' if vor else 'Fac'], k.inputs['Height']); L.new(k.outputs[0], I['Normal'])
    if trans:   # свет проходит сквозь стекло и жидкость без каустики
        out = N['Material Output']; lp = N.new('ShaderNodeLightPath'); tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); ad = N.new('ShaderNodeMath'); ad.operation = 'MAXIMUM'; L.new(lp.outputs['Is Shadow Ray'], ad.inputs[0]); L.new(lp.outputs['Is Diffuse Ray'], ad.inputs[1]); sh = b.outputs[0]
        if name == 'glass': f = N.new('ShaderNodeFresnel'); ge = N.new('ShaderNodeNewGeometry'); mr = N.new('ShaderNodeMapRange'); mr.inputs[3].default_value = 1.4; mr.inputs[4].default_value = 1 / 1.4; L.new(ge.outputs['Backfacing'], mr.inputs[0]); L.new(mr.outputs[0], f.inputs[0]); gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .02; t2 = N.new('ShaderNodeBsdfTransparent'); t2.inputs[0].default_value = (.97, .985, .98, 1); m2 = N.new('ShaderNodeMixShader'); L.new(f.outputs[0], m2.inputs[0]); L.new(t2.outputs[0], m2.inputs[1]); L.new(gl.outputs[0], m2.inputs[2]); sh = m2.outputs[0]
        else: tr.inputs[0].default_value = (*[.35 + .65 * q for q in lin(cols[0])], 1)
        L.new(ad.outputs[0], mx.inputs[0]); L.new(sh, mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    C[name] = m; return m
def image(name, a):
    h, w = a.shape[:2]; im = bpy.data.images.new(name, w, h); o = np.ones((h, w, 4), 'f'); o[..., :3] = np.clip(a, 0, 1); im.pixels.foreach_set(o[::-1].ravel()); im.pack(); return im
def fbm(n, f=4, seed=0, oct=5):
    g = np.random.default_rng(seed); out = np.zeros((n, n)); amp = 1; tot = 0
    for _ in range(oct):
        k = int(f) + 2; q = g.random((k, k)); x = np.linspace(0, k - 1.001, n); i = x.astype(int); t = x - i; t = t * t * (3 - 2 * t); a = q[i][:, i] * (1 - t)[None] + q[i][:, i + 1] * t[None]; b_ = q[i + 1][:, i] * (1 - t)[None] + q[i + 1][:, i + 1] * t[None]; out += amp * (a * (1 - t)[:, None] + b_ * t[:, None]); tot += amp; amp *= .5; f *= 2
    return out / tot
hexs = lambda h: np.array([int(h.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)])
mix = lambda a, b, t: a * (1 - t[..., None]) + b * t[..., None]
sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def polar(n=512): y, x = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1; return np.hypot(x, y), np.arctan2(y, x), x, y
def tomato_img():
    r, a, x, y = polar(); n = fbm(512, 6, 1); c = mix(hexs('#d8402a') + 0 * x[..., None], hexs('#e8674a'), n); k = 5; w = np.abs(((a / (2 * pi) * k + .1 * n) % 1) - .5) * 2   # 0 в центре камеры
    loc = sm(w, .82, .62) * sm(r, .24, .34) * sm(r, .82, .74); c = mix(c, mix(hexs('#c9471f') + 0 * x[..., None], hexs('#dd8a34'), n), loc)
    g = np.random.default_rng(3)
    for _ in range(80):
        t = g.uniform(-pi, pi); q = g.uniform(.4, .72); wi = abs(((t / (2 * pi) * k + .05) % 1) - .5) * 2
        if wi > .7: continue
        cx, cy = q * math.cos(t), q * math.sin(t); dx, dy = x - cx, y - cy; e = np.hypot(dx * math.cos(t) + dy * math.sin(t), (-dx * math.sin(t) + dy * math.cos(t)) * 1.8); c = mix(c, hexs('#e9c987'), sm(e, .05, .03)); 
    c = mix(c, hexs('#efa58a'), sm(r, .2, .05) * .7); return mix(c, hexs('#b81c12'), sm(r, .91, .97))
def cuc_img():
    r, a, x, y = polar(); n = fbm(512, 8, 2); c = mix(hexs('#cfe0a0') + 0 * x[..., None], hexs('#e4eec4'), n); c = mix(c, hexs('#c3d98f'), sm(r, .62, .5) * .6); g = np.random.default_rng(4)
    for i in range(48):
        t = i / 48 * 2 * pi + g.uniform(-.05, .05); q = g.uniform(.3, .54); dx, dy = x - q * math.cos(t), y - q * math.sin(t); e = np.hypot((dx * math.cos(t) + dy * math.sin(t)), (-dx * math.sin(t) + dy * math.cos(t)) * 2.2); c = mix(c, hexs('#f3f1d2'), sm(e, .085, .05)); c = mix(c, hexs('#b9c98a'), sm(np.abs(e - .085), .015, .004) * .5)
    c = mix(c, hexs('#a9c96c'), sm(r, .82, .92)); return mix(c, hexs('#2f5a22'), sm(r, .945, .975))
def ban_img():
    r, a, x, y = polar(); n = fbm(512, 7, 5); c = mix(hexs('#f4e6b4') + 0 * x[..., None], hexs('#fbf3d2'), n); s = np.abs(((a / (2 * pi) * 3) % 1) - .5) * 2; c = mix(c, hexs('#e6cf8c'), sm(r, .5, .3) * .6); c = mix(c, hexs('#d8bb74'), sm(s, .16, .02) * sm(r, .42, .3)); g = np.random.default_rng(1)
    for i in range(18): t = g.integers(0, 3) / 3 * 2 * pi + g.choice([-.35, .35]) + pi / 3; q = g.uniform(.12, .34); c = mix(c, hexs('#4a3420'), sm(np.hypot(x - q * math.cos(t), y - q * math.sin(t)), .03, .015))
    return mix(c, hexs('#ecd58d'), sm(r, .9, .99))
def salmon_img():
    n = 512; y, x = np.mgrid[0:n, 0:n] / n; f = fbm(n, 3, 8); g = fbm(n, 14, 9); c = mix(hexs('#e8703a') + 0 * x[..., None], hexs('#f39458'), g); s = np.abs(((x * 7 + 1.6 * np.abs(y - .5) ** 1.2 * 2 + f * 1.4) % 1) - .5) * 2; return mix(c, hexs('#fbd3b0'), sm(s, .2, .02) * (.5 + .5 * g))
def bread_img(seed=0, dark=1):
    n = 512; r = fbm(n, 5, seed); g = fbm(n, 60, seed + 1, 3); c = mix(hexs('#c79c63' if dark else '#e9cf9f') + 0 * r[..., None], hexs('#e0bd86' if dark else '#f6e6c4'), sm(r * .5 + g * .5, .35, .65)); rg = np.random.default_rng(seed); y, x = np.mgrid[0:n, 0:n]
    for _ in range(420 if dark else 260):
        cx, cy = rg.uniform(0, n, 2); s = rg.exponential(2.6) + 1.2; x0, x1, y0, y1 = [int(max(0, min(n, q))) for q in (cx - 4 * s, cx + 4 * s, cy - 4 * s, cy + 4 * s)]
        d = np.hypot((x[y0:y1, x0:x1] - cx) / rg.uniform(.8, 1.7), y[y0:y1, x0:x1] - cy) / s; c[y0:y1, x0:x1] = mix(c[y0:y1, x0:x1], hexs('#8f6536' if dark else '#c9a468'), sm(d, 1.2, .7) * .75)
    if dark:
        for _ in range(60): cx, cy = rg.uniform(20, n - 20, 2); t = rg.uniform(0, pi); x0, x1, y0, y1 = int(cx - 14), int(cx + 14), int(cy - 14), int(cy + 14); X, Y = x[y0:y1, x0:x1] - cx, y[y0:y1, x0:x1] - cy; d = np.hypot((X * math.cos(t) + Y * math.sin(t)) / 9, (Y * math.cos(t) - X * math.sin(t)) / 4); c[y0:y1, x0:x1] = mix(c[y0:y1, x0:x1], hexs(rg.choice(['#5f3d1c', '#7a5228', '#e6cf98'])), sm(d, 1, .7))
    return c
def lavash_img():
    n = 768; r = fbm(n, 5, 21); g = fbm(n, 20, 22); c = mix(hexs('#ecd3a2') + 0 * r[..., None], hexs('#f7e8c8'), r); rg = np.random.default_rng(5); y, x = np.mgrid[0:n, 0:n]
    for _ in range(90): cx, cy = rg.uniform(0, n, 2); s = rg.uniform(6, 26); d = np.hypot((x - cx) / rg.uniform(.8, 1.6), y - cy) / s + (g - .5) * 1.6; c = mix(c, hexs('#a8692e') if rg.random() < .55 else hexs('#7d4a20'), sm(d, 1, .25) * rg.uniform(.25, .85))
    return c
IMG = dict(tomato=tomato_img, cuc=cuc_img, ban=ban_img, salmon=salmon_img, bread=bread_img, bread0=lambda: bread_img(3, 0), lavash=lavash_img)
def im(k):
    if 'i_' + k not in C: C['i_' + k] = image(k, IMG[k]())
    return C['i_' + k]
MAT = dict(
 rice=lambda: mt('rice', ['#f0e6cf', '#fbf5e6'], 2, .35, .15, 10, .35, rand=.05), plovrice=lambda: mt('plovrice', ['#dca24a', '#f0cd86'], 2, .28, .1, 10, .3, rand=.12, coat=.3),
 buck=lambda: mt('buck', ['#5f3a20', '#8b5c36', '#a87a4c'], 3, .45, .3, 9, .1, rand=.25), oat=lambda: mt('oat', ['#c9a877', '#e6d0a6', '#f3e6c8'], 4, .7, .4, 12, .1, rand=.1),
 gran=lambda: mt('gran', ['#8f5a26', '#b9803e', '#d9a963'], 2.4, .45, .6, 7, .05, rand=.2, coat=.15), almond=lambda: mt('almond', ['#6e3c1b', '#95572a', '#b0733f'], 3, .55, .5, 9, .05, rand=.12), cashew=lambda: mt('cashew', ['#e0bf8b', '#f0dab2'], 1.2, .45, .15, 6, .25, rand=.06), hazel=lambda: mt('hazel', ['#7a421c', '#a3622f', '#d2a46c'], 1.4, .5, .4, 7, .05, rand=.1), walnut=lambda: mt('walnut', ['#7b4c22', '#b98548', '#d6ab70'], 1.6, .5, .8, 4, .05, rand=.08),
 pea=lambda: mt('pea', ['#4f8a24', '#79b23c'], 1.5, .3, .15, 5, .3, (.5, 1, .2), rand=.1), corn=lambda: mt('corn', ['#edb32a', '#f8d460'], 1.5, .25, .1, 5, .35, rand=.06), carrot=lambda: mt('carrot', ['#d9601a', '#ee8230'], 1.4, .4, .25, 6, .3, rand=.07), bean=lambda: mt('bean', ['#4c1410', '#78251c'], .8, .22, .1, 4, .1, rand=.15, coat=.4),
 blue=lambda: mt('blue', ['#1d2448', '#3a4a7c', '#6f80aa'], 1.4, .55, .15, 10, .08, rand=.12), rasp=lambda: mt('rasp', ['#a3122c', '#c92a45'], 2, .3, .1, 6, .4, (1, .15, .15), rand=.08), straw=lambda: mt('straw', ['#c1161a', '#dd3328'], 2, .3), currant=lambda: mt('currant', ['#1c0d18', '#3b1a2d'], 2, .2, coat=.4),
 white=lambda: mt('white', ['#f3ede0', '#fbf8f0'], 1.4, .32, .25, 3, .45, (1, .85, .7)), browned=lambda: mt('browned', ['#c68a45', '#efdcb8'], 2, .4, .3, 4, .3), yolk=lambda: mt('yolk', ['#ee8d0c', '#f8ab1e'], .8, .16, .04, 5, .35, (1, .5, .1), coat=.5), yolkb=lambda: mt('yolkb', ['#efac30', '#f7c95c'], 2.4, .75, .4, 9, .3), shell=lambda: mt('shell', ['#cf976b', '#d6a176'], 2, .5, .12, 25, .12, rand=.07),
 curd=lambda: mt('curd', ['#f3ead4', '#fdf7e9'], 1.6, .5, .35, 7, .45, (1, .9, .75), rand=.03), yog=lambda: mt('yog', ['#f8f4ea', '#fdfbf5'], .8, .22, .04, 3, .45, (1, .9, .8)), milk=lambda: mt('milk', ['#f9f6ee'], rough=.12, sss=.5, sr=(1, .92, .8)), shake=lambda: mt('shake', ['#dab98a', '#e2c497'], .6, .25, .05, 6, .35), foam=lambda: mt('foam', ['#e9d2a6', '#f4e6c6'], 3, .35, .6, 6, .4, vor=1),
 cheese=lambda: mt('cheese', ['#efb93e', '#f6cc62'], .5, .38, .05, 6, .4, (1, .6, .2)), melt=lambda: mt('melt', ['#eda733', '#f8cf6c', '#fbe09a'], .8, .22, .12, 2, .4, (1, .6, .2), coat=.3), butter=lambda: mt('butter', ['#f4d877', '#f9e69c'], .5, .35, .08, 3, .45, (1, .8, .4)),
 chick=lambda: mt('chick', ['#a5602a', '#c98a48', '#e3b67a'], 1.1, .36, .5, 3.5, .15, coat=.25, grill=.75, detail=10), chin=lambda: mt('chin', ['#e6cba6', '#f5e4cb'], 1.6, .45, .6, 5, .35, rand=.05), skin=lambda: mt('skin', ['#6e2f0e', '#a95a1f', '#d08a3c'], .7, .26, .5, 3, .12, coat=.5), raw=lambda: mt('raw', ['#e5a093', '#f0b9aa', '#f7d0c2'], .5, .22, .12, 2, .5, (1, .35, .25), coat=.4), tuna=lambda: mt('tuna', ['#b98a6a', '#d9b394', '#ead0b6'], 1.6, .5, .8, 5, .25, rand=.12), mince=lambda: mt('mince', ['#3f2010', '#6e3c1f', '#8f5a34'], 1.6, .45, .8, 5, .05, rand=.2, coat=.2),
 sauce=lambda: mt('sauce', ['#8f1c0a', '#bf3414'], 1.2, .22, .3, 4, .25, coat=.4), pasta=lambda: mt('pasta', ['#dfa941', '#edc573'], 1, .33, .08, 6, .35, rand=.05, coat=.15), dough=lambda: mt('dough', ['#dcc194', '#efdcb8'], 1, .28, .12, 3, .3, rand=.03, coat=.25), hum=lambda: mt('hum', ['#d9b67c', '#e7cb98'], 1.8, .5, .25, 7, .25),
 chickp=lambda: mt('chickp', ['#cf9f55', '#e6c184'], 1.2, .4, .2, 5, .25, rand=.06), peanut=lambda: mt('peanut', ['#c9924f', '#e2b87a'], 1.5, .45, .3, 6, .15, rand=.1), cooked=lambda: mt('cooked', ['#8f4c1c', '#c98a48', '#e6bd86'], .9, .35, .5, 3.5, .2, rand=.08, coat=.3),
 pot=lambda: mt('pot', ['#a87b42', '#c89c5c', '#d9b57c'], 1.4, .5, .3, 6, .1, rand=.07), potin=lambda: mt('potin', ['#efd584', '#f7e6aa'], 1.4, .5, .35, 6, .4), broc=lambda: mt('broc', ['#1f4a14', '#3c7a24', '#5c9a38'], 2.2, .5, .6, 9, .12, rand=.15), stem=lambda: mt('stem', ['#7ba04a', '#a9c777'], 1.4, .4, .1, 5, .3), dill=lambda: mt('dill', ['#2d5c18', '#4d8428'], 2, .5, sss=.2), lettuce=lambda: mt('lettuce', ['#5f9a2c', '#9cc858'], 1, .35, .3, 3, .3, (.5, 1, .2)),
 tomskin=lambda: mt('tomskin', ['#b9160e', '#d92a18'], .4, .14, .02, 3, .2, (1, .2, .1), coat=.5), cucskin=lambda: mt('cucskin', ['#1f4517', '#33671f', '#5a8c36'], .9, .35, .3, 3, .08, coat=.2), onion=lambda: mt('onion', ['#8c3f6e', '#d9a9c4'], 1.5, .3, sss=.3),
 honey=lambda: mt('honey', ['#e08a0e'], rough=.05, trans=.75, ior=1.49, sss=.0, coat=.3), oil=lambda: mt('oil', ['#d9b52a'], rough=.02, trans=.92, ior=1.47), glass=lambda: mt('glass', ['#ffffff'], rough=0, trans=1, ior=1.45), pb=lambda: mt('pb', ['#a8692c', '#c48844'], 2.4, .32, .25, 5, .2, coat=.2), choc=lambda: mt('choc', ['#24110a', '#321a10'], 1, .28, .05, 6, .03, coat=.25), whey=lambda: mt('whey', ['#eadcc0', '#f5ebd6'], 3, .9, .5, 18, .2),
 cer=lambda: mt('cer', ['#eceae5', '#f2f0eb'], .3, .16, .01, 2, coat=.5), navy=lambda: mt('navy', ['#1e2c4c', '#26385e'], .5, .22, .03, 2, coat=.5), steel=lambda: (lambda m: (m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].__setattr__('default_value', 1), m)[1])(mt('steel', ['#d5d5d8'], rough=.18)), black=lambda: mt('black', ['#17181b'], rough=.45), wood=lambda: mt('wood', ['#8d5d34', '#a87546'], .5, .5, .1, 4), cork=lambda: mt('cork', ['#a97a4a', '#c79a68'], 3, .8, .4, 8), paper=lambda: mt('paper', ['#f3efe6', '#faf7f0'], .6, .8, .1, 3), lid=lambda: mt('lid', ['#c9ccd1'], rough=.3), crust=lambda: mt('crust', ['#6f3d17', '#9a5e29', '#b57a3c'], 1, .55, .4, 6), label=lambda: mt('label', ['#2f4fc4'], rough=.5), plast=lambda: mt('plast', ['#f4f4f2'], rough=.35, sss=.1), pepper=lambda: mt('pepper', ['#1a1410', '#3a2a1c'], 5, .7), paprika=lambda: mt('paprika', ['#a8300e', '#c94a16'], 5, .8), sesame=lambda: mt('sesame', ['#e6cd96', '#f3e2ba'], 2, .5, rand=.1))
mm = lambda k: k if not isinstance(k, str) else C[k] if k in C else MAT[k]()
# геометрия -----------------------------------------------------------------
def ob(name, vs, fs, mat=None, uv=None, smooth=True, sub=0, link=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs], [], fs); me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons)); me.update()
    if uv is not None: l = me.uv_layers.new(name='UV'); li = np.zeros(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', li); l.data.foreach_set('uv', np.array(uv, 'f')[li].ravel())
    o = bpy.data.objects.new(name, me)
    if link: bpy.context.scene.collection.objects.link(o)
    if mat: me.materials.append(mm(mat) if isinstance(mat, str) else mat)
    if sub: s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = sub
    return o
def at(o, p=(0, 0, 0), r=(0, 0, 0), s=1): o.location = p; o.rotation_euler = r; o.scale = (s, s, s) if isinstance(s, (int, float)) else s; return o
def inst(o, p, r=(0, 0, 0), s=1): q = o.copy(); bpy.context.scene.collection.objects.link(q); return at(q, p, r, s)
def sph(nu=24, nv=16):
    vs = [(0, 0, 1)] + [(math.sin(a := pi * j / nv) * math.cos(b := 2 * pi * i / nu), math.sin(a) * math.sin(b), math.cos(a)) for j in range(1, nv) for i in range(nu)] + [(0, 0, -1)]
    fs = [(0, 1 + i, 1 + (i + 1) % nu) for i in range(nu)] + [(1 + j * nu + i, 1 + (j + 1) * nu + i, 1 + (j + 1) * nu + (i + 1) % nu, 1 + j * nu + (i + 1) % nu) for j in range(nv - 2) for i in range(nu)] + [(len(vs) - 1, 1 + (nv - 2) * nu + (i + 1) % nu, 1 + (nv - 2) * nu + i) for i in range(nu)]
    return vs, fs
def nz(p, f=1., s=0.): return NZ.fractal(V(p) * f + V((s, s * 1.7, s * .3)), 1, 2, 4)
def blob(name, mat, size, f=1., a=.12, seed=0, n=(24, 16), fn=None, link=True):
    """эллипсоид с шумом; fn - своя деформация точки единичной сферы"""
    vs, fs = sph(*n); out = []
    for v in vs:
        v = V(v)
        if fn: v = V(fn(v))
        v = v * (1 + a * nz(v, f, seed * 3.1)); out.append((v.x * size[0], v.y * size[1], v.z * size[2]))
    return ob(name, out, fs, mat, link=link)
def lathe(name, prof, mat, n=64, close=False, link=True):
    vs = [(r * math.cos(t := 2 * pi * i / n), r * math.sin(t), z) for r, z in prof for i in range(n)]; fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]
    o = ob(name, vs, fs, mat, link=link); import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); return o
def disc(name, r, h, img, side, n=48, wob=.02, link=True, dome=0, seed=0):
    """ломтик: верх с картинкой среза, боковина - кожура"""
    R = lambda t: r * (1 + wob * math.sin(3 * t + seed) + wob * .6 * math.sin(5 * t + 2 * seed)); vs = []; uv = []
    for z, k in ((0, 1), (h, 1), (h + dome, .97), (h + dome * .8, .5), (h + dome * .7, .02), (0, .97), (0, .02)):
        for i in range(n): t = 2 * pi * i / n; vs.append((R(t) * k * math.cos(t), R(t) * k * math.sin(t), z)); uv.append((.5 + .5 * k * math.cos(t), .5 + .5 * k * math.sin(t)))
    band = lambda a, b: [(a * n + i, a * n + (i + 1) % n, b * n + (i + 1) % n, b * n + i) for i in range(n)]; fs = band(0, 1) + band(1, 2) + band(2, 3) + band(3, 4) + band(5, 0) + band(6, 5); o = ob(name, vs, fs, img, uv, link=link); o.data.materials.append(mm(side)); 
    for i, p in enumerate(o.data.polygons): p.material_index = 1 if i < 2 * n and i < n else 0
    return o
cut = lambda k, rough=.22, **q: mt('cut_' + k, ['#ffffff'], img=im(k), rough=rough, sss=.25, coat=q.pop('coat', .35), **q)
def tube(name, pts, r, mat, bev=6, taper=None):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = bev; c.use_fill_caps = True; s = c.splines.new('NURBS'); s.points.add(len(pts) - 1); s.use_endpoint_u = True; s.order_u = 4
    for i, p in enumerate(pts): s.points[i].co = (*p, 1); s.points[i].radius = taper(i / (len(pts) - 1)) if taper else 1
    o = bpy.data.objects.new(name, c); bpy.context.scene.collection.objects.link(o); c.materials.append(mm(mat)); return o
def scan(name, target, rough=.5, coat=0):
    """скан YCB, приведён к размеру target см по большей стороне и поставлен на пол"""
    k = 'scan_' + name
    if k not in C:
        d = f'{B}/ycb/{name}/google_16k/'; vs, vt, fs, ft = [], [], [], []
        for l in open(d + 'textured.obj'):
            p = l.split()
            if not p: continue
            if p[0] == 'v': vs.append([float(x) for x in p[1:4]])
            elif p[0] == 'vt': vt.append([float(x) for x in p[1:3]])
            elif p[0] == 'f': q = [x.split('/') for x in p[1:]]; fs.append([int(x[0]) - 1 for x in q]); ft += [int(x[1]) - 1 for x in q]
        vs = np.array(vs); vs -= (vs.max(0) + vs.min(0)) / 2; vs /= (vs.max(0) - vs.min(0)).max(); o = ob(name, vs, fs, link=False); l = o.data.uv_layers.new(name='UV'); l.data.foreach_set('uv', np.array(vt, 'f')[ft].ravel())
        o.data.materials.append(mt(k + 'm', ['#fff'], img=bpy.data.images.load(d + 'texture_map.png'), rough=rough, coat=coat)); C[k] = o
    q = C[k].copy(); bpy.context.scene.collection.objects.link(q); q.scale = (target,) * 3; return q
def rest(o, p=(0, 0), z=0, r=(0, 0, 0)):
    o.rotation_euler = r; mw = o.rotation_euler.to_matrix() @ M.Diagonal(o.scale); lo = min((mw @ v.co).z for v in o.data.vertices); o.location = (p[0], p[1], z - lo); return o
# зёрна и горки ---------------------------------------------------------------
def protos(kind):
    k = 'p_' + kind
    if k in C: return C[k]
    f = lambda fn, n=4: [fn(i) for i in range(n)]; E = lambda m, sz, a=.1, fr=1.3, n=(12, 8), fn=None: f(lambda i: blob(kind, m, sz, fr, a, i, n, fn, link=False))
    if kind == 'rice': r = E('rice', (.36, .115, .11), .06)
    elif kind == 'plov': r = E('plovrice', (.36, .11, .105), .06)
    elif kind == 'buck': r = E('buck', (.21, .20, .20), .16, 1.8, (10, 7), lambda v: v * (1 + .22 * math.cos(3 * math.atan2(v.y, v.x)) * math.hypot(v.x, v.y)))
    elif kind == 'oat': r = E('oat', (.38, .29, .05), .22, 1.6, (14, 8))
    elif kind == 'gran': r = E('gran', (.52, .42, .34), .5, 2.2, (22, 14))
    elif kind == 'almond': r = E('almond', (1.05, .58, .36), .05, 1.5, (24, 14), lambda v: V((v.x, v.y * (1 - .35 * v.x), v.z * (1 - .2 * v.x))))
    elif kind == 'hazel': r = E('hazel', (.62, .62, .66), .06, 1.2, (22, 14))
    elif kind == 'cashew': r = f(lambda i: ob('cashew', *(lambda s: ([V((math.cos(q := v[2] * 1.9) * 0 + (1.0 * math.cos(v[2] * 1.75) - .55) * 1.05 + v[0] * .36 * (1.05 - .25 * v[2]), v[1] * .34, 1.0 * math.sin(v[2] * 1.75) * .95)) for v in s[0]], s[1]))(sph(16, 14)), 'cashew', link=False), 2); [setattr(o.data, 'name', 'cashew') for o in r]
    elif kind == 'walnut': r = E('walnut', (1.05, .8, .5), .28, 2.6, (40, 26), lambda v: v * (1 - .3 * math.exp(-(v.y / .12) ** 2)))
    elif kind == 'pea': r = E('pea', (.38, .37, .36), .05, 1.4, (16, 10))
    elif kind == 'chickp': r = E('chickp', (.6, .55, .55), .1, 1.6, (20, 14))
    elif kind == 'peanut': r = E('peanut', (.72, .42, .42), .04, 1.6, (20, 14))
    elif kind == 'corn': r = E('corn', (.44, .34, .28), .08, 1.2, (14, 10), lambda v: V((v.x, v.y * (1 + .25 * v.x), v.z)))
    elif kind == 'cube': r = f(lambda i: cube('cube', 'carrot', (.42, .42, .42), .06))
    elif kind == 'cstick': r = f(lambda i: cube('cs', 'carrot', (1.5 + .5 * i / 4, .17, .15), .05))
    elif kind == 'bean': r = E('bean', (.78, .42, .38), .04, 1, (24, 14), lambda v: V((v.x, v.y + .32 * v.x * v.x - .12, v.z)))
    elif kind == 'blue': r = f(lambda i: berry_blue(i), 3)
    elif kind == 'rasp': r = f(lambda i: raspberry(i), 2)
    elif kind == 'currant': r = E('currant', (.42, .42, .40), .03, 1, (16, 10))
    elif kind == 'curd': r = E('curd', (.42, .36, .32), .5, 1.7, (16, 11))
    elif kind == 'mince': r = E('mince', (.48, .38, .34), .6, 2, (18, 12))
    elif kind == 'tuna': r = E('tuna', (1.15, .7, .5), .5, 1.6, (26, 16))
    elif kind == 'penne': r = f(lambda i: penne(), 1)
    C[k] = r; return r
def cube(name, mat, s, bev=.05, link=False, sub=1):
    x, y, z = (q for q in s); b = bev; vs, fs = [], []; me = bpy.data.meshes.new(name); import bmesh; bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=s, verts=bm.verts); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=b, segments=3, affect='EDGES', profile=.6); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o = bpy.data.objects.new(name, me); me.materials.append(mm(mat) if isinstance(mat, str) else mat)
    if link: bpy.context.scene.collection.objects.link(o)
    return o
def berry_blue(i):
    def fn(v): r = math.hypot(v.x, v.y); t = math.atan2(v.y, v.x); k = 1 - .32 * math.exp(-(r / .26) ** 2) * (v.z > 0) + .10 * math.exp(-((r - .36 - .06 * math.cos(5 * t)) / .07) ** 2) * (v.z > 0); return V((v.x, v.y, v.z * .9 * k))
    return blob('blue', 'blue', (.62, .62, .62), 1, .03, i, (36, 30), fn, link=False)
def raspberry(i):
    vs, fs = [], []; sv, sf = sph(8, 6); g = random.Random(i)
    for j in range(9):
        z = j / 8; R = .78 * math.sqrt(max(.03, 1 - (z * .96) ** 2.2)); n = max(1, int(2 * pi * R / .33))
        for k in range(n): a = 2 * pi * (k + .5 * (j % 2)) / n; c = V((R * math.cos(a), R * math.sin(a), z * 1.45)); q = len(vs); rr = .185 * g.uniform(.9, 1.1); vs += [tuple(c + V(v) * rr) for v in sv]; fs += [tuple(x + q for x in f) for f in sf]
    return ob('rasp', vs, fs, 'rasp', link=False)
def penne():
    n, L, R = 28, 3.6, .46; vs = []; 
    for (r, inn) in ((R, 0), (R * .72, 1)):
        for j in range(9):
            for i in range(n): t = 2 * pi * i / n; rr = r * (1 + (.035 * math.cos(14 * t) if not inn else 0)); x = -L / 2 + L * j / 8; e = (j / 8 - .5) * 2; vs.append((x + rr * math.cos(t) * .9, rr * math.sin(t), rr * math.cos(t)))
    fs = [(o + j * n + i, o + j * n + (i + 1) % n, o + (j + 1) * n + (i + 1) % n, o + (j + 1) * n + i) for o in (0, 9 * n) for j in range(8) for i in range(n)] + [(e * n + i, e * n + (i + 1) % n, 9 * n + e * n + (i + 1) % n, 9 * n + e * n + i) for e in (0, 8) for i in range(n)]
    return ob('penne', vs, fs, 'pasta', link=False)
def heap(kinds, c, R, H, n, z0=0, flat=.5, core=None, sc=(.9, 1.1), base=None, pw=2., gap=.3):
    """горка: зёрна лежат на куполе (центр c, радиус R, высота H); kinds: {вид: доля}; base(r)->высота дна"""
    ks = [k for k, w in kinds.items() for _ in range(max(1, round(w * 100)))]; hgt = lambda r: H * max(0, 1 - (r / R) ** pw)
    if core: q = lathe('core', [(0, z0 + hgt(0) - gap)] + [(R * k, z0 + hgt(R * k) - gap) for k in np.linspace(.08, .95, 14)] + [(R * .8, z0 - 1.1), (0, z0 - 1.2)], core); q.location = (c[0], c[1], 0)
    for i in range(n):
        r = R * math.sqrt(rnd.random()); a = u(0, 2 * pi); k = rnd.choice(ks); p = rnd.choice(protos(k)); z = z0 + hgt(r) + (base(r) if base else 0) - u(0, .22) - (0 if core else u(0, .5) * hgt(r) * .6)
        sl = math.atan2(2 * H * r / R / R, 1); q = V((-math.sin(a), math.cos(a), 0)); rot = (M.Rotation(sl, 3, q) @ M.Rotation(u(0, 2 * pi), 3, 'Z') @ M.Rotation(u(-1, 1) * flat, 3, 'X') @ M.Rotation(u(-1, 1) * flat, 3, 'Y')).to_euler()
        inst(p, (c[0] + r * math.cos(a), c[1] + r * math.sin(a), z), rot, u(*sc))
# посуда ----------------------------------------------------------------------
def plate(R=12.5, mat='cer'):
    lathe('plate', [(0, .35), (R * .3, .35), (R * .58, .38), (R * .66, .55), (R * .74, 1.05), (R * .97, 1.75), (R, 1.86), (R, 1.72), (R * .97, 1.55), (R * .74, .82), (R * .62, .25), (R * .58, 0), (0, 0)], mat, 128); return .38
def bowl(R=8, H=5.6, mat='navy'):
    p = [(R * math.sin(t) ** .8 if t else 0, .7 + (H - .7) * (1 - math.cos(t)) ** 1.0) for t in np.linspace(0, pi / 2, 18)]; o = [(r + .32, z - .05) for r, z in p[::-1][:-4]]
    lathe('bowl', p + [(R + .16, H + .1), (R + .32, H)] + o + [(R * .45, .1), (R * .42, 0), (0, 0)], mat, 128)
    return lambda r: .7 + (H - .7) * (1 - math.sqrt(max(0, 1 - min(1, r / R) ** 2.5)))
def glass(R=3.4, H=13, fill=.86, mat='milk', p=(0, 0), foam=None, taper=.88):
    rb = R * taper; o = lathe('glass', [(0, 0), (rb * .92, 0), (rb, .25), (R, H), (R - .1, H + .08), (R - .2, H), (rb - .2, .9), (rb * .8, .7), (0, .7)], 'glass', 96); o.location = (*p, 0); h = H * fill; rr = lambda z: rb + (R - rb) * z / H - .19
    q = lathe('liq', [(0, .72), (rb * .8, .72), (rr(.95), .95), (rr(h), h), (rr(h) - .15, h - .06), (0, h - .06)], mat, 96); q.location = (*p, 0)
    if foam: f = blob('foam', foam, (rr(h) * .97, rr(h) * .97, .5), 1.5, .08, 1, (48, 16)); f.location = (*p, h - .2)
    return h
def jar(p=(0, 0), R=3.6, H=8.5, fill=.8, mat='pb', lid=None):
    o = lathe('jar', [(0, 0), (R * .9, 0), (R, .4), (R, H * .8), (R * .84, H * .9), (R * .84, H), (R * .78, H), (R * .78, H * .9), (R * .94, H * .79), (R * .94, .6), (R * .8, .4), (0, .4)], 'glass', 96); o.location = (*p, 0); h = H * .8 * fill + .3
    q = lathe('jl', [(0, .42), (R * .8, .42), (R * .93, .62), (R * .93, h), (R * .6, h + .15), (R * .3, h - .05), (0, h + .2)], mat, 96); q.location = (*p, 0)
    if lid: l = lathe('lid', [(0, H + .5), (R * .85, H + .5), (R * .9, H + .4), (R * .9, H - .9), (R * .86, H - .9)], lid, 96); l.location = (*p, 0)
    return h
def fork(p, rz): o = scan('030_fork', 19, .2); o.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = .9; return rest(o, p, 0, (0, 0, rz))
# сцена -----------------------------------------------------------------------
def scene(res, sam, tgt=(0, 0, 1.5), dist=62, el=42, az=0, lens=70, dof=0):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = sam; s.cycles.use_denoising = True; s.cycles.max_bounces = 10; s.cycles.transmission_bounces = 10; s.cycles.caustics_refractive = False; s.cycles.caustics_reflective = False; s.render.resolution_x, s.render.resolution_y = res; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .22
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, .975, .94, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
    def area(loc, size, e, col): l = bpy.data.lights.new('a', 'AREA'); l.energy = e; l.size = size; l.color = col; o = bpy.data.objects.new('a', l); s.collection.objects.link(o); o.location = loc; o.rotation_euler = (V(tgt) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
    area((-42, 46, 52), 34, 62000, (1, .95, .87)); area((50, 10, 34), 40, 11000, (.9, .95, 1)); area((0, -60, 50), 50, 7000, (1, .98, .95))
    fl = ob('floor', [(-300, -300, 0), (300, -300, 0), (300, 300, 0), (-300, 300, 0)], [(0, 1, 2, 3)], mt('table', ['#cfc8bd', '#dcd6cc', '#e4dfd6'], .12, .7, .12, 1.2, lohi=(.3, .7)))
    c = bpy.data.cameras.new('c'); c.lens = lens; o = bpy.data.objects.new('c', c); s.collection.objects.link(o); s.camera = o; e, a = math.radians(el), math.radians(az); d = V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); o.location = V(tgt) + d * dist; o.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); c.clip_end = 2000
    if dof: c.dof.use_dof = True; c.dof.focus_distance = dist; c.dof.aperture_fstop = dof / 100
    return o
def reset(seed=7): bpy.ops.wm.read_factory_settings(use_empty=True); C.clear(); rnd.seed(seed)
