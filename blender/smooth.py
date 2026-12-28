"""Плавность и хват по всем 20 кадрам: рывки, промахи кисти мимо снаряда, локоть и колено не выгибаются назад."""
from check import *
bpy.ops.wm.read_factory_settings(use_empty=True); ro, _ = build(); mats(); R = Rig(ro); bad = 0
for id in sys.argv[1:] or EXJ:
    L = []
    for i in range(20): p, J, m = measure(R, id, i / 19); L.append((J, m))
    K = ['eL', 'eR', 'gL', 'gR', 'kL', 'kR', 'fL', 'fR', 'hd']; st = {k: [(L[i + 1][0][k] - L[i][0][k]).length for i in range(19)] for k in K}
    j = max((max(v) / (sum(v) / 19 + .004), k, max(v)) for k, v in st.items()); miss = max(m['мимо'] for _, m in L); low = min(min(J['gL'].z, J['gR'].z, J['fL'].z, J['fR'].z) for J, _ in L); w = max(m['кист'] for _, m in L)
    f = j[0] > 2.7 or miss > 2 or low < 0; bad += f; print('ПЛОХО' if f else 'ок   ', id, 'рывок x%.1f %s %.0f мм' % (j[0], j[1], j[2] * 1000), 'мимо', miss, 'см; низ %.2f' % low, 'сгиб кисти', w)
print('ИТОГО плохих', bad)
