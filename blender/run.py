"""python run.py sheet|frames <папка> <размер> <сэмплы> <кадров> id..."""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gym import *
MAP = {}
def F(p, R): return ((p[0] - 150) * R.U, (221 - p[1]) * R.U)
lerp = lambda a, b, t: [x + (y - x) * t for x, y in zip(a, b)] if isinstance(a, (list, tuple)) else a + (b - a) * t
def two(v, t): return lerp(v[0], v[1], t) if isinstance(v, tuple) and len(v) == 2 and not isinstance(v[0], str) and not isinstance(v[0], tuple) else v
def thumb(v, t, sg):
    if isinstance(v, tuple) and len(v) == 2: a, b = dirv(v[0], sg), dirv(v[1], sg); return a.lerp(b, t).normalized()
    return dirv(v, sg).normalized()
def solve(R, id, t):
    x, s = EXJ[id], S[id]; A, Z = x['fr']; q = {k: (lerp(A[k], Z[k], t) if k in Z and not isinstance(A[k], str) else A[k]) for k in A}
    fig_front = x.get('v') == 'f'; p = dict(foot={}, knee={}, ftrot={}, hand={}, elbow={}, thumb={}, flat={}, neck=two(s.get('neck', 0), t))
    tilt = q.get('t', 0) if not fig_front else two(s.get('tilt', 0), t); a = math.radians(tilt); sd = V((math.sin(a), math.cos(a)))
    if fig_front: hf, hu = two(s.get('hf', 0), t), (221 - q['h']) * R.U
    else: hf, hu = F(q['h'], R)
    hf += s.get('df', 0); hu = two(s['hu'], t) if 'hu' in s else hu + two(s.get('du', 0), t); hip = W(hf, hu); p['hip'] = hip; p['rot'] = M.Rotation(a, 3, 'X') @ M.Rotation(math.radians(two(s.get('yaw', 0), t)), 3, 'Z')
    tl = (R.sh - R.hip).length; sh = V((hf, hu)) + sd * tl
    toe = math.radians(s.get('toe', 8))
    for S_, sg in (('L', 1), ('R', -1)):
        far = S_ == 'L'; f = q.get('f2') if far and 'f2' in q else q['f']; k = q.get('k2') if far and 'k2' in q else q.get('k'); ft = q.get('ft2', q.get('ft')) if far and 'f2' in q else q.get('ft')
        if fig_front:
            p['foot'][S_] = W(s.get('footf', .0), .0723 + (212 - f[1]) * R.U if not s.get('hang') else (221 - f[1]) * R.U, sg * (f[0] * R.U + .02)); p['knee'][S_] = p['foot'][S_] + W(1, .5, sg * .08)
            if s.get('hang'): p['knee'][S_] = W(.6, hu - .4, sg * .12)
        else:
            ff, fu = F(f, R); fu = .0723 + (212 - f[1]) * R.U if ft is None else fu + s.get('dfu', 0); p['foot'][S_] = W(ff + s.get('dff', 0), fu, sg * s.get('fx', .11))
            if k: kf, ku = F(k, R); p['knee'][S_] = W(kf + s.get('df', 0) , ku, sg * s.get('kx', .12))
            else: mid = (hip + p['foot'][S_]) / 2; p['knee'][S_] = mid + W(.8, .5, 0); p['knee'][S_].x = sg * s.get('kx', .13) * 1.0 + (0)
        if ft == 'r': p['ftrot'][S_] = None
        else: p['ftrot'][S_] = M.Rotation(sg * toe, 3, 'Z') @ M.Rotation(math.radians(ft or 0), 3, 'X')
        # руки
        am = q.get('a2') if far and 'a2' in q else q.get('a'); em = q.get('e2') if far and 'e2' in q else q.get('e')
        if fig_front:
            shu = 221 - (q['h'] - 56); hh = hu + tl + ((221 - am[1]) - shu) * R.KH; he = hu + tl + ((221 - em[1]) - shu) * R.K
            p['hand'][S_] = W(hf + two(s['da'], t), hh, sg * (.20 + (am[0] - 22) * R.KH)); p['elbow'][S_] = W(hf + two(s['de'], t), he, sg * (.20 + (em[0] - 22) * R.K))
        elif am:
            sf = V((q['h'][0], 221 - q['h'][1])) + sd * 56; rel = (V((am[0], 221 - am[1])) - sf) * R.KH; w = sh + rel
            if s.get('abs'): w = V(F(am, R)); w.y = max(.035, .035 + (213 - am[1]) * R.U * .85)
            p['hand'][S_] = W(w.x + two(s.get('daf', 0), t), w.y + s.get('dau', 0), sg * two(s.get('hw', (.2, .2)), t))
            if em: r2 = sh + (V((em[0], 221 - em[1])) - sf) * R.K; p['elbow'][S_] = W(r2.x, r2.y, sg * two(s.get('ew', (.25, .25)), t))
            else: p['elbow'][S_] = W((sh.x + w.x) / 2 - .25, (sh.y + w.y) / 2 - .25, sg * two(s.get('ew', (.25, .25)), t))
        else: p['hand'][S_] = W(sh.x, sh.y - .3, sg * .2); p['elbow'][S_] = W(sh.x - .3, sh.y - .3, sg * .4)
        p['thumb'][S_] = thumb(s.get('th', FW), t, sg)
        if s.get('flat'): p['flat'][S_] = dirv(s['flat'], sg)
    if id in ('neckflex', 'neckext'): p['neck'] = q['n']
    if id == 'chintuck': p['prot'] = 24 * (1 - t) - 5 * t; p['neck'] = 3 * t
    p['T'] = M.Translation(hip) @ p['rot'].to_4x4() @ M.Translation(-R.hip)
    if id in ('squat', 'goblet', 'rdl'):      # стопы не отрываются: таз не выше, чем позволяют ноги
        while max((p['T'] @ R.h['upperleg01.' + S_] - p['foot'][S_]).length for S_ in 'LR') > (R.lth + R.lsh) * .988: p['hip'] = p['hip'] - V((0, 0, .002)); p['T'] = M.Translation(p['hip']) @ p['rot'].to_4x4() @ M.Translation(-R.hip)
    if id in MAP: MAP[id](R, p, t, q)
    fk_apply(id, p, t)
    return p
