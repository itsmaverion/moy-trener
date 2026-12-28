from items import *
def I(f):
    def g(): f()
    return g
def glassof(mat, foam=None): return lambda: glass(3.4, 12.5, .88, mat, foam=foam)
def bowlof(kinds, H=1.8, n=900, mat='cer', **k):
    def f(): b = bowl(6.4, 4.4, mat); heap(kinds, (0, 0), 5.6, H, n, 3.5, **k)
    return f
def p_egg(): egg((-2.6, 1.2), (0, 0, .5)); egg((2.4, 1.6), (0, 0, 2.3)); halfegg((0, -2.4, 1.9), (0, 0, .3))
def p_cot(): bowl(6.4, 4.4, 'navy'); heap({'curd': 1}, (0, 0), 5.6, 1.7, 1100, 3.5, core='curd', sc=(.7, 1.35))
def p_chicken(): plate(10); drum((-.5, 1.6, .5), .35, .95); drum((.8, -2.2, .5), 3.4, .95); leaf((5, 3, .6), 1.2, 2)
def p_fillet(): cube('board', 'wood', (17, 11, 1.2), .3, True).location = (0, 0, .6); fillet((-1, 1.2, 1.2), .3, .82, raw=True); fillet((1.4, -2, 1.2), .15, .78, raw=True, h=1.7)
def p_tuna(): o = scan('007_tuna_fish_can', 8.6, .3); rest(o, (-3.6, 2.2)); bowl_s = lathe('sb', [(0, .3), (3.4, .3), (4.2, 1.5), (4.4, 1.5), (3.6, 0), (0, 0)], 'cer', 96); bowl_s.location = (3, -2, 0); heap({'tuna': 1}, (3, -2), 3.0, 1.2, 46, 1.2, core='tuna')
def p_salmon(): plate(10); [salmon((-2.6 + i * 1.6, -2.2 + i * 1.3, .75 + .2 * i), .5 + .12 * i, 1.0, i * 1.3) for i in range(4)]; leaf((-4, 3.2, .8), 1.4, .3)
def p_mince(): bowl(6.4, 4.4, 'cer'); heap({'mince': 1}, (0, 0), 5.5, 1.5, 900, 3.5, core='mince')
def p_whey():
    o = lathe('tub', [(0, 0), (5, 0), (5.3, .3), (5.3, 11), (4.9, 11.6), (0, 11.6)], 'black', 96); o.location = (-2.6, 3, 0); l = lathe('tl', [(0, 14.2), (5.2, 14.2), (5.45, 13.9), (5.45, 11.8), (0, 11.8)], 'label', 96); l.location = (-2.6, 3, 0); b = lathe('bd', [(5.36, 2), (5.36, 9.4)], 'paper', 96); b.location = (-2.6, 3, 0); b2 = lathe('bd2', [(5.4, 4.2), (5.4, 7)], 'label', 96); b2.location = (-2.6, 3, 0)
    s = lathe('scoop', [(0, .2), (2.2, .2), (2.6, 3), (2.75, 3), (2.4, 0), (0, 0)], 'plast', 64); s.location = (4.2, -3.4, 0); blob('w', 'whey', (2.45, 2.45, 1.3), 1.5, .12, 1, (48, 24)).location = (4.2, -3.4, 2.7); blob('w2', 'whey', (2.6, 1.8, .6), 1.5, .2, 2, (48, 24)).location = (0, -5, 0)
