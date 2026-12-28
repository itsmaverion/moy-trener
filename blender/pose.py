"""Поза: прямой расчёт поворотов костей. Мир: вперёд = -Y, вверх = Z, левая рука = +X. Все длины в метрах."""
import math
from mathutils import Vector as V, Matrix as M, Quaternion as Q
def frame(d, t):
    """ортонормированный базис: первая ось d, вторая максимально близка к t"""
    d = d.normalized(); t = (t - d * t.dot(d)); t = t.normalized() if t.length > 1e-5 else d.orthogonal().normalized(); return M((d, t, d.cross(t))).transposed()
def ik(a, b, l1, l2, pole):
    v = b - a; d = min(max(v.length, abs(l1 - l2) + .01), l1 + l2 - .002); u = v.normalized(); p = pole - a; n = p - u * p.dot(u); n = n.normalized() if n.length > 1e-4 else u.orthogonal().normalized()
    x = (l1 * l1 - l2 * l2 + d * d) / (2 * d); return a + u * x + n * math.sqrt(max(0, l1 * l1 - x * x)), a + u * d
class Rig:
    def __init__(s, ob):
        s.ob = ob; s.B = ob.data.bones; s.rest = {b.name: b.matrix_local.copy() for b in s.B}; s.order = []; 
        def w(b): s.order.append(b.name); [w(c) for c in b.children]
        [w(b) for b in s.B if not b.parent]
        for p in ob.pose.bones: p.rotation_mode = 'QUATERNION'
        s.h = {n: s.B[n].head_local.copy() for n in s.rest}; H = s.h
        s.lth = (H['lowerleg01.L'] - H['upperleg01.L']).length; s.lsh = (H['foot.L'] - H['lowerleg01.L']).length
        s.lup = (H['lowerarm01.L'] - H['upperarm01.L']).length; s.lfo = (H['wrist.L'] - H['lowerarm01.L']).length
        s.hip = (H['upperleg01.L'] + H['upperleg01.R']) / 2; s.sh = (H['upperarm01.L'] + H['upperarm01.R']) / 2
        s.U = (s.lth + s.lsh) / 88; s.K = (s.lup + s.lfo) / 62
        s.KH = (s.lup + s.lfo + .088) / 62; s.hand = {}
        for S in 'LR':
            i, p, m = H['finger2-1.' + S], H['finger5-1.' + S], (H['finger3-1.' + S] + H['finger4-1.' + S]) / 2; d = (m - H['wrist.' + S]).normalized(); th = i - p; th = (th - d * th.dot(d)).normalized()
            pn = d.cross(th); tip = s.B['finger3-3.' + S].tail_local - m; pn = pn if pn.dot(tip) > 0 else -pn   # к ладони: туда загибаются пальцы
            s.hand[S] = (d, th, pn, (m - H['wrist.' + S]).length)
    def head(s, D, n): return D @ s.h[n]
    def apply(s, p, ins=False):
        """p: hip, tilt, neck, foot{S}, knee{S}, ftrot{S}, hand{S}, elbow{S}, thumb{S}, flat{S}, curl"""
        import bpy
        R0 = p['rot']; T = M.Translation(p['hip']) @ R0.to_4x4() @ M.Translation(-s.hip); D = {}; J = {}
        def rotabout(par, n, R): h = par @ s.h[n]; return M.Translation(h) @ R.to_4x4() @ M.Translation(-s.h[n])
        ov = {}
        # ноги
        for S in 'LR':
            H = T @ s.h['upperleg01.' + S]; kn, an = ik(H, p['foot'][S], s.lth, s.lsh, p['knee'][S]); J['k' + S], J['f' + S] = kn, an
            for n, a, b, ra, rb in (('upperleg01.', H, kn, s.h['upperleg01.' + S], s.h['lowerleg01.' + S]), ('lowerleg01.', kn, an, s.h['lowerleg01.' + S], s.h['foot.' + S])):
                side = (kn - H).cross(an - kn); fw = R0 @ V((1, 0, 0)); 
                if (kn - H).normalized().cross((an - kn).normalized()).length < .12: side = None
                ax = side.normalized() if side else fw; ax = ax if ax.dot(p.get('kax', {}).get(S, fw)) > 0 else -ax
                ov[n + S] = frame(b - a, ax) @ frame(rb - ra, V((1, 0, 0))).transposed()
            fr = p['ftrot'][S]; ov['foot.' + S] = fr if fr is not None else ov['lowerleg01.' + S]
        # таз частично следует за бёдрами, шея
        pr = p.get('prot', 0); ov.update(neck01=(0, p.get('neck', 0) / 4 + pr * .6), neck02=(0, p.get('neck', 0) / 4 + pr * .4), neck03=(0, p.get('neck', 0) / 4 - pr * .4), head=(0, p.get('neck', 0) / 4 - pr * .6))
        out = {}
        # плечи и руки
        chest = T
        for S, sg in (('L', 1), ('R', -1)):
            Hs = chest @ s.h['upperarm01.' + S]; g = p['hand'][S]; v = R0.transposed() @ (g - Hs); el = math.degrees(math.atan2(v.z, math.hypot(v.x, v.y))); fk = p.get('fk', {}).get(S); el = math.degrees(math.asin(max(-1, min(1, (R0.transposed() @ fk[0].normalized()).z)))) if fk else el; lift = max(0, min(28, (el + 5) * .33)) + p.get('shrug', 0)
            rc = R0 @ M.Rotation(-math.radians(lift) * sg, 3, 'Y') @ M.Rotation(math.radians(p.get('retract', 0)) * sg, 3, 'Z'); cl = rotabout(chest, 'clavicle.' + S, rc); ov['clavicle.' + S] = rc
            Hs = cl @ s.h['upperarm01.' + S]; d0, t0, n0, hl = s.hand[S]; th = p['thumb'][S]; fl = p['flat'].get(S); wr = g
            pal = p.get('pal', {}).get(S)
            for it in range(24):
                e, w = (Hs + fk[0].normalized() * s.lup, Hs + fk[0].normalized() * s.lup + fk[1].normalized() * s.lfo) if fk else ik(Hs, wr, s.lup, s.lfo, p['elbow'][S]); d = fl if fl is not None else (w - e).normalized()
                grip = fl is None and p.get('grip', 1); HR = (frame(th, d) @ frame(t0, d0).transposed()) if grip else (frame(d, th) @ frame(d0, t0).transposed()); HR = frame(pal[0], pal[1]) @ frame(d0, n0).transposed() if pal else HR; pn = HR @ n0; wr = wr.lerp(g - (HR @ d0) * (hl * .95) - pn * (.032 if fl is None else .02), 1 if it < 2 else .5)
            J['e' + S], J['w' + S], J['g' + S], J['s' + S] = e, w, w + (HR @ d0) * (hl * .95) + pn * (.032 if fl is None else .02), Hs
            ru, rf = s.h['upperarm01.' + S], s.h['lowerarm01.' + S]; rw = s.h['wrist.' + S]
            hin = (e - Hs).cross(w - e); rh = (rf - ru).cross(rw - rf)
            if hin.length < .004: hin = R0 @ (rh if 1 else rh)
            UA = frame(e - Hs, hin) @ frame(rf - ru, rh).transposed(); FA = frame(w - e, hin) @ frame(rw - rf, rh).transposed()
            J['miss' + S] = 0 if fk else (J['g' + S] - g).length; J['pn' + S], J['ax' + S], J['wa' + S] = pn, (HR @ t0).normalized(), math.degrees((HR @ d0).angle(w - e)) ; J['tw' + S] = 0
            q = (HR @ FA.transposed()).to_quaternion(); ax = (w - e).normalized(); tw = 2 * math.atan2(V((q.x, q.y, q.z)).dot(ax), q.w); tw = (tw + math.pi) % (2 * math.pi) - math.pi
            J['tw' + S] = math.degrees(tw); ov['upperarm01.' + S] = UA; ov['lowerarm01.' + S] = M.Rotation(tw * .3, 3, ax) @ FA; ov['lowerarm02.' + S] = M.Rotation(tw * .72, 3, ax) @ FA; ov['wrist.' + S] = HR
            c = .3 if pal else p.get('curl', 1) if fl is None else .08; ax0 = t0  # ось сгиба пальцев = ось большого пальца
            sgn = 1 if (M.Rotation(.5, 3, t0) @ d0).dot(n0) > 0 else -1
            for f in '2345':
                for k, a in ((1, 62), (2, 88), (3, 52)): ov[f'finger{f}-{k}.{S}'] = ('ax', t0 * sgn, math.radians(a * c))
            for k, a in ((1, 14), (2, 34), (3, 40)): ov[f'finger1-{k}.{S}'] = ('ax', (d0 * .9 + n0 * .1) * (1 if (M.Rotation(.5, 3, d0) @ t0).dot(n0) > 0 else -1), math.radians(a * c))
        for n in s.order:
            b = s.B[n]; par = D[b.parent.name] if b.parent else T
            o = ov.get(n)
            if o is None: D[n] = par
            elif isinstance(o, tuple) and o[0] == 'ax': r = par.to_3x3() @ M.Rotation(o[2], 3, o[1]); D[n] = rotabout(par, n, r)
            elif isinstance(o, tuple): D[n] = rotabout(par, n, par.to_3x3() @ M.Rotation(math.radians(o[1]), 3, 'X'))
            else: D[n] = rotabout(par, n, o)
            pb = s.ob.pose.bones[n]; bm = s.rest[n].inverted() @ (par.inverted() if b.parent else M.Identity(4)) @ D[n] @ s.rest[n]; pb.location = bm.to_translation(); pb.rotation_quaternion = bm.to_quaternion()
        J['D'] = D; J['chest'] = D['spine01']; J['hd'] = D['head'] @ ((s.B['head'].head_local + s.B['head'].tail_local) / 2); bpy.context.view_layer.update(); return J