# особые случаи ---------------------------------------------------------------
def both(p, k, f): [p[k].__setitem__(S_, f(sg)) for S_, sg in (('L', 1), ('R', -1))]
def m_squat(R, p, t, q):
    c = p['T'] @ V((0, .105, 1.445)); p['bar'] = c; both(p, 'hand', lambda g: c + V((g * .40, 0, 0))); both(p, 'elbow', lambda g: c + V((g * .42, .10, -.30)))
def m_goblet(R, p, t, q):
    c = p['T'] @ V((0, -.235, 1.30)); p['db'] = c; r = p['rot']; both(p, 'hand', lambda g: c + r @ V((g * .045, .0, .06))); both(p, 'elbow', lambda g: c + r @ V((g * .20, .05, -.30))); both(p, 'flat', lambda g: (r @ V((g * -.35, -.35, .85))).normalized()); both(p, 'thumb', lambda g: r @ V((0, 1, .3)))
def m_backext(R, p, t, q):
    r = p['rot']; both(p, 'hand', lambda g: p['T'] @ V((-g * .10, -.165 - (.02 if g > 0 else 0), 1.31))); both(p, 'elbow', lambda g: p['T'] @ V((g * .24, -.25, 1.10))); both(p, 'flat', lambda g: (r @ V((-g * .8, -.05, .55))).normalized()); both(p, 'thumb', lambda g: r @ V((g * .3, 0, .9)))
def m_hipthrust(R, p, t, q):
    c = p['T'] @ V((0, -.150, .925)); p['bar'] = c; both(p, 'hand', lambda g: c + V((g * .33, 0, 0)))
def m_dbrow(R, p, t, q):
    p['hand']['L'] = W(p['hand']['L'].y * -1, .50, .17); p['flat']['L'] = dirv(FW, 1); p['thumb']['L'] = dirv(IN, 1); p['elbow']['L'] = p['hand']['L'] + V((.15, .15, .3)); p['foot']['R'].x = -.24; p['knee']['R'].x = -.24; p['foot']['L'].x = .08; a, b = p['hand']['R'].copy(), W(-.02, .74, 0); p['hand']['R'] = a.lerp(b, t); p['hand']['R'].x = -.23 - .05 * t; p['elbow']['R'] = W(-.12, 1.10, -.27)
def m_neckflex(R, p, t, q): both(p, 'hand', lambda g: p['T'] @ V((g * .09, -.135, 1.10))); both(p, 'flat', lambda g: (p['rot'] @ V((-g * .8, -.05, -.4))).normalized()); both(p, 'thumb', lambda g: p['rot'] @ V((0, 0, 1))); both(p, 'elbow', lambda g: p['T'] @ V((g * .36, .05, 1.05)))
def m_pullup(R, p, t, q):
    z = 2.12; p['hip'].z = .985 + .50 * t; p['hip'].y = -.0; both(p, 'hand', lambda g: W(.07, z, g * .40)); both(p, 'elbow', lambda g: W(.05 - .08 * t, 1.7, g * .75)); legs(p, .82, .25)
def legs(p, dn, bk):
    for S_, g in (('L', 1), ('R', -1)): p['foot'][S_] = p['hip'] + W(-bk, -dn, g * .10); p['knee'][S_] = p['hip'] + W(.6, -.5, g * .14); p['ftrot'][S_] = M.Rotation(math.radians(38), 3, 'X')
def m_kneeraise(R, p, t, q):
    p['hip'] = W(.0 + .10 * t, 1.045 + .02 * t); both(p, 'hand', lambda g: W(.0, 2.22, g * .27)); both(p, 'elbow', lambda g: W(-.1, 1.9, g * .5))
    a = math.radians(8 + 96 * t); b = math.radians(-6 - 2 * t)
    for S_, g in (('L', 1), ('R', -1)): k = p['hip'] + W(math.sin(a) * R.lth, -math.cos(a) * R.lth, g * .11); p['knee'][S_] = k + W(.1, .05, g * .02); p['foot'][S_] = k + W(math.sin(b) * R.lsh, -math.cos(b) * R.lsh, 0); p['ftrot'][S_] = M.Rotation(math.radians(25 - 15 * t), 3, 'X')
