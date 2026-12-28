from prod import *
def mug(p, s=9, rz=.6): o = scan('025_mug', s, .3); return rest(o, p, 0, (0, 0, rz))
def m_shake(): h = glass(3.7, 14, .88, 'shake', foam='foam'); [bslice((q[0], q[1], 0 if i else 0), (0, 0, i), 1.05) for i, q in enumerate(((-7.0, -2.0), (-4.9, -4.8)))]; ban_scan((8.5, 3), 1.9, 16); heap({'oat': 1}, (4.8, -4), 2.0, .5, 70); tube('straw', [(.8, .4, 1.6), (1.6, .8, 9), (2.6, 1.3, 17.5)], .32, 'label')
def m_shake2(): glass(3.6, 13, .87, 'milk', (0, 0)); ban_scan((7.6, 0), 1.9, 17); s = lathe('scoop', [(0, .2), (2.2, .2), (2.6, 3), (2.75, 3), (2.4, 0), (0, 0)], 'plast', 64); s.location = (-6.6, -2, 0); blob('w', 'whey', (2.45, 2.45, 1.3), 1.5, .12, 1, (48, 24)).location = (-6.6, -2, 2.7)
def top(z, R, gran=0, ber=0, nut=0, straw=0, ox=0, oy=0):
    if gran: heap({'gran': .7, 'oat': .3, 'almond': .04}, (ox - R * .33, oy), R * .6, .75, gran, z, flat=1, core='gran')
    if ber: heap({'blue': .6, 'rasp': .4}, (ox + R * .42, oy - R * .1), R * .45, .6, ber, z + .25, flat=1.2)
    for i in range(straw): a = i * 2.1 + .6; rest(scan('012_strawberry', 2.9, .3, .3), (ox + R * .45 * math.cos(a), oy + R * .45 * math.sin(a)), z + .5, (.4, .3, a))
def m_kefirb(): bowl(7, 5.2, 'navy'); swirl(6.6, 'yog', 3.7, .5, 1.2); top(4.1, 6.4, 300, 22); drizzle((-1.8, 0), 3.8, 4.3, 'honey', 8, .1, dome=.9); glass(2.8, 9.5, .82, 'yog', (11.5, 5))
def m_oatsn(): bowl(7, 5.2, 'cer'); swirl(6.6, 'shake', 3.6, .5, 1); heap({'oat': 1}, (0, 0), 6.0, .5, 700, 3.75, core='shake'); top(4.3, 6.2, 0, 24, straw=2); o = blob('pbd', 'pb', (1.9, 1.6, .7), 1, .1, 2, (40, 20)); o.location = (-2.6, .4, 4.5)
def m_eggs(): plate(13); fried((-2.6, 1.6, .55), .92, 0, .3); fried((3.4, 3.0, .6), .86, 2, 1.8); fried((2.6, -3.3, .7), .82, 4, 4); [at(blob('ml', 'melt', (2.9, 2.2, .14), 1, .25, i, (32, 12)), q, (0, 0, i)) for i, q in enumerate(((-4.6, .2, .95), (.6, .1, 1.05), (4.6, -1.2, 1.0)))]; row(tslice, (-7.6, -1.6), (-3.2, -6.4), 5, .5, .6, s=.72); specks('pepper', (0, 0), 6, 90, 1.1, .05); leaf((5, .6, 1.2), 1.1, .5); bread((14.5, 5.5, 0), (0, 0, .35), 1.2); bread((14.2, 4.6, 1.3), (.06, 0, .15), 1.2)
def m_cott(): bowl(7, 5.2, 'navy'); heap({'curd': 1}, (0, 0), 6.1, 1.5, 1200, 4.1, core='curd', sc=(.7, 1.3)); row(bslice, (-4.4, -1.2), (-1.0, -3.6), 5, .5, 4.7, s=1.0); [inst(rnd.choice(protos(k)), (2.4 + u(-1.6, 1.6), 1.2 + u(-1.6, 1.6), 5.9 + u(-.2, .3)), (u(-.6, .6), u(-.6, .6), u(0, 6))) for k in ['almond'] * 5 + ['walnut'] * 3 + ['hazel'] * 4]; drizzle((1.4, .8), 3.4, 5.35, 'honey', 8, .11, dome=1.2)
def m_toast():
    plate(13)
    for i, (x, y, a) in enumerate(((-4.6, .8, .25), (4.6, -.6, -.15))):
        bread((x, y, .75), (0, 0, a), 1.2, s=.95); o = blob('gu', 'lettuce', (3.9, 4.0, .35), 1, .12, i, (48, 14)); o.data.materials[0] = mt('guac', ['#a9b94c', '#cdd67a', '#e2e39c'], 1.6, .45, .5, 4, .3); o.location = (x, y, 1.95); [salmon((x - .3 + .5 * j, y - 1.7 + 1.5 * j, 2.65 + .1 * j), a + .15 * j, .78, j * 2 + i, .3) for j in range(3)]; leaf((x + .5, y + .6, 3.35), .9, 1 + i); specks('pepper', (x, y), 2.6, 30, 3.1, .05)
    avo((14.5, 3.6), .3, .9, (-1.05, 0)); 
    for i in range(1): o = scan('014_lemon', 6, .4, .2); rest(o, (-14, 6.2), 0, (0, 0, .5))
