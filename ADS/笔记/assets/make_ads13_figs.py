#!/usr/bin/env python3
"""Generate the two randomized-algorithms figures used by the ADS13 note.

Outputs (in the same directory as this script):
  * fig_ads13_central_splitter.png -- central ranks and the middle-half pivot rule
  * fig_ads13_online_hiring.png    -- exact online-hiring success probability for N=100
"""

import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle


OUT_DIR = Path(__file__).resolve().parent


def configure() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 11,
            "axes.linewidth": 0.8,
            "figure.facecolor": "white",
            "savefig.facecolor": "white",
        }
    )


def harmonic(n: int) -> float:
    return sum(1.0 / k for k in range(1, n + 1)) if n > 0 else 0.0


def online_hiring_prob(n: int, k: int) -> float:
    """Exact probability of hiring the best candidate after rejecting k."""
    if not (0 <= k < n):
        return 0.0
    return (k / n) * (harmonic(n - 1) - harmonic(k - 1))


def make_central_splitter() -> None:
    fig, ax = plt.subplots(figsize=(8.4, 3.9))
    n = 1.0
    q = n / 4.0

    ax.add_patch(Rectangle((0, 0.0), q, 1.0, facecolor="#fde0dd", edgecolor="none"))
    ax.add_patch(Rectangle((q, 0.0), 2 * q, 1.0, facecolor="#c7e9c0", edgecolor="none"))
    ax.add_patch(Rectangle((3 * q, 0.0), q, 1.0, facecolor="#deebf7", edgecolor="none"))

    ax.plot([0, n], [0.0, 0.0], color="#333333", lw=1.2)
    ax.plot([0, n], [1.0, 1.0], color="#333333", lw=1.2)
    for x in [0.0, q, 2 * q, 3 * q, n]:
        ax.plot([x, x], [-0.06, 1.06], color="#666666", lw=1.0)

    ax.text(q / 2, 1.12, "n/4", ha="center", va="bottom", fontsize=10, color="#666666")
    ax.text(2 * q, 1.12, "n/2", ha="center", va="bottom", fontsize=10, color="#666666")
    ax.text(3 * q, 1.12, "3n/4", ha="center", va="bottom", fontsize=10, color="#666666")
    ax.text(n / 2, 0.55, "central splitter ranks\nn/4  ...  3n/4", ha="center", va="center",
            fontsize=12, fontweight="bold", color="#2f6b2f")
    ax.text(q / 2, 0.50, "too small", ha="center", va="center", fontsize=10, color="#a33")
    ax.text(3.5 * q, 0.50, "too large", ha="center", va="center", fontsize=10, color="#369")
    ax.text(n / 2, -0.20, "P(choose a central splitter) >= 1/2", ha="center", va="top",
            fontsize=12, color="#333333")
    ax.text(n / 2, -0.38, "geometric distribution: expected trials <= 2", ha="center", va="top",
            fontsize=10.5, color="#666666")

    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.46, 1.26)
    ax.set_yticks([])
    ax.set_xticks([0, q, 2 * q, 3 * q, n])
    ax.set_xticklabels(["smallest", "n/4", "n/2", "3n/4", "largest"], fontsize=9)
    ax.set_title("Central splitter: the pivot rank lies in the middle half", fontsize=13.5,
                 fontweight="bold", pad=14)
    for spine in ["top", "right", "left"]:
        ax.spines[spine].set_visible(False)
    fig.tight_layout()
    out = OUT_DIR / "fig_ads13_central_splitter.png"
    fig.savefig(out, dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(out)


def make_online_hiring() -> None:
    n = 100
    ks = list(range(1, n))
    probs = [online_hiring_prob(n, k) for k in ks]
    best_k = max(ks, key=lambda k: online_hiring_prob(n, k))
    best_p = online_hiring_prob(n, best_k)
    assert best_k == 37
    assert abs(best_p - 0.3710427787126434) < 1e-12
    approx = [(k / n) * math.log(n / k) for k in ks]

    fig, ax = plt.subplots(figsize=(8.2, 4.8))
    ax.plot(ks, probs, color="#1b6ca8", lw=2.6, label="exact P(K)")
    ax.plot(ks, approx, color="#d95f02", lw=2.0, ls="--", label="K/N * ln(N/K)")
    ax.axhline(1 / math.e, color="#777777", lw=1.2, ls=":", label="1/e = 0.3679")
    ax.axvline(n / math.e, color="#777777", lw=1.2, ls=":", label="N/e = 36.79")
    ax.scatter([best_k], [best_p], color="#d62728", s=46, zorder=4)
    ax.annotate(
        f"K = {best_k}\nP = {best_p:.4f}",
        xy=(best_k, best_p),
        xytext=(best_k + 6, best_p + 0.025),
        fontsize=10,
        color="#333333",
        arrowprops=dict(arrowstyle="->", color="#555555", lw=1.0),
    )
    ax.set_xlabel("K (interview and reject the first K candidates)")
    ax.set_ylabel("probability of hiring the best candidate")
    ax.set_title("Online hiring: exact success probability (N = 100)", fontsize=13.5,
                 fontweight="bold", pad=12)
    ax.set_xlim(0, n)
    ax.set_ylim(0, 0.45)
    ax.grid(True, color="#e5e5e5", lw=0.8)
    ax.legend(frameon=False, loc="upper right", fontsize=9)
    fig.tight_layout()
    out = OUT_DIR / "fig_ads13_online_hiring.png"
    fig.savefig(out, dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(out)


def main() -> None:
    configure()
    make_central_splitter()
    make_online_hiring()


if __name__ == "__main__":
    main()
