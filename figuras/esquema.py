"""Generate the README artwork: a labelled schematic and a flow animation.

Run with the project's environment:

    python figuras/esquema.py

Outputs figuras/esquema_hp.png and figuras/hagen_poiseuille.gif.
"""

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.patches import Circle, Rectangle
from matplotlib.animation import FuncAnimation, PillowWriter

# ---------------------------------------------------------------- parameters
a = 5.0          # radius, drawing units (mm)
L = 100.0        # length, drawing units (mm)
vmax = 0.125     # m/s, only used for the labels

TEAL = "#12707f"
INK = "#22313a"
FLUID = "#e8f3f6"
WALL = "#b6c4ca"
ACC = "#c96a1e"
GREY = "#5d6b72"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.linewidth": 0.8,
})


def draw_tube(ax):
    ax.add_patch(Rectangle((0, -a), L, 2 * a, facecolor=FLUID,
                           edgecolor="none", zorder=0))
    ax.add_patch(Rectangle((0, a), L, 1.1, facecolor=WALL,
                           edgecolor="none", zorder=1))
    ax.add_patch(Rectangle((0, -a - 1.1), L, 1.1, facecolor=WALL,
                           edgecolor="none", zorder=1))
    ax.plot([0, L], [a, a], color=INK, lw=2.0, solid_capstyle="round", zorder=3)
    ax.plot([0, L], [-a, -a], color=INK, lw=2.0, solid_capstyle="round", zorder=3)


# ------------------------------------------------------------------ schematic
fig = plt.figure(figsize=(13.0, 3.2))
ax = fig.add_axes([0.012, 0.17, 0.755, 0.615])

draw_tube(ax)

x0, scale = 54.0, 25.0
rr = np.linspace(-a, a, 400)
ax.plot(x0 + scale * (1 - (rr / a) ** 2), rr, color=TEAL, lw=1.8, zorder=4)

for r in np.linspace(-a + 0.25, a - 0.25, 19):
    length = scale * (1 - (r / a) ** 2)
    ax.annotate("", xy=(x0 + length, r), xytext=(x0, r),
                arrowprops=dict(arrowstyle="-|>", color=TEAL, lw=0.9,
                                mutation_scale=6, shrinkA=0, shrinkB=0),
                zorder=3)

ax.plot([0, L], [0, 0], color="#8d9aa0", lw=0.8, ls=(0, (5, 4)), zorder=2)

# radial coordinate
ax.annotate("", xy=(30, 3.4), xytext=(30, 0.25),
            arrowprops=dict(arrowstyle="-|>", color=GREY, lw=0.9, mutation_scale=8))
ax.text(30.9, 1.9, "$r$", color=GREY, fontsize=11, va="center")

# radius bracket
ax.annotate("", xy=(7, a), xytext=(7, 0),
            arrowprops=dict(arrowstyle="<->", color=INK, lw=1.0, mutation_scale=8))
ax.text(8.3, a / 2, "$a$", color=INK, fontsize=12, va="center")

# length dimension
ax.annotate("", xy=(0, -9.3), xytext=(L, -9.3),
            arrowprops=dict(arrowstyle="<->", color=INK, lw=1.0, mutation_scale=8))
ax.text(L / 2, -10.6, "$L$", color=INK, fontsize=12, ha="center", va="top")
for xx in (0, L):
    ax.plot([xx, xx], [-a - 1.1, -9.7], color="#9aa7ac", lw=0.8, ls=":", zorder=1)

# pressures
ax.text(-3.0, 0.6, "$p_1$", color=INK, fontsize=12, ha="right", va="center")
ax.text(L + 3.0, 0.6, "$p_2$", color=INK, fontsize=12, ha="left", va="center")

# pressure-gradient arrow
ax.annotate("", xy=(92, 8.0), xytext=(60, 8.0),
            arrowprops=dict(arrowstyle="-|>", color=ACC, lw=1.3,
                            mutation_scale=12, shrinkA=0, shrinkB=0))
ax.text(76, 8.8, r"$G=\dfrac{p_1-p_2}{L}$", color=ACC, fontsize=12,
        ha="center", va="bottom")

# formula
ax.text(2, 12.4, r"$v(r)=\dfrac{G}{4\eta}\,(a^2-r^2)$", color=INK, fontsize=13,
        ha="left", va="top",
        bbox=dict(boxstyle="round,pad=0.4", facecolor="white",
                  edgecolor="#c8d4d9", linewidth=0.7))

# v_max marker
ax.annotate("$v_{\\max}$", xy=(x0 + scale, 0.4), xytext=(x0 + scale + 2.5, 2.6),
            color=TEAL, fontsize=11,
            arrowprops=dict(arrowstyle="-", color=TEAL, lw=0.7,
                            shrinkA=0, shrinkB=2))

