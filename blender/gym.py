"""Упражнения: ключевые позы из приложения (ex.json) + ширина хвата, развороты кистей, снаряды, камера."""
import json, os, math, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from human import *
from pose import Rig, frame
from mathutils import Vector as V, Matrix as M
EXJ = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ex.json')))
W = lambda f, u, x=0: V((x, -f, u))          # вперёд, вверх, влево
IN, OUT, FW, UP, BK, DN = 'in', 'out', 'fw', 'up', 'bk', 'dn'
def dirv(k, sg):
    if isinstance(k, (tuple, list)): return V((k[2] * sg, -k[0], k[1]))
    return {'in': V((-sg, 0, 0)), 'out': V((sg, 0, 0)), 'fw': V((0, -1, 0)), 'bk': V((0, 1, 0)), 'up': V((0, 0, 1)), 'dn': V((0, 0, -1))}[k]
# снаряды ------------------------------------------------------------------
MT = {}
def mats():
    MT.update(steel=mat('steel', base=(.62, .63, .65), rough=.28), black=mat('rub', base=(.022, .022, .025), rough=.62, bump=.3, scale=500), pad=mat('pad', base=(.03, .032, .04), rough=.38, bump=.35, scale=900), frame=mat('fr', base=(.09, .10, .12), rough=.4), blue=mat('bl', base=(.02, .10, .55), rough=.45), wall=mat('wl', base=(.42, .44, .48), rough=.9), band=mat('bd', base=(.62, .08, .05), rough=.5), wood=mat('wd', base=(.25, .15, .08), rough=.6), matb=mat('mt', base=(.03, .06, .16), rough=.9, bump=.4, scale=300))
    MT['steel'].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 1
def cyl(a, b, r, m, v=24, bev=0):
    a, b = V(a), V(b); bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=max((b - a).length, .001), vertices=v, location=(a + b) / 2); o = bpy.context.object; o.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler(); o.data.materials.append(MT[m])
    if bev: x = o.modifiers.new('b', 'BEVEL'); x.width = bev; x.segments = 3; x.limit_method = 'ANGLE'
    for p in o.data.polygons: p.use_smooth = len(p.vertices) == 4
    return o
def box(c, size, m, rot=None, bev=.02):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c); o = bpy.context.object; o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(MT[m])
    if rot: o.rotation_euler = rot
    if bev: x = o.modifiers.new('b', 'BEVEL'); x.width = min(bev, min(size) * .45); x.segments = 4
    for p in o.data.polygons: p.use_smooth = True
    return o
def group(objs):
    e = bpy.data.objects.new('g', None); bpy.context.scene.collection.objects.link(e)
    bpy.context.view_layer.update()
    for o in objs: o.parent = e
    return e
def dumbbell(L=.30, R=.058): return group([cyl((-L / 2, 0, 0), (L / 2, 0, 0), .014, 'steel')] + [cyl((s * .075, 0, 0), (s * L / 2 * 1.02, 0, 0), R, 'black', 6 if 0 else 32, .01) for s in (-1, 1)] + [cyl((s * L / 2, 0, 0), (s * (L / 2 + .008), 0, 0), R * .5, 'steel', 32) for s in (-1, 1)])
def barbell(R=.225, half=1.02): return group([cyl((-half, 0, 0), (half, 0, 0), .014, 'steel')] + [cyl((s * .70, 0, 0), (s * half, 0, 0), .025, 'steel') for s in (-1, 1)] + [cyl((s * .71, 0, 0), (s * .755, 0, 0), R, 'black', 64, .012) for s in (-1, 1)] + [cyl((s * .757, 0, 0), (s * .79, 0, 0), R * .8, 'black', 64, .01) for s in (-1, 1)] + [cyl((s * .708, 0, 0), (s * .712, 0, 0), .07, 'steel', 48) for s in (-1, 1)])
def place(o, p, ax):
    o.matrix_world = M.Translation(p) @ frame(V(ax), V((0, 0, 1)) if abs(V(ax).normalized().z) < .9 else V((0, 1, 0))).to_4x4()
