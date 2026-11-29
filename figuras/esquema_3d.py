"""3D version of the tube schematic (matplotlib only).

    python figuras/esquema_3d.py

Outputs figuras/esquema_hp_3d.png.
"""

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
from matplotlib import cm
from PIL import Image, ImageChops

TEAL = "#12707f"
INK = "#22313a"
ACC = "#c96a1e"
GREY = "#5d6b72"

A = 1.0
L = 5.4
K = 1.7

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
cmap = plt.get_cmap("YlGnBu")


def build(ax):
    th = np.linspace(0, 2 * np.pi, 145)

    # ---- transparent shell
    xs = np.linspace(0, L, 8)
    TH, XS = np.meshgrid(th, xs)
    ax.plot_surface(XS, A * np.cos(TH), A * np.sin(TH), color="#d9edf3",
                    alpha=0.16, linewidth=0, shade=False, zorder=1)

    for x in xs:
        ax.plot(np.full_like(th, x), A * np.cos(th), A * np.sin(th),
                color="#9fb3ba", lw=0.7, alpha=0.85, zorder=2)
    for t in np.linspace(0, 2 * np.pi, 8, endpoint=False):
        ax.plot([0, L], [A * np.cos(t)] * 2, [A * np.sin(t)] * 2,
                color="#9fb3ba", lw=0.6, alpha=0.55, zorder=2)

    # ---- outlet rim
    ax.plot(np.full_like(th, L), A * np.cos(th), A * np.sin(th),
            color=INK, lw=1.3, zorder=6)

    # ---- velocity profile: r -> x = L + K (1 - r^2)
    r = np.linspace(0, A, 120)
    T, R = np.meshgrid(np.linspace(0, 2 * np.pi, 200), r)
    X = L + K * (1 - (R / A) ** 2)
    Y = R * np.cos(T)
    Z = R * np.sin(T)
    S = 1 - (R / A) ** 2
    ax.plot_surface(X, Y, Z, facecolors=cmap(0.10 + 0.85 * S), rstride=1,
                    cstride=1, linewidth=0, antialiased=True, shade=False,
                    zorder=5)

    # rings on the surface
    for rr in (0.35, 0.6, 0.82):
        ax.plot(np.full_like(th, L + K * (1 - rr ** 2)), rr * np.cos(th),
                rr * np.sin(th), color="#0b4f5c", lw=0.5, alpha=0.45, zorder=6)

    # profile curve on the top generator
    rr = np.linspace(0, A, 240)
    ax.plot(L + K * (1 - rr ** 2), np.zeros_like(rr), rr, color="#0b4f5c",
            lw=1.7, zorder=7)

    # ---- streamlines
    for (y0, z0) in ((0, 0), (0.45, 0.45), (-0.45, 0.45), (0.45, -0.45),
                     (-0.45, -0.45), (0.8, 0.0)):
        s = 1 - (y0 ** 2 + z0 ** 2) / A ** 2
        xl = np.linspace(0, L, 60)
        ax.plot(xl, np.full_like(xl, y0), np.full_like(xl, z0),
                color=cmap(0.10 + 0.85 * s), lw=1.5 if s > 0.95 else 1.0,
                alpha=0.95, zorder=3)

    # ---- axis, radius
    ax.plot([0, L + K], [0, 0], [0, 0], color="#8d9aa0", lw=0.8,
            ls=(0, (5, 4)), zorder=3)
    ax.plot([0, 0], [0, 0], [0, A], color=INK, lw=0.9, zorder=4)
    ax.plot([0], [0], [A], marker="^", ms=4, color=INK, zorder=4)
    ax.text(-0.1, 0, A * 0.5, "$a$", color=INK, fontsize=12, ha="right",
            va="center")

    # ---- length dimension
    zd = -A - 0.45
    ax.plot([0, L], [0, 0], [zd, zd], color=GREY, lw=0.8, zorder=3)
    ax.plot([0], [0], [zd], marker="<", ms=4, color=GREY, zorder=3)
    ax.plot([L], [0], [zd], marker=">", ms=4, color=GREY, zorder=3)
    for xx in (0, L):
        ax.plot([xx, xx], [0, 0], [-A, zd - 0.05], color="#9aa7ac", lw=0.7,
                ls=":", zorder=2)
    ax.text(L / 2, 0, zd - 0.08, "$L$", color=INK, fontsize=12,
            ha="center", va="top")

    # ---- pressures and gradient
    ax.text(-0.55, 0, A + 0.3, "$p_1$", color=INK, fontsize=12, ha="center")
    ax.text(L + K + 0.45, 0, A + 0.3, "$p_2$", color=INK, fontsize=12,
            ha="center")
    ax.quiver(1.0, 0, A + 0.8, L * 0.42, 0, 0, color=ACC, lw=1.3,
              arrow_length_ratio=0.12)
    ax.text(1.0 + L * 0.21, 0, A + 1.0, r"$G=\dfrac{p_1-p_2}{L}$",
            color=ACC, fontsize=12, ha="center", va="bottom")

    # ---- v_max
    ax.plot([L + K], [0], [0], "o", ms=3.5, color=ACC, zorder=8)
    ax.text(L + K + 0.15, 0, 0.38, "$v_{\\max}$", color=TEAL, fontsize=11,
            va="center")

    ax.set_xlim(-0.9, L + K + 0.9)
    ax.set_ylim(-A - 0.5, A + 0.5)
    ax.set_zlim(-A - 1.1, A + 1.4)
    ax.set_box_aspect((L + K + 1.8, 2 * A + 1.0, 2 * A + 2.5))
    ax.view_init(elev=17, azim=-70)
    ax.set_axis_off()


fig = plt.figure(figsize=(11, 5.4))
ax = fig.add_subplot(111, projection="3d")
build(ax)
ax.set_position([0, 0, 1, 1])
fig.savefig("/tmp/opencode/raw3d.png", dpi=220, facecolor="white")
plt.close(fig)

# crop the white border left by the 3D box
im = Image.open("/tmp/opencode/raw3d.png").convert("RGB")
bg = Image.new("RGB", im.size, "white")
box = ImageChops.difference(im, bg).getbbox()
pad = 24
box = (max(box[0] - pad, 0), max(box[1] - pad, 0),
       min(box[2] + pad, im.width), min(box[3] + pad, im.height))
im.crop(box).save("figuras/esquema_hp_3d.png")
print("ok", im.crop(box).size)
