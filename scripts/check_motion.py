"""Sample direct assembly transforms in a trusted .blend, without saving."""
import argparse
import json
import sys
from pathlib import Path
import bpy

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("file", type=Path)
parser.add_argument("root", help="Exact assembly root name")
parser.add_argument("--frames", type=int, nargs="+", help="Start and sample frames")
args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else None)
bpy.ops.wm.open_mainfile(filepath=str(args.file.resolve(strict=True)), use_scripts=False)
scene = bpy.context.scene
root = scene.objects[args.root]
groups = list(root.children)
frames = args.frames or [scene.frame_start, (scene.frame_start+scene.frame_end)//2, scene.frame_end]
if not groups or len(set(frames)) < 2:
    parser.error("Need direct child groups and at least two distinct frames")

def sample(frame):
    scene.frame_set(frame)
    return {g.name: g.matrix_world.copy() for g in groups}

def delta(a, b):
    return max(abs(x-y) for row, other in zip(a,b) for x,y in zip(row,other))

base = sample(frames[0])
moved = set()
for frame in frames[1:]:
    current = sample(frame)
    moved.update(k for k in base if delta(base[k],current[k]) > 1e-6)
end = sample(frames[0])
drift = max(delta(base[k],end[k]) for k in base)
print(json.dumps(dict(frames=frames+[frames[0]], groups=len(groups), moved=len(moved),
                      stationary=sorted(set(base)-moved), max_matrix_delta=drift)))
if not moved or drift > 1e-6:
    sys.exit("No motion sampled or return transform differs")
