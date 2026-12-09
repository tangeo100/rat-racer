import sys, glob, os
import numpy as np, trimesh
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
out = sys.argv[1]
cols = {"plate": "#59595f", "shell": "#c19a7e", "nape_pad": "#e04b4b", "nape_tower": "#6670cc",
        "refill_lid": "#d9b98f", "head": "#d6ae90", "tray": "#e6cc33", "tray_poured_pose": "#f2a93b", "hopper": "#e6cc33", "gate_flap": "#33b34d"}
meshes = {}
for f in glob.glob(f"{out}/*.stl"):
    n = os.path.basename(f)[:-4]
    meshes[n] = trimesh.load(f)
def draw(ax, names, elev, azim, alpha=1.0, light=(0.4, -0.5, 0.8)):
    L = np.array(light) / np.linalg.norm(light)
    polys, cs = [], []
    for n in names:
        m = meshes[n]; base = matplotlib.colors.to_rgb(cols.get(n, "#3da65a"))
        tri = m.triangles; nrm = m.face_normals
        sh = 0.45 + 0.55 * np.clip(nrm @ L, 0, 1)
        for t, s in zip(tri, sh):
            polys.append(t); cs.append((*(np.array(base) * s), alpha))
    # painter's sort by depth along view dir
    e, a = np.radians(elev), np.radians(azim)
    v = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
    depth = np.array([(p.mean(0) @ v) for p in polys]); o = np.argsort(depth)
    pc = Poly3DCollection([polys[i] for i in o], facecolors=[cs[i] for i in o], linewidths=0)
    ax.add_collection3d(pc)
    ax.view_init(elev, azim)
    ax.set_xlim(-105, 117); ax.set_ylim(-60, 60); ax.set_zlim(0, 92)
    ax.set_box_aspect((222, 120, 92), zoom=1.25); ax.set_axis_off()
def shot(path, names, views, alpha=1.0, size=(7.5, 5)):
    fig = plt.figure(figsize=(size[0] * len(views), size[1]), dpi=110)
    for i, (el, az) in enumerate(views):
        ax = fig.add_subplot(1, len(views), i + 1, projection="3d")
        draw(ax, names, el, az, alpha)
    plt.tight_layout(pad=0); fig.savefig(path, facecolor="white"); plt.close(fig)
printed = [n for n in meshes if not n.startswith("ref_") and n != "tray_poured_pose"]
refs = [n for n in meshes if n.startswith("ref_")]
shot(f"{out}/preview_exterior.png", printed, [(22, -35), (22, 145)])
shot(f"{out}/preview_side.png", printed, [(0, -90), (89, -90)])
inside = [n for n in printed if n not in ("shell", "refill_lid", "nape_pad", "head")]
shot(f"{out}/preview_inside.png", inside + refs, [(35, -40), (35, 140)])

pour = [n for n in printed if n in ("plate",)] + ["tray_poured_pose"] + [n for n in refs if n in ("ref_servo", "ref_horn", "ref_pi")]
shot(f"{out}/preview_pour.png", pour, [(0, -90), (30, -50)])