def m_wrap(f): 
    def g(): plate(13); lav((-1.5, 3.0, .75), -.62, 1.0, 11.5, 2.7, f); lav((1.6, -2.7, .75), -.95, 1.0, 9.0, 2.7, f); extra(f)
    return g
def extra(f):
    if 'tuna' in f: row(cslice, (6.6, 4.6), (8.4, -.8), 5, .45, .8, s=.95)
    else: row(tslice, (6.2, 5.4), (8.4, 0), 4, .5, .8, s=.72)
    d = lathe('dip', [(0, .3), (2.2, .3), (2.9, 2.2), (3.1, 2.2), (2.5, 0), (0, 0)], 'navy', 96); d.location = (-7.0, -4.6, .9); swirl(2.65, 'yog', 2.5, .4, 1.4, (-7.0, -4.6)); leaf((-7.4, -4.6, 3.0), .7, .4)
def cherry(p, s=.45, half=False): 
    o = blob('ch', 'tomskin', (3, 3, 3), .6, .01, 1, (32, 22)); return at(o, p, (u(-.5, .5), u(-.5, .5), 0), s)
def twedge(p, rz=0, s=1):
    """долька помидора"""
    import bmesh; k = 'twp'
    if k not in C:
        g = blob('tw', 'tomskin', (3.2, 3.2, 2.7), .6, .01, 1, (64, 40), link=False); me = g.data; bm = bmesh.new(); bm.from_mesh(me); uvl = bm.loops.layers.uv.new('UV'); A = .62
        for no in ((-math.sin(A), math.cos(A) * 1, 0), (-math.sin(A), -math.cos(A), 0)):
            r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=no, clear_outer=True); e = [q for q in r['geom_cut'] if isinstance(q, bmesh.types.BMEdge)]
            for f in bmesh.ops.contextual_create(bm, geom=e)['faces']:
                f.material_index = 1; f.smooth = False
                for l in f.loops: q = l.vert.co; l[uvl].uv = (.5 + math.hypot(q.x, q.y) / 6.6 , .5 + q.z / 6.6)
        bm.to_mesh(me); bm.free(); me.materials.append(cut('tomato', bump=.2, bs=3)); C[k] = g
    return inst(C[k], p, (u(-.2, .2), 1.25 + u(-.2, .2), rz), s)
def m_beanb(): bowl(8, 5.4, 'cer'); heap({'bean': 1}, (0, 0), 7.0, 1.0, 330, 4.1, flat=1, core='bean'); heap({'tuna': 1}, (-2.6, 1.8), 3.2, 1.3, 40, 4.9, core='tuna'); [twedge((2.2 + 2.0 * math.cos(i * 1.25), -.6 + 2.6 * math.sin(i * 1.25), 6.0), i * 1.3, .72) for i in range(5)]; specks('pepper', (0, 0), 5.5, 60, 5.6, .05); leaf((-2.6, 1.6, 6.5), 1.2, .3); leaf((-1.6, .6, 6.3), 1.0, 2.2); bread((13.2, 4.5, 0), (0, 0, .4), 1.2); bread((12.8, 3.6, 1.3), (.06, 0, .1), 1.2)
def m_hums(): plate(12.6); d = lathe('dip', [(0, .3), (3.4, .3), (4.4, 2.6), (4.65, 2.6), (3.8, 0), (0, 0)], 'navy', 96); d.location = (-4.6, 3.0, .5); swirl(4.15, 'hum', 2.2, .9, 1.8, (-4.6, 3.0)); drizzle((-4.6, 3.0), 2.4, 3.0, 'oil', 5, .13); specks('paprika', (-4.6, 3), 3, 60, 3.1, .08); halfegg((3.6, 5.2, 2.5), (.05, .1, .6)); halfegg((6.6, 1.8, 2.5), (.1, -.05, 1.5)); halfegg((2.6, 1.2, 2.5), (-.05, .1, 2.6)); row(cslice, (-7.4, -3.2), (.4, -6.2), 7, .45, .7, s=1.0); at(bread((0, 0, 0), h=1.1, s=.78), (6.4, -3.6, .9), (.0, .12, .5)); at(bread((0, 0, 0), h=1.1, s=.78), (5.2, -4.6, 2.0), (.08, .0, .2)); specks('pepper', (5, 3), 3, 30, 2.62, .05)
def veg(c, R, n, z=.7, br=3):
    heap({'pea': .3, 'corn': .22, 'cube': .3}, c, R, .9, n, z, flat=1.2, core='pea'); [broccoli((c[0] + R * .55 * math.cos(i * 2.1 + .5), c[1] + R * .55 * math.sin(i * 2.1 + .5), z + 1.9), .8, i, (.35 * math.sin(i * 2.1), .3 * math.cos(i * 2), i)) for i in range(br)]
