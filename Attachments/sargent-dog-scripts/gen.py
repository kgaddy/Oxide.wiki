# Helpers to write Oxide JSON commands. Coordinates are given in PHOTO pixels
# (650×665) and scaled to the 1000×1024 painting.
import json, sys
K = 1000 / 650
out = []
def cmd(_command, **args):
    args = {k: v for k, v in args.items() if v is not None}
    out.append(json.dumps({"command": _command, **args}))
def pts(*ps, p=None):
    res = []
    for q in ps:
        if len(q) == 3: res.append([round(q[0]*K,1), round(q[1]*K,1), q[2]])
        else: res.append([round(q[0]*K,1), round(q[1]*K,1)] + ([p] if p is not None else []))
    return res
def stroke(*ps, p=None, smooth=True, color=None, size=None, target=None):
    if color: cmd("set_color", hex=color)
    if size: cmd("set_brush", size=size)
    cmd("stroke", points=pts(*ps, p=p) if target is None else [list(q) for q in ps], smooth=smooth if len(ps) > 2 else None, target=target)
def emit(path):
    open(path, "w").write("\n".join(out) + "\n")
