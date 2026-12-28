"""Замер техники: углы суставов, хват, ось снаряда. python check.py [id...]"""
from run import *
def ang(a, b, c): return round(math.degrees((a - b).angle(c - b)))
def nm(v): return '(%+.2f вл %+.2f вп %+.2f вв)' % (v.x, -v.y, v.z)
def measure(R, id, t):
    p = solve(R, id, t); J = R.apply(p); return p, J, dict(лок=ang(J['sR'], J['eR'], J['wR']), отв=round(math.degrees((J['eR'] - J['sR']).angle(p['rot'] @ V((0, 0, -1))))), пре=round(math.degrees((J['wR'] - J['eR']).angle(V((0, 0, 1))))), кист=round(J['waR']), скр=round(J['twR']), мимо=round(100 * max(J['missL'], J['missR'])), кол=ang(p['hip'] + p['rot'] @ (R.h['upperleg01.R'] - R.hip), J['kR'], J['fR']), корп=round(math.degrees((p['rot'] @ V((0, 0, 1))).angle(V((0, 0, 1))))))
if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); ro, _ = build(); mats(); R = Rig(ro)
    for id in sys.argv[1:] or EXJ:
        for t in (0, .5, 1): p, J, m = measure(R, id, t); print(f'{id:9}{t:3}', ' '.join(f'{k}{v:4}' for k, v in m.items()), 'ось', nm(J['axR']), 'ладонь', nm(J['pnR']), 'кисть', nm(J['gR']), 'лок', nm(J['eR']), 'плечо', nm(J['sR']))
