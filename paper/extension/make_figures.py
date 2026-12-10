"""Figure for the extension note. Run: python3 make_figures.py (writes a PDF next to this file).

Style constants follow paper/figures/make_figures.py."""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
SURFACE = "#ffffff"
TEXT = "#0b0b0b"
TEXT2 = "#52514e"
MUTED = "#8a8984"
GRID = "#e6e5e1"
BLUE = "#2a78d6"
ORANGE = "#eb6834"
AQUA = "#1baf7a"

plt.rcParams.update({
    "font.family": "serif", "font.size": 9, "axes.edgecolor": MUTED, "axes.labelcolor": TEXT2,
    "xtick.color": TEXT2, "ytick.color": TEXT2, "axes.linewidth": 0.6, "figure.facecolor": SURFACE,
    "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE, "legend.frameon": False,
})

NU, K = 0.5, 0.5            # h(x) = x^2/2, s(b) = K b, concessions worth NU per unit of cost
X_NU, X_1 = NU, 1.0         # h'(x) = x


def style(ax):
    ax.grid(True, color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def tau(y):
    return np.maximum(y, NU * y)


def threat(q):
    x = max(X_NU, min(q, X_1))
    return x, q - x


def best_exchange(q, bs):
    x, y = threat(q)
    xe = np.maximum(x - bs - K * bs, 0.0)
    psi = -tau(y + K * bs) - 0.5 * xe ** 2
    j = int(np.argmax(psi))
    return bs[j], xe[j], psi[j] - (-tau(y) - 0.5 * x ** 2)


def fig_exchange():
    qs = np.linspace(-1.5, 2.0, 701)
    bs = np.linspace(0.0, 1.5, 6001)
    xt = np.array([threat(q)[0] for q in qs])
    res = np.array([best_exchange(q, bs) for q in qs])
    b_e, x_e, gain = res[:, 0], res[:, 1], res[:, 2]

    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.1))
    ax = axes[0]
    ax.plot(qs, xt, color=BLUE, lw=1.8, label="conditionality, threat system")
    ax.plot(qs, x_e, color=BLUE, lw=1.8, ls=(0, (4, 2)), label="conditionality, exchange")
    ax.plot(qs, b_e, color=ORANGE, lw=1.8, label="Europe's binding, exchange")
    ax.set_ylim(0, 1.5)
    ax.set_xlabel("Baseline exit premium, $Q_0$")
    ax.set_ylabel("Reduction of Europe's premium")
    ax.set_title("(a) Who lowers Europe's exit premium", fontsize=9, color=TEXT, loc="left")

    ax = axes[1]
    ax.plot(qs, gain, color=AQUA, lw=1.8)
    ax.set_ylim(0, 0.26)
    ax.set_xlabel("Baseline exit premium, $Q_0$")
    ax.set_ylabel("Washington's gain from exchange")
    ax.set_title("(b) Gains from exchange", fontsize=9, color=TEXT, loc="left")

    for ax in axes:
        style(ax)
        for v in (X_NU, X_1):
            ax.axvline(v, color=MUTED, lw=0.6)
        top = ax.get_ylim()[1]
        for xpos, lab in ((-0.5, "slack"), (0.75, "zero"), (1.5, "rent")):
            ax.text(xpos, top * 0.985, lab, color=TEXT2, fontsize=7.5, ha="center", va="top")
        ax.set_xlim(-1.5, 2.0)
    axes[0].legend(loc="upper left", bbox_to_anchor=(0.0, 0.93), fontsize=7, handlelength=2.4,
                   borderaxespad=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "fig_exchange.pdf"))
    if os.environ.get("FIG_PNG"):
        fig.savefig(os.environ["FIG_PNG"], dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    fig_exchange()