def p_hum(): bowl(6.4, 4.0, 'cer'); swirl(5.8, 'hum', 2.7, 1.2); drizzle((0, 0), 3.2, 3.62, 'oil', 5, .15); specks('paprika', (0, 0), 4.2, 90, 3.7, .1); [inst(protos('chickp')[i % 4], (1.0 * math.cos(i * 1.3), 1.0 * math.sin(i * 1.3), 4), (i, i, i)) for i in range(5)]
def p_kefir(): glass(3.4, 12, .84, 'yog')
def p_yog(): pack_cot((0, 0)); protos('blue'); [rest(inst(protos('blue')[i % 3], (0, 0, 0), s=1.1), q) for i, q in enumerate([(4.8, -2), (5.4, -.4), (-4.9, -2.2)])]
def p_cheese(): wedge((-5.2, 1.2, 0), -.25, 1.0); cheese_sl((3.2, -4.4, 0), .5, .62)
def p_butter():
    cube('dish', 'cer', (13, 8, .7), .3, True).location = (0, 0, .35); cube('but', 'butter', (7.2, 4.6, 3.2), .14, True).location = (-1, .3, 2.3)
    for i in range(2): q = cube('bs', 'butter', (.7, 4.6, 3.1), .1, True); q.location = (3.4 + i * 1.5, .1, 1.1 + .9 - .6 * i); q.rotation_euler = (0, .75 + .55 * i, .05)
def p_bread(): bread((-1.5, 2.6, 5.2), (1.25, 0, .05)); bread((.4, .6, 5.0), (1.12, 0, -.05)); bread((1, -4.6, .0), (0, 0, .3))
def p_lavash():
    for i in range(3): o = slab('lf', [(7.4 * (1 + .03 * math.sin(3 * t + i)) * math.cos(t) * 1.15, 6 * math.sin(t) * (1 + .03 * math.sin(5 * t + i))) for t in np.linspace(0, 2 * pi, 80)[:-1]], .32, mt('lavm', ['#fff'], img=im('lavash'), rough=.75, bump=.35, bs=2, sss=.1, dist=.15), 'dough'); at(o, (.4 * i, .3 * i, .33 * i), (0, 0, 1.2 * i))
    lav((0, -1.5, 1.0), .25, .8, 13, 2)
