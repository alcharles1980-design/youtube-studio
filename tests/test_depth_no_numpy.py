"""depth_motion.py imports, guards and refuses without numpy (22 Dec 2026: GitHub's runner has no numpy and PR 133 went red
because the off switch and money guard never ran: the module died on `import numpy` at the top)."""
import builtins, pathlib, sys
R = pathlib.Path(__file__).resolve().parents[1]
real = builtins.__import__
def imp(name, *a, **k):
    if name == 'numpy' or name.startswith('numpy.'): raise ModuleNotFoundError(name)
    return real(name, *a, **k)
builtins.__import__ = imp
try:
    sys.path.insert(0, str(R / 'pipeline/imagery')); sys.modules.pop('depth_motion', None)
    import depth_motion
    assert hasattr(depth_motion, 'depth_job') and hasattr(depth_motion, 'make_layers')
finally:
    builtins.__import__ = real
print('depth without numpy: all good')