def m_legcurl(R, p, t, q):      # колено на месте, голень идёт по дуге вокруг него
    a = math.radians(lerp(6, 108, t))
    for S_, g in (('L', 1), ('R', -1)): h = p['T'] @ R.h['upperleg01.' + S_]; k = h + V((0, 1, -.03)).normalized() * R.lth; p['foot'][S_] = k + V((0, math.cos(a), math.sin(a))) * R.lsh; p['knee'][S_] = k + V((0, 0, -.3))
    both(p, 'hand', lambda g: W((p['T'] @ R.sh).y * -1 + .26, .50, g * .24)); both(p, 'elbow', lambda g: W(.55, .3, g * .7))
def m_cablerow(R, p, t, q): both(p, 'hand', lambda g: V((g * .09, p['hand']['L'].y - .025 * (1 - t) - .07 * t, lerp(p['hand']['L'].z, .655, t))))
MAP.update(pullup=m_pullup, kneeraise=m_kneeraise, legcurl=m_legcurl, cablerow=m_cablerow)
def m_plank(R, p, t, q):
    s = p['T'] @ R.sh; both(p, 'elbow', lambda g: V((g * .19, s.y + .01, .03))); both(p, 'hand', lambda g: V((g * .13, s.y - .34, .035))); p['rot'] = M.Rotation(math.radians(86), 3, 'X')
def m_legpress(R, p, t, q): both(p, 'knee', lambda g: (p['hip'] + p['foot']['L' if g > 0 else 'R']) / 2 + V((g * .25, 1, 1))); both(p, 'ftrot', lambda g: M.Rotation(math.radians(-135), 3, 'X') @ M.Rotation(g * .14, 3, 'Z'))
MAP.update(plank=m_plank, legpress=m_legpress, squat=m_squat, goblet=m_goblet, backext=m_backext, hipthrust=m_hipthrust, dbrow=m_dbrow, neckflex=m_neckflex)
def armlen(R, k): return (R.lup + R.lfo) * k
def span(R, k, *d): return math.sqrt(max(.01, armlen(R, k) ** 2 - sum(x * x for x in d)))      # остаток длины почти прямой руки
def m_bbpress(R, p, t, q):      # касание середины груди, вверху гриф над плечами, предплечья отвесно
    s = p['T'] @ R.sh; g = .40; c0, c1 = V((0, s.y - .15, .745)), V((0, s.y - .03, s.z + .110 + span(R, .992, g - .21))); c = c0.lerp(c1, t); p['bar'] = c
    both(p, 'hand', lambda k: c + V((k * g, 0, 0))); both(p, 'elbow', lambda k: s + V((k * (.70 - .2 * t), -.22, -.30)))
def m_rdl(R, p, t, q):          # руки прямые, гриф скользит вдоль ног
    s = p['T'] @ R.sh; y = lerp(-.155, -.175, t); z = s.z - .114 - span(R, .99, .05, y - s.y); c = V((0, y, z)); p['bar'] = c; both(p, 'hand', lambda k: c + V((k * .27, 0, 0))); both(p, 'elbow', lambda k: c + V((k * .5, .5, .3)))
def m_pulldown(R, p, t, q):     # корпус чуть назад, гриф к верху груди, локти вниз
    p['rot'] = M.Rotation(math.radians(-lerp(8, 17, t)), 3, 'X'); p['T'] = M.Translation(p['hip']) @ p['rot'].to_4x4() @ M.Translation(-R.hip); s = p['T'] @ R.sh
    c = V((0, s.y - .17, s.z + .162 + span(R, .985, .20, .14))).lerp(V((0, s.y - .155, s.z - .01)), t); both(p, 'hand', lambda k: c + V((k * .42, 0, 0))); both(p, 'elbow', lambda k: (s + c) / 2 + V((k * .36, .02, -.6)))
def m_deadbug(R, p, t, q):
    r = p['rot']; p['fk'] = {}; p['fk']['R'] = (V((.04, 0, 1)), V((.03, 0, 1))); d = sl(V((0, 0, 1)), r @ V((0, .22, 1)), t); p['fk']['L'] = (d, d)
    for S_, g in (('L', 1), ('R', -1)): p['flat'][S_] = p['fk'][S_][1].normalized(); p['thumb'][S_] = V((-g, 0, 0)) if S_ == 'R' else V((-1, 0, 0))
def m_birddog(R, p, t, q):
    p['rot'] = M.Rotation(math.radians(81), 3, 'X'); h = M.Translation(p['hip']) @ p['rot'].to_4x4() @ M.Translation(-R.hip) @ R.h['upperleg01.L']; a = math.radians(lerp(0, 91, t)); b = a + math.radians(lerp(88, 6, t))
    k = h + V((0, math.sin(a), -math.cos(a))) * R.lth; p['knee']['L'] = k + V((0, -math.cos(a), -math.sin(a) - .05)) * .3; p['foot']['L'] = k + V((0, math.sin(b), -math.cos(b))) * R.lsh
    u = V((0, -.03, -1)); d = sl(u, V((0, -1, .06)), t); p['fk'] = {'R': (d, d), 'L': (u, u)}