def bench(f0, f1, u, w=.30):
    box(W((f0 + f1) / 2, u - .04), (w, abs(f1 - f0), .08), 'pad', bev=.03); 
    for f in (f0 + .15, f1 - .15): cyl(W(f, .03), W(f, u - .08), .03, 'frame'); cyl(W(f, .03, -.25), W(f, .03, .25), .03, 'frame')
    cyl(W(f0 + .15, .12), W(f1 - .15, .12), .025, 'frame')
def incl(f0, u0, f1, u1, w=.30, th=.08):
    a, b = W(f0, u0), W(f1, u1); o = box((a + b) / 2, (w, (b - a).length, th), 'pad', bev=.03); d = (b - a).normalized(); x = V((1, 0, 0)); z = x.cross(d); o.matrix_world = M.Translation((a + b) / 2) @ M((x, d, z)).transposed().to_4x4(); return o
def tower(f, h=2.25, x=0):
    for s in (-.28, .28): cyl(W(f, 0, x + s), W(f, h, x + s), .035, 'frame')
    cyl(W(f, h, x - .3), W(f, h, x + .3), .035, 'frame'); box(W(f, .02, x), (.75, .5, .04), 'frame')
    for i in range(13): box(W(f + .02, .10 + i * .055, x), (.34, .12, .05), 'black', bev=.006)
class Rope:
    def __init__(s, r=.006, m='black'): s.o = cyl((0, 0, 0), (0, 0, 1), r, m, 12)
    def __call__(s, a, b): a, b = V(a), V(b); s.o.location = (a + b) / 2; s.o.rotation_mode = 'QUATERNION'; s.o.rotation_quaternion = (b - a).to_track_quat('Z', 'Y'); s.o.scale = (1, 1, (b - a).length)
