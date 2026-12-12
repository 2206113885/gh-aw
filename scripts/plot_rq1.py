"""Figure 4. Streak length, observed span and failure concentration."""

import csv

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
import numpy as np

INK = "#111827"
BLUE, ORANGE = "#0072B2", "#D55E00"
GROUPS = ("Complete", "Window-truncated")
COLORS = (BLUE, ORANGE)
STYLES = ("-", (0, (3.8, 2.1)))
WIDTH = 130.7 * 72 / 25.4  # all layout distances below are PDF points


def read_streaks(path):
    groups = [[], []]
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            boundary = row["boundary"]
            if boundary not in {"complete", "left", "right", "both_edges"}:
                raise ValueError(f"Unexpected boundary: {boundary}")
            groups[int(boundary != "complete")].append((int(row["length"]), int(row["span_seconds"])))
    arrays = [np.asarray(g, dtype=np.int64) for g in groups]
    assert [len(g) for g in arrays] == [8136, 4949]
    assert [int(g[:, 0].sum()) for g in arrays] == [60790, 224218]
    assert [np.count_nonzero(g[:, 1] == 0) for g in arrays] == [102, 3]
    return arrays


def exceedance(values, limit):
    """P(X >= x) on its support. Each plateau is open-left and closed-right."""
    support, counts = np.unique(values, return_counts=True)
    assert support[-1] < limit
    x = np.append(support, limit)
    y = np.append(np.cumsum(counts[::-1])[::-1], 0) * (100.0 / len(values))

    # Independently check the value at every jump, inside every plateau, at the
    # median (which need not be observed), and at the right plotting limit.
    probes = np.concatenate((x, (x[:-1] + x[1:]) / 2, [np.median(values)]))
    step_values = y[np.searchsorted(x, probes, side="left")]
    direct_counts = len(values) - np.searchsorted(np.sort(values), probes, side="left")
    np.testing.assert_allclose(step_values, direct_counts * (100.0 / len(values)))
    return x, y


def axes_in_points(fig, x, y, width, height, **kw):
    h = fig.get_figheight() * 72
    return fig.add_axes((x / WIDTH, y / h, width / WIDTH, height / h), **kw)


def plot_pair(fig, groups, bottom):
    left, right, gap = 37.5, 12.0, 17.5
    width = (WIDTH - left - right - gap) / 2
    a = axes_in_points(fig, left, bottom, width, 105)
    b = axes_in_points(fig, left + width + gap, bottom, width, 105, sharey=a)
    panels = [
        (a, "(a) Streak length", "Consecutive failed runs", 4000, [2, 10, 100, 1000], ["2", "10", "100", "1,000"]),
        (b, "(b) Observed span", "Observed span", 90 * 86400, [0, 3600, 86400, 7*86400, 30*86400, 90*86400],
         ["0", "1 h", "1 d", "1 w", "30 d", "90 d"]),
    ]
    for metric, (ax, title, xlabel, limit, ticks, tick_labels) in enumerate(panels):
        def position(raw):
            return np.log10(raw) if metric == 0 else np.log1p(np.asarray(raw) / 3600.0) / np.log(10.0)

        lo, hi = position(ticks[0]), position(limit)
        # A narrow margin separates the jump at 2 runs / 0 hours from the y spine.
        ax.set(xlim=(lo - .012 * (hi - lo), hi), ylim=(-1, 102))
        ax.set_xticks(position(ticks), tick_labels)
        ax.set_yticks([0, 25, 50, 75, 100])
        ax.tick_params(length=2.6, width=.52, pad=2.5, color="#77818B")
        ax.tick_params(axis="y", labelleft=(metric == 0))
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#DFE3E6", linewidth=.42)
        ax.set_xlabel(xlabel, labelpad=3.0)
        ax.set_title(title, loc="left", fontsize=9.6, pad=4.8)
        for i, rows in enumerate(groups):
            values = rows[:, metric]
            x, y = exceedance(values, limit)
            ax.step(position(x), y, where="pre", color=COLORS[i], linestyle=STYLES[i],
                    linewidth=1.16, solid_capstyle="butt", dash_capstyle="butt")
            median = float(np.median(values))
            fraction = 100 * np.count_nonzero(values >= median) / len(values)
            xm = position(median)
            if metric == 0:
                label = f"{median:g}"
                dx, dy, ha = [(6, -6, "left"), (7, 8, "left")][i]
            elif i == 0:
                label, dx, dy, ha = f"{median/3600:.2f} h", 9, 8, "left"
            else:
                label, dx, dy, ha = f"{median/86400:.0f} d", 12, 15, "right"
            ax.annotate(label, (xm, fraction), xytext=(dx, dy), textcoords="offset points",
                        fontsize=8.15, ha=ha, va="center", color=INK,
                        arrowprops=dict(arrowstyle="-", color="#78828D", lw=.47,
                                        shrinkA=2.4, shrinkB=2.4))
            ax.plot(xm, fraction, "o", ms=3.25, mfc="white", mec=COLORS[i], mew=.88,
                    clip_on=False, zorder=4)
    a.set_ylabel("Streaks at or above threshold (%)", labelpad=3.8)
    handles = [Line2D([], [], color=c, linewidth=1.3, linestyle=ls)
               for c, ls in zip(COLORS, STYLES)]
    labels = [f"{name} (n = {len(g):,})" for name, g in zip(GROUPS, groups)]
    fig.legend(handles, labels, ncol=2, loc="upper center", bbox_to_anchor=(.52, 1 - 3.6 / (fig.get_figheight() * 72)),
               fontsize=8.8, columnspacing=1.8, handlelength=2.45, handletextpad=.6,
               borderpad=0, borderaxespad=.12, frameon=False)


def concentration(fig, groups):
    # Bar endpoints are computed from counts; only printed percentages are rounded.
    ax = axes_in_points(fig, 37.5, 2.5, WIDTH - 49.5, 47)
    ax.set_axis_off()
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.text(0, .98, "(c) Failure concentration", fontsize=9.6, va="top")
    counts = np.array([[len(g) for g in groups], [g[:, 0].sum() for g in groups]])
    shares = counts / counts.sum(axis=1, keepdims=True)
    start, span = .41, .59
    for row, label, center in zip(shares, ["Share of all streaks", "Share of failed runs within streaks"], [.52, .205]):
        ax.text(0, center, label, fontsize=8.1, va="center")
        offset = start
        for j, share in enumerate(row):
            width = span * share
            face = ["#C5DDEB", "#F1D7C7"][j]
            ax.add_patch(Rectangle((offset, center - .12), width, .24, lw=.58,
                                   facecolor=face, edgecolor=COLORS[j], linestyle=STYLES[j]))
            ax.text(offset+width/2, center, f"{share*100:.2f}%", ha="center", va="center",
                    fontsize=8.2, color=INK)
            offset += width



def draw(groups):
    mpl.rcParams.update({
        "font.size": 8.6, "font.weight": "regular",
        "axes.labelsize": 8.8, "axes.labelcolor": INK, "axes.titlecolor": INK,
        "text.color": INK, "xtick.color": INK, "ytick.color": INK,
        "xtick.labelsize": 8.05, "ytick.labelsize": 8.05,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.edgecolor": "#77818B", "axes.linewidth": .55,
        "axes.facecolor": "white", "figure.facecolor": "white",
        "svg.fonttype": "none", "svg.hashsalt": "persistence",
        "path.simplify": False, "text.usetex": False,
    })
    fig = plt.figure(figsize=(WIDTH / 72, 233 / 72))
    plot_pair(fig, groups, bottom=89.5)
    concentration(fig, groups)
    return fig
