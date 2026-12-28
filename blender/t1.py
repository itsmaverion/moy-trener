import sys, os; sys.path.insert(0, os.path.dirname(__file__)); import bpy, time
bpy.ops.wm.read_factory_settings(use_empty=True)
from human import *
t = time.time(); r, p = build(); print('build', time.time() - t); print(sorted((o.name, len(o.data.vertices)) for o, _ in p.values()))
print('рост', max(v.co.z for v in p['body'][0].data.vertices)); studio(samples=24); t = time.time(); render(B + '/o1.png'); print('render', time.time() - t)
