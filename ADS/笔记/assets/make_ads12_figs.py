#!/usr/bin/env python3
"""Generate the two local-search figures used by the ADS12 note.

Outputs (in the same directory as this script):
  * fig_vertex_cover_star.png -- tie-breaking in vertex-cover local search
  * fig_maxcut_cycle_tight.png -- tight 4-cycle example for the 2-approximation
"""

import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle


OUT_DIR = Path(__file__).resolve().parent


def configure() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 11,
            "axes.linewidth": 0.0,
            "figure.facecolor": "white",
            "savefig.facecolor": "white",
        }
    )


def draw_star(ax, selected, title, subtitle, color):
    """Draw a 6-leaf star; selected is a subset of {'c', 'l1', ..., 'l6'}."""
    center = (0.0, 0.0)
    leaves = [
        (
            1.6 * math.cos(math.radians(60 * i)),
            1.6 * math.sin(math.radians(60 * i)),
        )
        for i in range(6)
    ]

    for p in leaves:
        ax.plot([center[0], p[0]], [center[1], p[1]], color="#666666", lw=1.5, zorder=1)

    c_selected = "c" in selected
    ax.add_patch(
        Circle(
            center,
            0.18,
            facecolor=color if c_selected else "white",
            edgecolor=color,
            linewidth=2.0,
            zorder=3,
        )
    )
    ax.text(
        center[0],
        center[1],
        "c",
        ha="center",
        va="center",
        color="white" if c_selected else color,
        fontsize=12,
        fontweight="bold",
        zorder=4,
    )

    for i, p in enumerate(leaves):
        key = f"l{i + 1}"
        sel = key in selected
        ax.add_patch(
            Circle(
                p,
                0.18,
                facecolor=color if sel else "white",
                edgecolor=color,
                linewidth=2.0,
                zorder=3,
            )
        )
        ax.text(
            p[0],
            p[1],
            key,
            ha="center",
            va="center",
            color="white" if sel else color,
            fontsize=10,
            fontweight="bold",
            zorder=4,
        )

    ax.set_xlim(-2.1, 2.1)
    ax.set_ylim(-2.15, 2.1)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=12.5, fontweight="bold", pad=10)
    ax.text(0.0, -1.98, subtitle, ha="center", va="top", fontsize=10.5, color="#333333")


def make_vertex_cover() -> None:
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 5.0))
    draw_star(
        axes[0],
        {f"l{i}" for i in range(1, 7)},
        "bad local optimum (delete c first)",
        "S = all leaves, cost = 6; no leaf can be deleted",
        "#d95f02",
    )
    draw_star(
        axes[1],
        {"c"},
        "global optimum",
        "S = {c}, cost = 1",
        "#1b6ca8",
    )
    fig.suptitle(
        "Vertex cover on a star graph: local optimum vs. global optimum",
        fontsize=14,
        fontweight="bold",
    )
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    out = OUT_DIR / "fig_vertex_cover_star.png"
    fig.savefig(out, dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(out)


def make_maxcut() -> None:
    fig, ax = plt.subplots(figsize=(6.8, 5.6))
    pos = {
        1: (0.0, 1.0),
        2: (1.0, 1.0),
        3: (1.0, 0.0),
        4: (0.0, 0.0),
    }
    a_nodes = {1, 2}
    b_nodes = {3, 4}

    # Cut line between the two sides.
    ax.plot([-0.25, 1.25], [0.5, 0.5], ls=(0, (5, 4)), color="#888888", lw=1.5, zorder=0)
    ax.text(1.28, 0.5, "cut", va="center", fontsize=10, color="#666666")

    # Inside edges are dashed grey; crossing edges are solid red.
    for u, v in [(1, 2), (3, 4)]:
        ax.plot(
            [pos[u][0], pos[v][0]],
            [pos[u][1], pos[v][1]],
            color="#999999",
            lw=2.0,
            ls=(0, (4, 3)),
            zorder=1,
        )
    for u, v in [(2, 3), (4, 1)]:
        ax.plot(
            [pos[u][0], pos[v][0]],
            [pos[u][1], pos[v][1]],
            color="#d62728",
            lw=2.8,
            zorder=1,
        )

    for v, p in pos.items():
        color = "#1b6ca8" if v in a_nodes else "#2ca02c"
        ax.add_patch(
            Circle(p, 0.13, facecolor=color, edgecolor="white", linewidth=1.5, zorder=3)
        )
        ax.text(
            p[0],
            p[1],
            str(v),
            ha="center",
            va="center",
            color="white",
            fontsize=12,
            fontweight="bold",
            zorder=4,
        )

    ax.text(0.5, 1.18, "A = {1, 2}", ha="center", fontsize=12, color="#1b6ca8", fontweight="bold")
    ax.text(0.5, -0.22, "B = {3, 4}", ha="center", fontsize=12, color="#2ca02c", fontweight="bold")
    box = dict(facecolor="white", edgecolor="none", pad=1.5)
    ax.text(0.5, 0.56, "cut weight C = 2; OPT = 4", ha="center", va="bottom",
            fontsize=11, color="#333333", bbox=box)
    ax.text(0.5, 0.44, "every single flip has gain 0", ha="center", va="top",
            fontsize=10.5, color="#666666", bbox=box)

    ax.set_xlim(-0.40, 1.42)
    ax.set_ylim(-0.36, 1.36)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("4-cycle: local optimum equals half of OPT", fontsize=13.5, fontweight="bold", pad=12)
    fig.tight_layout()
    out = OUT_DIR / "fig_maxcut_cycle_tight.png"
    fig.savefig(out, dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(out)


def main() -> None:
    configure()
    make_vertex_cover()
    make_maxcut()


if __name__ == "__main__":
    main()