def m_pushup(R, p, t, q):        # тело прямой линией от стоп до плеч, ладони всё время на полу под плечами
    leg, tl = armlen(R, 0) + (R.lth + R.lsh) * .992, (R.sh - R.hip).length; A = V((0, .92, .13)); hs = lerp(.562, .235, t); a = math.asin((hs - A.z) / (leg + tl)); d = V((0, -math.cos(a), math.sin(a)))
    p['hip'] = A + d * leg; p['rot'] = M.Rotation(math.pi / 2 - a, 3, 'X'); p['T'] = M.Translation(p['hip']) @ p['rot'].to_4x4() @ M.Translation(-R.hip); s0 = p['T'] @ R.sh; y0 = A.y - math.cos(math.asin((.562 - A.z) / (leg + tl))) * (leg + tl)
    for S_, k in (('L', 1), ('R', -1)): p['foot'][S_] = A + V((k * .09, 0, 0)); p['knee'][S_] = (A + p['hip']) / 2 + V((k * .1, 0, -1)); p['hand'][S_] = V((k * .32, y0 + .015, .035)); p['elbow'][S_] = s0 + V((k * .45, .30, .10)); p['ftrot'][S_] = M.Rotation(math.radians(66), 3, 'X')
def m_split(R, p, t, q):         # заднее колено вниз, к полу, стопа подъёмом на скамье; передняя голень почти отвесно
    p['foot']['L'] = W(-.60, .535, .11); p['knee']['L'] = W(-.18, -1.2, .12); p['ftrot']['L'] = M.Rotation(math.radians(78), 3, 'X')
def m_pecstretch(R, p, t, q):    # предплечья на косяках неподвижны, корпус уходит вперёд
    p['hip'].y += .02 - .13 * t; p['hip'].z -= .045; p['foot']['L'] = W(.24, .0723, .12); p['foot']['R'] = W(-.08, .0723, -.12)
    both(p, 'knee', lambda k: p['hip'] + W(1.2, -.4, k * .13)); p['ftrot']['R'] = M.Rotation(0, 3, 'X')
def m_legpress(R, p, t, q):      # старт: колени чуть согнуты; низ: угол около 90
    d = V((0, -1, 1)).normalized(); c = lerp(.985, .73, t) * (R.lth + R.lsh)
    for S_, k in (('L', 1), ('R', -1)): p['foot'][S_] = p['hip'] + V((k * .15, 0, 0)) + d * c; p['knee'][S_] = p['hip'] + d * .4 + V((k * .10, .55, .55))
    both(p, 'ftrot', lambda g: M.Rotation(math.radians(-135), 3, 'X') @ M.Rotation(g * .14, 3, 'Z'))