def m_riceb(): plate(12.6); heap({'rice': 1}, (-4.0, 3.0), 5.0, 2.8, 3000, .7, core='rice'); veg((4.6, 3.8), 4.4, 340); fillet((.6, -4.4, .75), .12, .92, 9); leaf((-4.4, 2.4, 3.6), 1.1, .5); specks('pepper', (0, -4), 5, 50, 3.4, .05)
def m_buckb(): plate(12.6); heap({'buck': 1}, (-3.6, 3.0), 5.4, 2.7, 3600, .7, core='buck'); fillet((1.6, -4.2, .75), .2, .95, 9); [twedge((q[0], q[1], 1.9), q[2], .8) for q in ((3.6, 6.2, 1.9), (6.0, 5.0, 1.5), (7.8, 2.6, 1.0), (4.6, 2.8, 2.3))]; leaf((-3.6, 2.6, 3.5), 1.2, .4); None
def m_pastab():
    bowl(9, 4.4, 'cer'); heap({'penne': 1}, (0, 0), 6.6, 1.7, 170, 3.4, flat=.5, core='sauce', gap=.9); heap({'mince': 1}, (0, -.2), 4.2, 1.3, 330, 4.7, core='sauce', flat=1); [at(blob('sc', 'sauce', (1.4, 1.1, .4), 1.2, .3, i, (24, 12)), (4.6 * math.cos(i * 1.3), 4.4 * math.sin(i * 1.3), 4.9 - .1 * i % .3), (0, 0, i)) for i in range(5)]
    q = cube('gr', 'cheese', (1.2, .13, .1), .03)
    for _ in range(130): r, a = 3.4 * math.sqrt(rnd.random()), u(0, 6.3); inst(q, (r * math.cos(a), r * math.sin(a), 6.25 - .07 * r * r + u(0, .25)), (u(-.4, .4), u(-.4, .4), u(0, 6)), u(.6, 1.2))
    leaf((-.6, .2, 6.6), 1.2, .7)