# small notes
ax.annotate("", xy=(L - 2, -a - 3.0), xytext=(L - 14, -a - 3.0),
            arrowprops=dict(arrowstyle="-|>", color=GREY, lw=0.9, mutation_scale=9))
ax.text(L - 15.5, -a - 3.0, "flow", color=GREY, fontsize=9, va="center",
        ha="right", style="italic")
ax.text(12.0, 3.85, "no slip at the wall: $v=0$", color=GREY, fontsize=8.5,
        va="center")

ax.set_xlim(-14, 116)
ax.set_ylim(-12.6, 13.4)
ax.set_aspect("equal")
ax.axis("off")

# ---------------------------------------------------------- cross-section map
ax2 = fig.add_axes([0.805, 0.23, 0.17, 0.66])
n = 400
xg = np.linspace(-1, 1, n)
X, Y = np.meshgrid(xg, xg)
R = np.hypot(X, Y)
V = np.ma.masked_where(R > 1, np.clip(1 - R ** 2, 0, 1))

im = ax2.imshow(V, extent=[-1, 1, -1, 1], origin="lower",
                cmap="YlGnBu", vmin=0, vmax=1, interpolation="bilinear")
ax2.add_patch(Circle((0, 0), 1, fill=False, edgecolor=INK, lw=1.6))
ax2.plot(0, 0, "o", color=ACC, ms=4, mec="white", mew=0.8, zorder=5)
ax2.annotate("$v_{\\max}$", xy=(0.04, 0.06), xytext=(0.10, 0.30), color="white",
             fontsize=9, arrowprops=dict(arrowstyle="-", color="white", lw=0.7))
ax2.annotate("$v=0$", xy=(-0.70, 0.70), xytext=(-1.15, 1.15), color=INK,
             fontsize=9, ha="center",
             arrowprops=dict(arrowstyle="-|>", color=INK, lw=0.7, mutation_scale=7))
ax2.set_xlim(-1.3, 1.3)
ax2.set_ylim(-1.3, 1.35)
ax2.set_aspect("equal")
ax2.axis("off")

cax = fig.add_axes([0.805, 0.145, 0.17, 0.020])
cb = fig.colorbar(im, cax=cax, orientation="horizontal")
cb.set_label("$v(r)/v_{\\max}$", fontsize=9, labelpad=2)
cb.ax.tick_params(labelsize=8)
cb.outline.set_linewidth(0.5)

fig.savefig("figuras/esquema_hp.png", dpi=200, facecolor="white")
plt.close(fig)

# ------------------------------------------------------------------ animation
N = 240
rng = np.random.default_rng(7)
rad = a * np.sqrt(rng.random(N)) * rng.choice([-1, 1], N)
pos = rng.random(N) * L
vel = vmax * (1 - (rad / a) ** 2)
dt = 0.030 * L / vmax
trail = 0.10

fig, ax = plt.subplots(figsize=(10, 1.85))
draw_tube(ax)
ax.axhline(0, color="#8d9aa0", lw=0.8, ls=(0, (5, 4)), zorder=2)

segments = np.zeros((N, 2, 2))
segments[:, 0, 0] = pos
segments[:, 0, 1] = rad
segments[:, 1, 0] = pos - 0.09 * L * vel / vmax
segments[:, 1, 1] = rad
lc = LineCollection(segments, colors=TEAL, linewidths=1.6, alpha=0.55, zorder=4)
ax.add_collection(lc)
dots, = ax.plot(pos, rad, "o", ms=2.2, color=TEAL, zorder=5)

ax.text(1, a + 1.8, "no slip at the wall: $v=0$", color=GREY, fontsize=9)
ax.text(L - 1, a + 1.8, "each particle moves with the local $v(r)$",
        color=GREY, fontsize=9, ha="right")

ax.set_xlim(-2, L + 2)
ax.set_ylim(-a - 4.6, a + 4.6)
ax.set_aspect("equal")
ax.axis("off")
fig.subplots_adjust(left=0.005, right=0.995, top=0.99, bottom=0.01)


def update(frame):
    global pos
    pos = (pos + vel * dt) % L
    seg = np.empty((N, 2, 2))
    seg[:, 0, 0] = pos
    seg[:, 0, 1] = rad
    seg[:, 1, 0] = pos - 0.09 * L * vel / vmax
    seg[:, 1, 1] = rad
    lc.set_segments(seg)
    dots.set_data(pos, rad)
    return lc, dots


anim = FuncAnimation(fig, update, frames=72, interval=1000 / 12, blit=False)
anim.save("figuras/hagen_poiseuille.gif", writer=PillowWriter(fps=12), dpi=100,
          savefig_kwargs={"bbox_inches": "tight", "pad_inches": 0.06})
plt.close(fig)

print("ok")