def p_potato(): potato((-3.4, 1.4), 1, 1, .4); potato((3.1, 2), .92, 2, 1.9); potato((.6, -2.6), .95, 5, 2.8); potwedge((6, -3, 0), .4, 2, .75)
def ban_scan(p, rz, s=17): o = scan('011_banana', s, .5); return rest(o, p, 0, (0, 0, rz))
def p_banana(): ban_scan((0, 3), 2.0); row(bslice, (-4.5, -3.4), (3.4, -4.4), 6, .42, .15, s=1.0)
def p_apple(): rest(scan('013_apple', 8, .28, .3), (0, 0))
def p_berries(): bowl(6.4, 4.4, 'cer'); heap({'blue': .5, 'rasp': .28, 'currant': .12}, (0, 0), 5.0, 1.5, 150, 3.7, flat=1.2, core='blue'); [rest(at(scan('012_strawberry', 3.4, .3, .3), s=3.4), q, z, (.3, .2, a)) for q, z, a in (((-1.5, -1.8), 4.6, 1), ((2.2, .8), 4.6, 2.5), ((-1, 2.4), 4.5, 4))]
def p_tomato(): tomato((-2.6, 1.8), .95, .3); tomato((3.6, 2), .85, 1.4); tslice((.2, -3.6, 0), (0, 0, .3), .95, .8)
def p_cuc(): cucumber((0, 2), .35, .95); [cslice((-4 + 2.2 * i, -2.6 - .5 * i, .02 + .1 * i), (.0 if i == 0 else .12, .1, i), 1.05, .4) for i in range(4)]
def p_frozen(): bowl(6.4, 4.4, 'cer'); heap({'pea': .3, 'corn': .22, 'cube': .3}, (0, 0), 5.5, 1.1, 640, 3.6, flat=1.2, core='pea'); [broccoli((x, y, z), s, i, r) for i, (x, y, z, s, r) in enumerate([(-2, 1, 4.9, .95, (.2, -.3, 0)), (2, 1.8, 4.7, .9, (-.2, .35, 1)), (.6, -2, 4.8, .8, (.4, .1, 2))])]
def p_carrot(): carrot((-6.5, 2.8), -.25, .95); carrot((-7, -.4), -.1, .85); carrot((-5.8, -3.4), .08, .8)
def avo(p, rz=0, s=1, r=(0, 0, 0)): q, _, _ = avocado(p, rz, s); return rest(q, p[:2], p[2] if len(p) > 2 else 0, (r[0], r[1], rz))
def p_avocado(): avo((-3.2, .4), .35, 1.0, (-1.05, 0)); avo((3.4, 0), 2.7, 1.0, (.0, 0)) if 0 else avo((3.4, .4), -.3, 1.0, (2.0, 0))
def p_nuts(): bowl(6.4, 4.4, 'cer'); heap({'almond': .5, 'cashew': .25, 'hazel': .25, 'walnut': .08}, (0, 0), 5.0, 1.4, 170, 3.8, flat=1.1, core='almond', gap=.7)
def p_pb(): jar((0, 1), 3.9, 8.6, .95, 'pb'); [inst(protos('peanut')[i % 4], (q[0], q[1], .42), (0, 0, i * 1.3)) for i, q in enumerate(((-5, -3), (-4, -4.2), (-5.8, -4.6), (4.6, -3.4), (5.6, -2.2), (3.4, -4.6), (5, -4.8)))]
def bottle(p, mat='oil', s=1):
    o = lathe('bt', [(0, 0), (2.9, 0), (3.1, .3), (3.1, 12), (2.6, 14), (1.3, 16.2), (1.15, 19.5), (1.35, 19.6), (1.35, 20.3), (.9, 20.3), (.9, 16.2), (2.3, 13.9), (2.85, 11.9), (2.85, .5), (0, .5)], 'glass', 96); q = lathe('bl', [(0, .52), (2.83, .52), (2.83, 11.9), (2.28, 13.9), (1.7, 14.7), (0, 14.7)], mat, 96); q.parent = o; c = lathe('ck', [(0, 19), (.88, 19), (.95, 21.6), (0, 21.7)], 'cork', 48); c.parent = o; l = lathe('lb', [(3.14, 3), (3.14, 8.5)], 'paper', 96); l.parent = o; return at(o, (*p, 0), s=s)