MAP.update(split=m_split, pecstretch=m_pecstretch, legpress=m_legpress, bbpress=m_bbpress, rdl=m_rdl, pulldown=m_pulldown, deadbug=m_deadbug, birddog=m_birddog, pushup=m_pushup)
# движение рук по углам суставов: проверено по фото и инструкциям free-exercise-db -----------
def sl(a, b, t): a, b = a.normalized(), b.normalized(); w = a.angle(b, 0); return a.lerp(b, t).normalized() if w < 1e-3 else (a * math.sin((1 - t) * w) + b * math.sin(t * w)) / math.sin(w)
w_ = lambda o, f, u: (lambda g, r: V((o * g, -f, u)))                     # наружу, вперёд, вверх в мире
b_ = lambda o, f, u: (lambda g, r: r @ V((o * g, -f, u)))                 # то же относительно корпуса
FK = {  # плечо начало, конец; предплечье начало, конец; рукоятка (куда большой палец) начало, конец
 'dbpress': (b_(.74, -.20, -.52), b_(.03, 1, -.08), w_(-.04, 0, 1), w_(-.06, 0, 1), w_(-1, 0, 0), w_(-1, 0, 0)),
 'incline': (b_(.74, -.24, -.50), w_(.03, .02, 1), w_(-.04, 0, 1), w_(-.06, 0, 1), w_(-1, 0, 0), w_(-1, 0, 0)),
 'ohpress': (w_(.86, .36, -.28), w_(.16, .06, 1), w_(-.03, 0, 1), w_(-.16, 0, 1), w_(-1, 0, 0), w_(-1, 0, 0)),
 'latraise': (w_(.20, .05, -1), w_(1, .20, .0), w_(.16, .22, -1), w_(1, .45, -.04), w_(0, 1, 0), w_(.0, 1, -.12)),
 'curl': (w_(.10, .0, -1), w_(.10, .10, -1), w_(.12, .14, -1), w_(.08, .62, .75), w_(1, 0, 0), w_(1, 0, 0)),
 'hammer': (w_(.10, .0, -1), w_(.10, .10, -1), w_(.10, .14, -1), w_(.02, .62, .75), None, None),
 'dbrow': (w_(.08, .02, -1), w_(.20, -.95, .22), w_(.0, .02, -1), w_(.02, .06, -1), w_(0, 1, 0), w_(0, 1, 0)),
 'facepull': (w_(.02, 1, .05), b_(.95, .10, .04), w_(-.22, 1, .05), w_(-.38, .50, .78), w_(0, -.25, 1), w_(.1, -.85, .5)),
 'rearfly': (w_(.12, 1, -.04), w_(1, -.10, -.04), w_(-.12, 1, 0), w_(.97, .22, 0), w_(0, 0, 1), w_(0, 0, 1)),
 'pushdown': (w_(.02, .06, -1), w_(.02, .06, -1), w_(-.02, .80, .60), w_(-.02, .20, -1), w_(-1, 0, 0), w_(-1, 0, 0)),
 'split': (w_(.20, .0, -1),) * 2 + (w_(.10, .06, -1),) * 2 + (w_(0, 1, 0),) * 2, 'lunge': (w_(.20, .0, -1),) * 2 + (w_(.10, .06, -1),) * 2 + (w_(0, 1, 0),) * 2, 'calf': (w_(.20, .0, -1),) * 2 + (w_(.10, .06, -1),) * 2 + (w_(0, 1, 0),) * 2,
 'bandrot': (w_(.08, .02, -1),) * 2 + (w_(-.25, 1, .02), w_(.80, .62, .02), w_(0, 0, 1), w_(0, 0, 1)),
 'pecstretch': (w_(1, .08, .0), w_(1, -.42, .0), w_(.06, .02, 1), w_(.06, .02, 1), w_(-1, 0, 0), w_(-1, 0, 0)),
 'wallslide': (w_(1, -.02, -.28), w_(.52, .02, .85), w_(.0, -.0, 1), w_(-.12, .0, 1), w_(-1, 0, 0), w_(-1, 0, 0)),
}
def fk_apply(id, p, t):
    r = p['rot']; p.setdefault('fk', {})
    if id == 'ohtri':
        a = math.radians(6 + 124 * (1 - t))
        for S_, g in (('L', 1), ('R', -1)): p['fk'][S_] = (V((-.10 * g, -.06, 1)), V((-.36 * g, .93 * math.sin(a), .93 * math.cos(a)))); p.setdefault('pal', {})[S_] = (V((-.55 * g, .75, .15)), V((0, 0, 1)))
        return
    if id not in FK: return
    a0, a1, f0, f1, h0, h1 = FK[id]
    for S_, g in (('L', 1), ('R', -1)):
        if id == 'dbrow' and S_ == 'L': continue
        f = sl(f0(g, r), f1(g, r), t); p['fk'][S_] = (sl(a0(g, r), a1(g, r), t), f)
        if h0: p['thumb'][S_] = sl(h0(g, r), h1(g, r), t)
        else: p['thumb'][S_] = V((0, -(-f.z), -f.y))      # молот: рукоятка поперёк предплечья, большой палец вверх
        if id in ('wallslide', 'pecstretch'): p['flat'][S_] = f
