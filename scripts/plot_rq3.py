"""Figure 7. Two partitions of the same set of streak endings."""

from matplotlib import font_manager, pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.textpath import TextToPath

from qualitative import STATES

STATE_NAMES = ("Not exercised", "Observed recovery", "Persists", "Insufficient evidence")
RELATION_NAMES = ("Same mechanism\nand object", "Other relations")
AGENT_NAMES = ("Executed normally", "Executed with problem", "Not executed")
INK = "#111827"
COLORS = ("#4477AA", "#86C7B6", "#D9822B", "#E1E5EA")
WIDTH, HEIGHT = 130.7 * 72 / 25.4, 187
LEFT, RIGHT = 133.0, WIDTH - 7.8
BAR_HEIGHT = 11.8
FONT, HEADING = 8.8, 10.7
LIMIT = 20


def x(count):
    """Common linear count axis for both panels. No row-wise normalization."""
    return LEFT + (RIGHT - LEFT) * count / LIMIT


def text(ax, x_pos, y_pos, value, align="left", size=FONT, color=INK):
    ax.text(x_pos, y_pos, value, ha=align, va="center", linespacing=1.0,
            fontsize=size, color=color, zorder=4)


def line(ax, x0, y0, x1, y1, color, width, layer=1):
    ax.plot((x0, x1), (y0, y1), linewidth=width, color=color,
            solid_capstyle="butt", zorder=layer)


def rectangle(ax, left, center, width, height, color):
    ax.add_patch(Rectangle((left, center - height / 2), width, height,
                           facecolor=color, edgecolor="none", zorder=2))


def legend(ax, totals, face):
    names = [f"{name} ({n})" for name, n in zip(STATE_NAMES, totals, strict=True)]
    measure = TextToPath().get_text_width_height_descent
    widths = [12 + measure(name, face, False)[0] for name in names]
    gap = (WIDTH - 6 - sum(widths)) / (len(names) - 1)
    assert gap > 7
    left = 3
    for name, color, width in zip(names, COLORS, widths, strict=True):
        rectangle(ax, left, 7, 8.5, 6.2, color)
        text(ax, left + 12, 7, name)
        left += width + gap


def panel(ax, title, heading_y, rows, centers):
    text(ax, 2, heading_y, title, size=HEADING)
    for tick in range(0, LIMIT + 1, 5):
        line(ax, x(tick), centers[0] - 10, x(tick), centers[-1] + 10,
             "#a2adb8" if tick == 0 else "#dce2e7", .55 if tick == 0 else .42)
    for (group, row), y in zip(rows.items(), centers, strict=True):
        assert 0 < sum(row) <= LIMIT
        text(ax, LEFT - 7, y, f"{group} (n = {sum(row)})", "right")
        start = 0
        for i, count in enumerate(row):
            if not count:
                continue
            left, right = x(start), x(start + count)
            rectangle(ax, left, y, right - left, BAR_HEIGHT, COLORS[i])
            if start:
                line(ax, left, y - BAR_HEIGHT / 2, left, y + BAR_HEIGHT / 2, "white", .48, 3)
            text(ax, (left + right) / 2, y, str(count), "center", color="white" if i == 0 else INK)
            start += count



def draw(rq3, font):
    by_relation = dict(zip(RELATION_NAMES, rq3["by_relation"], strict=True))
    by_agent = dict(zip(AGENT_NAMES, rq3["by_agent"], strict=True))
    totals = tuple(rq3["operation"][state] for state in STATES)
    for rows in (by_relation, by_agent):
        if tuple(map(sum, zip(*rows.values(), strict=True))) != totals:
            raise ValueError("Figure 7 partitions do not match the outcome counts")
    face = font_manager.FontProperties(fname=str(font), size=FONT)
    fig = plt.figure(figsize=(WIDTH/72, HEIGHT/72))
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, WIDTH), ylim=(HEIGHT, 0))
    ax.set_axis_off()
    legend(ax, totals, face)
    panel(ax, "(a) Cross-run failure relation", 28, by_relation, (47, 68))
    panel(ax, "(b) Main-agent execution", 89, by_agent, (106, 124, 142))
    baseline = 152
    line(ax, x(0), baseline, x(LIMIT), baseline, "#a2adb8", .48)
    for tick in range(0, LIMIT + 1, 5):
        line(ax, x(tick), baseline, x(tick), baseline + 2.7, "#a2adb8", .48)
        text(ax, x(tick), baseline + 9.5, str(tick), "center")
    text(ax, (LEFT + RIGHT)/2, 177, "Number of cases", "center", 9.05)

    return fig