def p_oil(): bottle((-2, 2), s=.78); d = lathe('dd', [(0, .3), (2.6, .3), (3.3, 1.2), (3.5, 1.2), (2.8, 0), (0, 0)], 'cer', 96); d.location = (4, -3, 0); q = lathe('do', [(0, .32), (2.6, .32), (3.1, .95), (0, .95)], 'oil', 96); q.location = (4, -3, 0)
def p_honey(): jar((0, .6), 3.8, 8, .95, 'honey'); o = lathe('hd', [(0, 0), (3, 0), (0, .1)], 'honey'); o.scale = (.01,) * 3
def p_choco(): choco((-.6, 1.4, 0), .3); choco((2, -4, 0), -.25, 1, 2, 1); choco((-4.2, -4.4, 0), .7, 1, 1, 1)
def p_dumpl(): plate(9.5); heapd(17, 5.2); leaf((1, .5, 3.3), 1.2, 1)
def heapd(n, R):
    P = [(0, 0)] + [(R * .62 * math.cos(a), R * .62 * math.sin(a)) for a in np.linspace(0, 2 * pi, 7)[:-1]]
    if n > 10: P = [(R * k * math.cos(a), R * k * math.sin(a)) for k, m in ((.0, 1), (.48, 5), (.95, 10)) for a in (np.linspace(0, 2 * pi, m + 1)[:-1] + k)]
    for i, (x, y) in enumerate(P): dumpling((x + u(-.2, .2), y + u(-.2, .2), .5 + u(0, .15)), u(0, 6), 1, (u(-.15, .15), u(-.15, .15)))
    for i in range(max(3, n // 4)): a = u(0, 6.3); dumpling((R * .33 * math.cos(a + i * 2), R * .33 * math.sin(a + i * 2), 1.75), u(0, 6), 1, (u(-.3, .3), u(-.3, .3)))
    specks('pepper', (0, 0), R, 60, 2.0, .05)
def p_wrap(): lav((-1.5, 1.4, 0), -.95, 1.05, 13, 2.7, ['chick', 'tomato', 'cuc', 'let', 'chick'])
def p_sand(): sandwich((0, 3.0, 0), pi + .25, 1.12) if 0 else sandwich((0, -1, 0), .2, 1.1)
def p_plov(): plate(10); heap({'plov': .93, 'cstick': .07}, (0, 0), 6.4, 2.2, 3600, .7, core='plovrice'); [at(blob('mt', 'cooked', (1.25, 1.0, .85), 1.3, .35, i, (30, 20)), (2.6 * math.cos(i * 1.4), 2.6 * math.sin(i * 1.4), 2.5), (0, 0, i)) for i in range(5)]; leaf((-1, .3, 3.2), 1.2, .6)
def p_pasta(): bowl(6.4, 4.4, 'cer'); heap({'penne': 1}, (0, 0), 4.3, 1.5, 85, 3.9, flat=.5, core='pasta', gap=.9)
FOODS = dict(egg=p_egg, cottage=p_cot, chicken=p_chicken, fillet=p_fillet, tuna=p_tuna, salmon=p_salmon, mince=p_mince, whey=p_whey, beans=bowlof({'bean': 1}, 1.5, 260, 'cer', core='bean', flat=1), hummus=p_hum, milk=glassof('milk'), kefir=p_kefir, yogurt=p_yog, cheese=p_cheese, butter=p_butter, oats=bowlof({'oat': 1}, 1.4, 1700, 'navy', core='oat', flat=.7), rice=bowlof({'rice': 1}, 1.6, 4600, 'navy', core='rice'), buck=bowlof({'buck': 1}, 1.6, 4600, 'cer', core='buck'), pasta=p_pasta, bread=p_bread, lavash=p_lavash, potato=p_potato, granola=bowlof({'gran': .55, 'oat': .3, 'almond': .06, 'currant': .1}, 1.7, 620, 'cer', core='gran', flat=1), banana=p_banana, apple=p_apple, berries=p_berries, tomato=p_tomato, cucumber=p_cuc, frozen=p_frozen, carrot=p_carrot, avocado=p_avocado, nuts=p_nuts, pb=p_pb, oil=p_oil, honey=p_honey, choco=p_choco, dumpl=p_dumpl, wrap=p_wrap, sand=p_sand, sushi=p_plov)
def run(tab, out, res, sam, ids):
    import time
    from mathutils import Euler
    os.makedirs(out, exist_ok=True)
    for k in ids:
        t = time.time()
        try:
            reset(sum(map(ord, k))); tab[k](); bpy.context.view_layer.update(); lo, hi = np.full(3, 1e9), np.full(3, -1e9)
            for o in bpy.context.scene.objects:
                if o.hide_render or o.type not in ('MESH', 'CURVE'): continue
                P = np.array([o.matrix_world @ V(c) for c in o.bound_box]); lo, hi = np.minimum(lo, P.min(0)), np.maximum(hi, P.max(0))
            c = (lo + hi) / 2; el = 38 if hi[2] < 8 else 26; W = max(hi[0] - lo[0], (hi[1] - lo[1]) * math.sin(math.radians(el)) + (hi[2] - lo[2]) * math.cos(math.radians(el))); scene((res, res), sam, tuple(c), W * 70 / 36 * 1.02 + 4, el)
            bpy.context.scene.render.filepath = f'{out}/{k}.png'; bpy.ops.render.render(write_still=True); print('OK', k, round(time.time() - t, 1), flush=True)
        except Exception as e: import traceback; traceback.print_exc(); print('ERR', k, repr(e), flush=True)
if __name__ == '__main__': run(FOODS, sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:] or list(FOODS))