# обстановка ------------------------------------------------------------------
def setup(id, R):
    s = S[id]; st = s.get('set'); dyn = []; eq = s.get('eq')
    one = s.get('one')
    if eq == 'db':
        for S_ in 'LR':
            o = dumbbell(); dyn.append(lambda J, p, o=o, S_=S_: place(o, J['g' + S_], J['ax' + S_]))
    if eq in ('bb', 'squat') or id == 'hipthrust':
        o = barbell(R=.225 if id in ('squat', 'rdl') else .175); dyn.append(lambda J, p, o=o: place(o, p.get('bar') or V((0, *((J['gL'] + J['gR']) / 2).yz)), V((1, 0, 0))))
    if callable(st): st(R)
    H = lambda J: (J['gL'] + J['gR']) / 2
    if st == 'incline': incl(-.42, 1.0, .12, .46); incl(.10, .46, .42, .50); cyl(W(-.15, .03), W(-.15, .72), .035, 'frame'); cyl(W(.3, .03), W(.3, .44), .03, 'frame'); cyl(W(-.2, .03), W(.35, .03), .03, 'frame')
    if st == 'ohpress': incl(-.33, 1.22, -.215, .50); incl(-.2, .46, .26, .46); cyl(W(.0, .03), W(.0, .42), .035, 'frame'); cyl(W(-.35, .03), W(.25, .03), .03, 'frame'); cyl(W(-.3, .03), W(-.3, .9), .03, 'frame')
    if st == 'cablerow':
        tower(1.35); incl(-.62, .33, -.12, .33, .34); cyl(W(-.37, .03), W(-.37, .3), .035, 'frame'); cyl(W(-.37, .06), W(1.35, .06), .03, 'frame')
        for g in (-.13, .13): box(W(.49, .28, g), (.13, .02, .28), 'black', rot=(math.radians(20), 0, 0))
        r = Rope(); h = group([cyl((0, 0, -.06), (0, 0, .06), .014, 'steel') if 0 else cyl((x, 0, -.065), (x, 0, .065), .015, 'black') for x in (-.09, .09)] + [cyl((-.09, 0, 0), (0, -.09, 0), .008, 'steel'), cyl((.09, 0, 0), (0, -.09, 0), .008, 'steel')]); dyn += [lambda J, p: r(W(1.3, .72), H(J) + W(.09, 0)), lambda J, p: setattr(h, 'location', H(J))]
    if st == 'dbrow':
        bench(-.85, .62, .47); o = dumbbell(); dyn.append(lambda J, p: place(o, J['gR'], J['axR']))
    if st in ('pulldown', 'rearfly'):
        incl(-.13, .46, .26, .46, .34); cyl(W(0, .03), W(0, .42), .035, 'frame'); cyl(W(-.3, .03), W(.75, .03), .03, 'frame')
    if st == 'pulldown':
        tower(.80, 2.2); cyl(W(.8, 2.2), W(.12, 2.2), .03, 'frame'); box(W(.22, .63), (.44, .12, .11), 'pad', bev=.05); b = cyl((-.6, 0, 0), (.6, 0, 0), .014, 'steel'); r = Rope(); dyn += [lambda J, p: setattr(b, 'location', H(J)), lambda J, p: r(W(.13, 2.2), H(J))]
    if st == 'rearfly':
        incl(.215, .62, .215, 1.32, .26); cyl(W(.32, .03), W(.32, 2.0), .045, 'frame'); tower(.75, 2.0)
        for g, S_ in ((1, 'L'), (-1, 'R')): r = Rope(.016, 'frame'); h = cyl((0, 0, -.08), (0, 0, .08), .016, 'black'); dyn += [lambda J, p, r=r, S_=S_, g=g: r(W(.30, J['g' + S_].z + .12, g * .05), J['g' + S_] + V((0, 0, .09))), lambda J, p, h=h, S_=S_: setattr(h, 'location', J['g' + S_])]
    if st in ('pullup', 'bar'):
        J0 = R.apply(solve(R, id, 0)); z = J0['gL'].z; y = J0['gL'].y; cyl((-.75, y, z), (.75, y, z), .016, 'steel')
        for g in (-.75, .75): cyl((g, y, 0), (g, y, z + .02), .035, 'frame'); box((g, y, .02), (.08, .8, .04), 'frame')
    if st == 'facepull':
        tower(1.45); r = Rope(); a, b = Rope(.012, 'black'), Rope(.012, 'black'); dyn += [lambda J, p: r(W(1.40, 1.62), W(-H(J).y + .16, H(J).z + .02)), lambda J, p: a(W(-H(J).y + .16, H(J).z + .02), J['gL'] + V((0, 0, -.05))), lambda J, p: b(W(-H(J).y + .16, H(J).z + .02), J['gR'] + V((0, 0, -.05)))]
    if st == 'pushdown':
        tower(.75, 2.2); cyl(W(.75, 2.15), W(.22, 2.15), .03, 'frame'); r = Rope(); b = cyl((-.24, 0, 0), (.24, 0, 0), .014, 'steel'); dyn += [lambda J, p: r(W(.22, 2.15), H(J)), lambda J, p: setattr(b, 'location', H(J))]
    if st == 'ohtri':
        o = dumbbell(.27, .066); dyn.append(lambda J, p: place(o, (J['gL'] + J['gR']) / 2 + V((0, 0, -.075 - .012)), V((0, 0, 1))))   # ладони снизу под верхним диском, гантель висит
    if st == 'goblet': o = dumbbell(.30, .075); dyn.append(lambda J, p: place(o, p['db'], p['rot'] @ V((0, 0, 1))))
    if st == 'split': box(W(-.74, .41), (.9, .34, .10), 'pad', bev=.03); [cyl(W(-.74, 0, g), W(-.74, .36, g), .03, 'frame') for g in (-.35, .35)]
    if st == 'legpress':
        incl(-1.02, .78, -.60, .20, .5, .10); incl(-.60, .21, -.28, .27, .5, .10); [cyl(W(-.24, .28, g), W(1.05, 1.57, g), .03, 'steel') for g in (-.2, .2)]; [cyl(W(1.05, 0, g), W(1.05, 1.60, g), .035, 'frame') for g in (-.2, .2)]; cyl(W(-.9, .05, -.42), W(.95, .05, -.42), .03, 'frame'); cyl(W(-.9, .05, .42), W(.95, .05, .42), .03, 'frame'); cyl(W(-.7, .05), W(-.7, .28), .04, 'frame')
        o = group([box((0, 0, 0), (.78, .62, .04), 'black', bev=.01)] + [cyl((g * .40, 0, .20), (g * .46, 0, .20), .19, 'black', 48, .01) for g in (-1, 1)] + [cyl((-.52, 0, .20), (.52, 0, .20), .024, 'steel')] + [cyl((g * .2, 0, 0), (g * .2, 0, .2), .025, 'frame') for g in (-1, 1)])
        J0 = R.apply(solve(R, id, 0)); [(place(cyl((-.08, 0, 0), (.08, 0, 0), .017, 'black'), J0['g' + S_], J0['ax' + S_]), cyl(J0['g' + S_] - J0['ax' + S_] * .07, J0['g' + S_] - J0['ax' + S_] * .07 + V((0, 0, -.28)), .014, 'frame')) for S_ in 'LR']
        def mv(J, p): c = (J['fL'] + J['fR']) / 2; n = V((0, -1, 1)).normalized(); tt = V((0, 1, 1)).normalized(); o.matrix_world = M.Translation(c + n * .095 + tt * .06) @ frame(V((1, 0, 0)), tt).to_4x4()
        dyn.append(mv)
    if st == 'legcurl':
        bench(-.50, .85, .56, .4); a = Rope(.025, 'frame'); b = cyl((-.24, 0, 0), (.24, 0, 0), .06, 'pad'); piv = W(-.52, .60)
        def mv(J, p): c = (J['fL'] + J['fR']) / 2; d = (J['fL'] - J['kL']).normalized(); n = V((1, 0, 0)).cross(d); n = n if n.z > 0 or 0 else n; bk = J['D']['lowerleg01.L'].to_3x3() @ V((0, 1, 0)); b.location = c + bk * .105 - d * .03; a(piv + V((-.27, 0, 0)), V((-.27, b.location.y, b.location.z)))
        dyn.append(mv); a2 = Rope(.018, 'steel'); dyn.append(lambda J, p: a2(V((-.27, b.location.y, b.location.z)), V((.24, b.location.y, b.location.z))))
        J0 = R.apply(solve(R, id, 0)); [(place(cyl((-.07, 0, 0), (.07, 0, 0), .017, 'black'), J0['g' + S_], J0['ax' + S_]), cyl(J0['g' + S_] + V((0, 0, -.07)), W(.70, .50, 0), .014, 'frame')) for S_ in 'LR']
    if st == 'calf': box(W(.12, .045), (.7, .24, .09), 'wood', bev=.01)
    if st == 'hipthrust': box(W(-.74, .36), (1.1, .38, .12), 'pad', bev=.04); [cyl(W(-.74, 0, g), W(-.74, .32, g), .03, 'frame') for g in (-.4, .4)]
    if st == 'backext':
        for g in (-.12, .12): incl(-.115, .50, .055, .67, .20, .10).location.x = g
        cyl(W(.02, .03), W(-.0, .55), .035, 'frame'); cyl(W(-.75, .03), W(.35, .03), .03, 'frame'); cyl(W(-.62, .03), W(-.62, .22), .03, 'frame'); cyl(W(-.72, .27, -.22), W(-.72, .27, .22), .045, 'pad'); box(W(-.60, .07), (.5, .26, .03), 'black', rot=(math.radians(0), 0, 0))
    if st == 'mat': box(W(0, .006), (.75, 2.1, .012), 'matb', bev=.004)
    if st == 'wall': box(W(-.20, 1.3), (2.6, .1, 2.6), 'wall', bev=0)
    if st == 'door': J0 = R.apply(solve(R, id, .5)); y = J0['wR'].y - .035 - .05; [box((g * .56, y, 1.05), (.18, .10, 2.1), 'wood', bev=.006) for g in (-1, 1)]; box((0, y, 2.14), (1.30, .10, .1), 'wood', bev=.006)
    if st == 'band': b = Rope(.008, 'band'); dyn.append(lambda J, p: b(J['gL'], J['gR']))
    return dyn