def m_pota(): plate(12.6); [potwedge((q[0], q[1], .5), a, i, .92) for i, (q, a) in enumerate((((-6.2, 3.4), .3), ((-1.6, 5.8), 1.1), ((-1.2, 1.2), 2.6), ((-6.6, -1.8), 1.8)))]; [at(cube('bt', 'butter', (1.5, 1.4, .5), .18, True), q, (.08, .1, .5)) for q in ((-1.5, 1.3, 2.65), (-6.1, 3.3, 2.65))]; [salmon((3.4 + 1.2 * i, -4.4 + 2.0 * i, .95 + .12 * i), .75 + .1 * i, 1.0, i * 1.7) for i in range(4)]; row(cslice, (-5.4, -5.6), (0.4, -7.4), 6, .45, .7, s=.9); [leaf(q, 1.0, a) for q, a in (((-6, 2.6, 2.7), 1), ((-1.4, 5.6, 2.6), .2), ((-1.6, .4, 2.7), 2.6), ((5.2, -.4, 1.9), .9))]
def m_dump(): plate(13.5); heapd(18, 6.2); d = lathe('dip', [(0, .3), (2.2, .3), (2.9, 2.2), (3.1, 2.2), (2.5, 0), (0, 0)], 'navy', 96); d.location = (14.6, -4.8, 0); swirl(2.65, 'yog', 1.6, .4, 1.4, (14.6, -4.8)); [cslice((8.0 * math.cos(a), 8.0 * math.sin(a), 1.0), (0, .12, a), .85) for a in np.linspace(-2.7, -.5, 8)]; leaf((.5, .5, 3.5), 1.3, 1); leaf((-2, -1.6, 2.8), 1.1, 3)
def m_snack(): bowl(5.6, 3.8, 'navy'); heap({'almond': .5, 'cashew': .25, 'hazel': .25, 'walnut': .08}, (0, 0), 4.3, 1.2, 130, 3.3, flat=1.1, core='almond', gap=.7); rest(scan('013_apple', 7.8, .28, .3), (11, 1.5)); [inst(rnd.choice(protos('almond')), (6.2 + i * 1.2, -4.4 + .5 * (i % 2), .36), (0, 0, i * 2)) for i in range(3)]
def m_sandw():
    plate(13)
    for i, (x, y, a) in enumerate(((-4.7, .9, .25), (4.7, -.5, -.15))): bread((x, y, .75), (0, 0, a), 1.25, s=.95); o = blob('ps', 'pb', (4.1, 4.2, .42), .9, .1, i, (64, 16)); o.location = (x, y, 2.0); R = M.Rotation(a, 3, 'Z'); [bslice(tuple(V((x, y, 2.35)) + R @ V((-2.0 + 2.0 * (k % 3) + (0 if k < 6 else 0), 2.4 - 2.35 * (k // 3), 0))), (u(-.08, .08), u(-.08, .08), k), .78, .6) for k in range(9)]
    None
def m_yog(): bowl(7, 5.2, 'cer'); swirl(6.6, 'yog', 3.7, .8, 1.5); heap({'gran': .62, 'oat': .3, 'almond': .06, 'currant': .08}, (-1.4, .3), 4.4, 1.1, 420, 4.0, flat=1, core='gran'); drizzle((-1.2, 0), 4.2, 4.3, 'honey', 8, .11, dome=1.35); [inst(protos('blue')[i % 3], (3.6 + .8 * math.cos(i * 1.4), -1.4 + 1.6 * math.sin(i * 1.4), 4.9), (u(-.5, .5), u(-.5, .5), i)) for i in range(4)]
def m_night(): bowl(7, 5.2, 'navy'); heap({'curd': 1}, (0, 0), 6.1, 1.4, 1200, 4.1, core='curd', sc=(.7, 1.3)); heap({'blue': .55, 'rasp': .45}, (.4, -.2), 3.4, .9, 34, 5.3, flat=1.2); drizzle((0, 0), 4.4, 5.0, 'honey', 9, .11, dome=1.5)
MEALS = dict(shake=m_shake, shake2=m_shake2, kefirb=m_kefirb, oatsn=m_oatsn, eggs=m_eggs, cott=m_cott, toast=m_toast, tunaw=m_wrap(['tuna', 'cuc', 'cheese', 'tuna', 'let']), chickw=m_wrap(['chick', 'tomato', 'cheese', 'chick', 'let']), beanb=m_beanb, hums=m_hums, riceb=m_riceb, buckb=m_buckb, pastab=m_pastab, pota=m_pota, dump=m_dump, snack=m_snack, sandw=m_sandw, yog=m_yog, night=m_night)
CAM = dict(shake=(0, 0, 6.6, 25, 25), shake2=(0, 0, 5.6, 24, 25), kefirb=(2.5, .5, 3, 25, 42), oatsn=(0, 0, 3.6, 18.5, 44), cott=(0, 0, 3.8, 18.5, 44), yog=(0, 0, 3.8, 18.5, 44), night=(0, 0, 3.8, 18.5, 44), eggs=(2.2, .4, .8, 28, 50), toast=(0, 0, .8, 26, 48), beanb=(3, .5, 2.8, 27, 46), pastab=(0, 0, 3.0, 22, 46), dump=(2.4, -.4, 1, 27, 48), sandw=(0, 0, .8, 26, 48), snack=(4, 0, 2.6, 22, 36))
if __name__ == '__main__':
    import time; out, w, sam = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); os.makedirs(out, exist_ok=True)
    for k in sys.argv[4:] or list(MEALS):
        t = time.time()
        try: reset(sum(map(ord, k))); MEALS[k](); x, y, z, W, el = CAM.get(k, (0, 0, 1, 25.5, 48)); scene((w, w * 3 // 4), sam, (x, y, z), W * 70 / 36, el); bpy.context.scene.render.filepath = f'{out}/{k}.png'; bpy.ops.render.render(write_still=True); print('OK', k, round(time.time() - t, 1), flush=True)
        except Exception as e: import traceback; traceback.print_exc(); print('ERR', k, repr(e), flush=True)
