import sys; from human import *
bpy.ops.wm.read_factory_settings(use_empty=True); ro, p = build(); c = studio((420, 640), 12)
yaw = float(sys.argv[1]); c.data.type = 'ORTHO'; c.data.ortho_scale = .95; a = math.radians(yaw); c.location = (math.sin(a) * 4, -math.cos(a) * 4, 1.15); c.rotation_euler = (math.radians(90), 0, a); render(sys.argv[2])