def paint(body, ids, H=1.748):
    """вес подсветки по форме мышцы в исходной позе; квадрицепс, икры и руки берём по костям"""
    import numpy as np
    me = body.data; n = len(me.vertices); P = np.zeros(n * 3); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); N = np.zeros(n * 3); me.vertices.foreach_get('normal', N); N = N.reshape(-1, 3); w = np.zeros(n)
    vg = {g.index: g.name for g in body.vertex_groups}; bw = {}
    for v in me.vertices:
        for g in v.groups: bw.setdefault(vg[g.group].split('.')[0], np.zeros(n))[v.index] += g.weight
    B = lambda *a: np.clip(sum(bw.get(k, np.zeros(n)) for k in a), 0, 1); sm = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 1
    for m in ids:
        for c in MUS3.get(m, []):
            q = ((np.abs(P[:, 0]) - c[0]) / c[3]) ** 2 + ((-P[:, 1] - c[1]) / c[4]) ** 2 + ((P[:, 2] / H - c[2]) / c[5]) ** 2; w = np.maximum(w, np.clip(1.6 - 1.6 * np.sqrt(q), 0, 1))
        z = P[:, 2] / H
        arm = B('upperarm01', 'upperarm02'); thigh = B('upperleg01', 'upperleg02') * sm(z, .27, .32) * sm(-z, -.50, -.46); calf = B('lowerleg01', 'lowerleg02') * sm(z, .13, .19) * sm(-z, -.27, -.24)
        if m == 'biceps': w = np.maximum(w, arm * sm(-N[:, 1] - N[:, 2] * .2, .1, .6) * sm(-z, -.79, -.76))
        if m == 'triceps': w = np.maximum(w, arm * sm(N[:, 1], .1, .6) * sm(-z, -.79, -.76))
        if m == 'forearm': w = np.maximum(w, B('lowerarm01', 'lowerarm02') * sm(z, .61, .66))
        if m == 'quads': w = np.maximum(w, thigh * sm(-N[:, 1], -.1, .4))
        if m == 'hams': w = np.maximum(w, thigh * sm(N[:, 1], .0, .5))
        if m == 'calves': w = np.maximum(w, calf * sm(N[:, 1], -.2, .4))
    return w