# описание: hw ширина кистей (начало, конец); ew вынос локтя вбок; th куда смотрит большой палец; fw/tw стопы; cam азимут; eq снаряд
def e2(**k): return k
S = {
 'dbpress': e2(daf=(.13, .02), hw=(.34, .17), ew=(.42, .30), th=IN, cam=62, eq='db', hu=.585, set=lambda r: bench(-.75, .42, .47), fl=1),
 'bbpress': e2(daf=(.09, .0), hw=(.36, .36), ew=(.42, .40), th=IN, cam=48, eq='bb', hu=.585, el=.3, set=lambda r: bench(-.75, .42, .47)),
 'incline': e2(hw=(.33, .17), ew=(.42, .30), th=IN, cam=60, eq='db', set='incline'),
 'pushup': e2(hw=(.33, .33), ew=(.42, .30), flat=FW, th=IN, cam=68, abs=1),
 'ohpress': e2(hw=(.34, .18), ew=(.42, .30), th=IN, cam=42, eq='db', set='ohpress'),
 'latraise': e2(th=(FW, FW), cam=22, eq='db', da=(.03, .10), de=(-.02, .04)),
 'cablerow': e2(hw=(.09, .09), ew=(.14, .20), th=UP, cam=66, set='cablerow'),
 'dbrow': e2(cam=60, set='dbrow', one='R', th=FW),
 'pulldown': e2(th=IN, cam=150, da=(.10, .16), de=(.02, .02), set='pulldown'),
 'pullup': e2(th=IN, cam=152, da=(.06, .10), de=(.0, -.02), set='pullup'),
 'facepull': e2(hw=(.07, .30), ew=(.12, .46), th=(UP, UP), cam=52, set='facepull'),
 'rearfly': e2(th=UP, cam=148, da=(.52, .10), de=(.30, .03), set='rearfly'),
 'pushdown': e2(hw=(.16, .16), ew=(.19, .19), th=IN, cam=60, set='pushdown'),
 'ohtri': e2(hw=(.045, .045), ew=(.17, .14), th=(UP, UP), cam=62, set='ohtri'),
 'curl': e2(hw=(.26, .28), ew=(.21, .21), th=(FW, OUT), cam=45, eq='db'),
 'hammer': e2(hw=(.26, .24), ew=(.21, .21), th=(FW, (-.6, .8, 0)), cam=45, eq='db'),
 'squat': e2(hw=(.42, .42), ew=(.36, .36), th=IN, cam=52, eq='squat', fx=.19, kx=.27, toe=22, neck=-14),
 'goblet': e2(cam=52, set='goblet', fx=.19, kx=.27, toe=22, neck=-8),
 'rdl': e2(hw=(.27, .27), ew=(.29, .29), th=IN, cam=60, eq='bb', neck=-10),
 'split': e2(hw=(.27, .27), ew=(.28, .28), th=FW, cam=62, eq='db', set='split'),
 'lunge': e2(hw=(.27, .27), ew=(.28, .28), th=FW, cam=62, eq='db'),
 'legpress': e2(hw=(.30, .30), ew=(.34, .34), th=FW, cam=58, set='legpress', fx=.15, kx=.2, el=.28),
 'legcurl': e2(hw=(.22, .22), ew=(.30, .30), th=UP, cam=62, set='legcurl'),
 'calf': e2(hw=(.27, .27), ew=(.28, .28), th=FW, cam=60, eq='db', set='calf'),
 'hipthrust': e2(hw=(.32, .32), ew=(.38, .38), th=IN, cam=50, el=.34, set='hipthrust', fx=.16, kx=.18),
 'backext': e2(cam=62, set='backext', cross=1),
 'plank': e2(flat=FW, th=IN, cam=66, hu=.265),
 'deadbug': e2(hu=.125, hw=(.16, .16), ew=(.2, .2), flat=UP, th=IN, cam=60, two=1, set='mat'),
 'kneeraise': e2(hw=(.28, .28), ew=(.30, .30), th=IN, cam=52, set='bar'),
 'neckflex': e2(hw=(.10, .10), ew=(.34, .34), flat=FW, th=IN, cam=72, zoom=1, hu=.585, set=lambda r: bench(-.42, .42, .47)),
 'neckext': e2(hw=(.24, .24), ew=(.30, .30), th=FW, cam=72, zoom=1, hu=.625, set=lambda r: bench(-.75, .22, .52)),
 'chintuck': e2(hw=(.27, .27), ew=(.28, .28), flat=DN, th=FW, cam=78, close=1),
 'wallslide': e2(flat=UP, th=IN, cam=28, da=(-.06, -.06), de=(-.06, -.06), set='wall'),
 'pecstretch': e2(flat=UP, th=IN, cam=112, da=(-.02, -.10), de=(-.04, -.12), set='door'),
 'birddog': e2(hw=(.17, .17), ew=(.19, .19), flat=FW, th=IN, cam=66, two=1, abs=1, set='mat'),
 'bandrot': e2(th=UP, cam=22, da=(.24, .16), de=(-.02, -.02), set='band'),
}
MUS3 = { # центры и радиусы (x, вперёд, вверх в долях роста) для подсветки
 'chest': [(.085, .11, .725, .135, .12, .075)], 'back': [(.10, -.09, .69, .105, .09, .115)], 'traps': [(.055, -.06, .80, .085, .10, .065)], 'delts': [(.195, .0, .785, .068, .10, .07)], 'sidedelt': [(.205, .0, .785, .062, .10, .07)], 'reardelt': [(.185, -.06, .79, .075, .065, .06)],
 'abs': [(.0, .13, .652, .10, .10, .10)], 'lowback': [(.0, -.09, .59, .085, .08, .065)], 'glutes': [(.08, -.11, .505, .115, .11, .07)], 'neck': [(.0, .0, .845, .07, .10, .035)] }