def tint(ob, w, k):
    a = ob.data.color_attributes.new('mus', 'FLOAT_COLOR', 'POINT'); [setattr(a.data[i], 'color', (x, x, x, 1)) for i, x in enumerate(w)]
    m = ob.data.materials[0]; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; at = N.new('ShaderNodeAttribute'); at.attribute_name = 'mus'; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = k; L.new(at.outputs['Fac'], mu.inputs[0]); L.new(mu.outputs[0], mx.inputs['Factor'])
    s = b.inputs['Base Color']
    if s.links: L.new(s.links[0].from_socket, mx.inputs['A'])
    else: mx.inputs['A'].default_value = s.default_value
    mx.inputs['B'].default_value = (.85, .06, .03, 1); L.new(mx.outputs['Result'], s)
def scene(id, res, samples):
    bpy.ops.wm.read_factory_settings(use_empty=True); ro, parts = build(); mats(); R = Rig(ro); s = S[id]; body = parts['body'][0]; w = paint(body, EXJ[id]['m']); tint(body, w, .62)
    sh, ids = parts['shorts']; tint(sh, paint(sh, [m for m in EXJ[id]['m'] if m in ('glutes', 'quads', 'hams')]), .45)
    bpy.context.scene['az'] = -math.radians(s['cam']) * -1; dyn = setup(id, R); c = studio((res, res), samples)
    # камера по габаритам двух крайних поз
    import numpy as np
    az = math.radians(s['cam']); d = V((-math.sin(az), -math.cos(az), s.get('el', .17))).normalized(); P = []
    for t in (0, .5, 1):
        J = R.apply(solve(R, id, t)); P += [J[k] for k in ('kL', 'kR', 'eL', 'eR', 'gL', 'gR', 'fL', 'fR', 'hd')] + [J['hd'] + V((0, 0, .13)), J['hd'] - V((0, 0, .1)), J['fL'] - V((0, .15, .08)), J['fR'] - V((0, .15, .08))]
    if s.get('eq') in ('bb', 'squat') or id == 'hipthrust':
        for t in (0, 1): p = solve(R, id, t); J = R.apply(p); b = p.get('bar') or V((0, *((J['gL'] + J['gR']) / 2).yz)); P += [b + V((g * .95, 0, h)) for g in (-1, 1) for h in (-.2, .2)]
    if s.get('flat'): P += [J['g' + S_] + (J['g' + S_] - J['w' + S_]) * 1.3 for t in (0, 1) for J in [R.apply(solve(R, id, t))] for S_ in 'LR']
    if id == 'ohtri': P += [R.apply(solve(R, id, 1))['gL'] + V((0, 0, .22))]
    if id == 'legpress': P += [((lambda J: (J['fL'] + J['fR']) / 2)(R.apply(solve(R, id, t)))) + V((g * .5, 0, .35)) for t in (0, 1) for g in (-1, 1)]
    if s.get('eq') == 'db': P += [R.apply(solve(R, id, t))['g' + S_] + V((g * .14, 0, .06)) for t in (0, 1) for S_, g in (('L', 1), ('R', -1))]
    if s.get('zoom'): P = [J['hd'] + V((0, 0, .3)), J['hd'] - V((0, 0, .35)), solve(R, id, 0)['hip'], J['hd'] + V((0, .15 if J['hd'].y > 0 else -.15, 0))]
    r = d.cross(V((0, 0, 1))).normalized() * -1; u = r.cross(-d).normalized() * 1; u = u if u.z > 0 else -u; X = [p.dot(r) for p in P]; Y = [p.dot(u) for p in P]; ctr = V((0, 0, 0)); 
    if s.get('close'): P = [J['hd']]; X = [P[0].dot(r) - .2, P[0].dot(r) + .2]; Y = [P[0].dot(u) - .42, P[0].dot(u) + .22]
    size = max(max(X) - min(X), max(Y) - min(Y)) + (.28 if not s.get('close') else .1); mid = r * (max(X) + min(X)) / 2 + u * (max(Y) + min(Y)) / 2 + d * (sum(p.dot(d) for p in P) / len(P))
    c.data.lens = 70; dist = size * 70 / 36 + .25; c.location = mid + d * dist; c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    def at(t): p = solve(R, id, t); J = R.apply(p); [f(J, p) for f in dyn]; bpy.context.view_layer.update(); return J
    return at
if __name__ == '__main__':
    mode, out, res, sm, n = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]); os.makedirs(out, exist_ok=True)
    for id in sys.argv[6:]:
        t0 = time.time()
        try:
            at = scene(id, res, sm)
            for i in range(n):
                f = f'{out}/{id}_{i:02d}.png'
                if mode == 'frames' and os.path.exists(f): continue
                at(i / max(1, n - 1)); render(f)
            print('OK', id, round(time.time() - t0, 1), flush=True)
        except Exception as e: import traceback; traceback.print_exc(); print('ERR', id, e, flush=True)
