"""Frozen manuscript plots, rendered from the recomputed observations."""

from pathlib import Path
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np

from qualitative import read_csv

TEXT = 370.6 / 72
INK = '#24313B'
BLUE = '#0072B2'
ORANGE = '#D55E00'
TEAL = '#009E73'
GRAY = '#718096'
GRID = '#DCE4E9'
PALE = '#F4F8FA'
STRATA = [
    ('nonfork_has_success', 'N-S'),
    ('fork_has_success', 'F-S'),
    ('nonfork_always_failed', 'N-A'),
    ('fork_always_failed', 'F-A'),
    ('all', 'All'),
]
CAUSES = [
    ('W5', 'Credentials / authorization (W5)'),
    ('W2', 'Workflow configuration (W2)'),
    ('W4', 'Workflow environment (W4)'),
    ('NEW:workflow_policy_gate', 'Workflow policy gate'),
    ('NEW:model_service_rate_limit', 'Model service limiting'),
    ('W3', 'Connectivity (W3)'),
    ('NEW:workflow_inference_budget_exhausted', 'Inference budget'),
    ('NEW:artifact_contract_violation', 'Artifact contract'),
    ('W8', 'Version control (W8)'),
    ('INSUFFICIENT', 'Insufficient evidence'),
]
STAGES = [
    ('pre_activation', 'Pre-activation'),
    ('activation', 'Activation'),
    ('agent', 'Agent job'),
    ('detection', 'Detection'),
    ('safe_outputs', 'Safe outputs'),
    ('conclusion', 'Conclusion'),
    ('custom_job', 'Custom job'),
]
STATES = ['not_exercised', 'resolved_in_observed_run', 'persists', 'insufficient_evidence']
STATE_LABELS = ['Not\nexercised', 'Observed\nrecovery', 'Persists', 'Insufficient\nevidence']
EXECUTION = ['executed_successfully', 'executed_with_problem', 'not_executed']
HEAT = mpl.colors.LinearSegmentedColormap.from_list('pale_blue', ['#FFFFFF', '#EAF3F7', '#B6D3E0', '#7AAFC6'])
STATE_HEAT = mpl.colors.LinearSegmentedColormap.from_list('case_count', ['#F8FAFB', '#E7F1F5', '#BBD8E5', '#78AEC5'])


def configure_style() -> None:
    installed = {font.name for font in mpl.font_manager.fontManager.ttflist}
    face = next(name for name in ("Arial","Liberation Sans","DejaVu Sans") if name in installed)
    mpl.rcParams.update({
        'font.family': face,
        'font.sans-serif': [face],
        'font.size': 8,
        'axes.labelsize': 8,
        'xtick.labelsize': 7.3,
        'ytick.labelsize': 7.3,
        'legend.fontsize': 7.3,
        'text.color': INK,
        'axes.labelcolor': INK,
        'axes.edgecolor': INK,
        'xtick.color': INK,
        'ytick.color': INK,
        'pdf.fonttype': 42,
        'ps.fonttype': 42,
        'svg.fonttype': 'none',
        'svg.hashsalt': 'gh-aw-p02-fig2-4',
        'savefig.dpi': 300,
        'savefig.facecolor': 'white',
        'axes.spines.top': False,
        'axes.spines.right': False,
        'axes.linewidth': .6,
        'axes.axisbelow': True,
        'legend.handlelength': 1.4,
        'legend.columnspacing': 1.0,
        'legend.borderaxespad': .3,
    })
    return face


def matrix_canvas(height: float):
    fig = plt.figure(figsize=(TEXT, height), facecolor='white')
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis('off')
    return fig, ax


def cell(ax, x: float, y: float, w: float, h: float, fill: str, edge='#D8E3E9', lw=.42, hatch=None):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fill, edgecolor=edge,
                           linewidth=lw, hatch=hatch, clip_on=False))


def exceedance(values: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Exact P(X >= t) at every observed threshold; steps-pre uses (t_i,t_{i+1}]."""
    ordered = np.sort(values)
    x = np.unique(ordered)
    y = 100.0 * (len(ordered) - np.searchsorted(ordered, x, side='left')) / len(ordered)
    return x, y


def persistence(data_root: Path, output: Path) -> dict:
    rows = read_csv(data_root / 'RQ1_segments.csv')
    if len(rows) != 13085:
        raise ValueError('RQ1 streak count changed')
    groups = [
        ('Complete', [r for r in rows if r['boundary'] == 'complete'], BLUE, '-'),
        ('Window-truncated', [r for r in rows if r['boundary'] != 'complete'], ORANGE, (0, (4, 2))),
    ]
    if [len(g[1]) for g in groups] != [8136, 4949]:
        raise ValueError('RQ1 boundary group sizes changed')
    face = configure_style()
    fig = plt.figure(figsize=(TEXT, 2.78), facecolor='white')
    ax1 = fig.add_axes((.115, .235, .375, .575))
    ax2 = fig.add_axes((.605, .235, .370, .575), sharey=ax1)
    for label, group, color, line_style in groups:
        lengths = np.array([int(r['length']) for r in group], dtype=int)
        spans_h = np.array([float(r['span_seconds']) / 3600 for r in group])
        if lengths.min() < 2 or spans_h.min() < 0:
            raise ValueError('Invalid streak value')
        for ax, values, endpoint in ((ax1, lengths, 4000), (ax2, spans_h + 1, 2161)):
            x, y = exceedance(values)
            if x.max() >= endpoint:
                raise ValueError('Observed exceedance curve exceeds plotted x range')
            # The final point makes the zero tail visible beyond the largest observation.
            x = np.r_[x, endpoint]
            y = np.r_[y, 0]
            ax.step(x, y, where='pre', linewidth=1.55, color=color, linestyle=line_style,
                    label=f'{label} (n={len(group):,})')
    ax1.set_xscale('log'); ax2.set_xscale('log')
    ax1.set_xlim(2, 4000); ax2.set_xlim(1, 2161)
    ax1.set_ylim(0, 100)
    ax1.set_xticks([2, 10, 100, 1000], ['2', '10', '100', '1,000'])
    ax2.set_xticks([1, 2, 25, 169, 721, 2161], ['0', '1 h', '1 d', '1 w', '30 d', '90 d'])
    for ax in (ax1, ax2):
        ax.minorticks_off()
        ax.set_yticks([0, 25, 50, 75, 100])
        ax.grid(axis='y', color=GRID, linewidth=.45)
        ax.grid(axis='x', visible=False)
        ax.spines['left'].set_color(INK)
        ax.spines['bottom'].set_color(INK)
        ax.tick_params(axis='both', length=2.5, width=.55, pad=2.3)
    ax2.tick_params(axis='y', labelleft=False, left=False)
    ax1.set_ylabel('Streaks at or above threshold (%)', labelpad=4)
    ax2.set_ylabel('Streaks at or above threshold (%)', color='none')
    ax1.set_xlabel('Consecutive failed runs (log scale)', labelpad=5)
    ax2.set_xlabel('Observed span (log(1 + hours))', labelpad=5)
    fig.text(.115, .842, '(a) Length', fontsize=8, fontweight='bold', color=INK)
    fig.text(.605, .842, '(b) First-to-last failure span', fontsize=8, fontweight='bold', color=INK)
    handles, labels = ax1.get_legend_handles_labels()
    fig.legend(handles, labels, loc='upper center', bbox_to_anchor=(.54, .995),
               ncol=2, columnspacing=1.5, handlelength=2.2, frameon=False)
    fig.savefig(output / 'RQ1_persistence.pdf')
    plt.close(fig)
    return {
        'n_total': len(rows), 'font': face,
        'groups': {label: {'n': len(g), 'max_length': max(int(r['length']) for r in g),
                           'max_span_days': max(float(r['span_seconds']) for r in g) / 86400}
                   for label, g, _, _ in groups},
        'definition': '100 * count(X >= threshold) / group N; steps-pre on sorted distinct observed thresholds',
        'span_axis': '1 + observed span in hours, displayed on log scale; tick labels give original spans',
    }


def percent(count: int, denom: int) -> str:
    val = 100 * count / denom
    return f'{val:g}%'


def profile_grid(ax, labels: list[str], values: np.ndarray, top: float, row_h: float, x0=.405, w=.113):
    for i, label in enumerate(labels):
        yc = top - (i + .5) * row_h
        ax.text(x0 - .014, yc, label, ha='right', va='center', fontsize=7.15,
                fontweight='bold' if i == 0 and top > .5 else 'normal', color=INK)
        for j, (_, short) in enumerate(STRATA):
            n = int(values[i, j])
            d = 200 if short == 'All' else 50
            p = 100 * n / d
            face = HEAT(p / 100)
            cell(ax, x0 + j * w, yc - row_h * .47, w, row_h * .94, face)
            ax.text(x0 + (j + .5) * w, yc, f'{n} · {percent(n, d)}',
                    ha='center', va='center', fontsize=7.1,
                    fontweight='bold' if i == 0 and top > .5 else 'normal', color=INK)


def profiles(result, output: Path) -> dict:
    groups = [key if key != "all" else "pooled" for key,_ in STRATA]
    causes = np.array([[result["profiles"][group]["cause"].get(code,0) for group in groups]
                       for code,_ in CAUSES])
    stages = np.array([[result["profiles"][group]["stage"].get(code,0) for group in groups]
                       for code,_ in STAGES])
    if stages[:, 4].sum() != 200 or not np.array_equal(stages[:, :4].sum(axis=0), [50]*4):
        raise ValueError('Primary stages do not partition all runs')
    if causes[:, 4].sum() != 204 or causes[0, 4] != 114 or causes[0, :4].tolist() != [10,30,33,41]:
        raise ValueError('Multilabel cause profile differs from frozen counts')
    if stages[0:2, 4].sum() != 95:
        raise ValueError('Pre-Agent blocking count changed')
    configure_style()
    fig, ax = matrix_canvas(5.15)
    x0=.405; w=.113
    ax.text(.035, .963, '(a) Failure category', fontsize=8.3, fontweight='bold', va='center')
    ax.text(.967, .963, 'multiple labels allowed', fontsize=7.1, color=GRAY,
            ha='right', va='center')
    for j, (_, short) in enumerate(STRATA):
        ax.text(x0 + (j+.5)*w, .921, short, fontsize=7.5, fontweight='bold',
                ha='center', va='center', color=INK)
    profile_grid(ax, [x[1] for x in CAUSES], causes, .895, .041, x0, w)
    ax.plot([.035, .97], [.468, .468], color=GRID, lw=.7, clip_on=False)
    ax.text(.035, .447, '(b) Primary blocking stage', fontsize=8.3, fontweight='bold', va='center')
    ax.text(.967, .447, f"Before Agent: {int(stages[:2,4].sum())} / {int(stages[:,4].sum())}", fontsize=7.2, fontweight='bold',
            color=ORANGE, ha='right', va='center')
    for j, (_, short) in enumerate(STRATA):
        ax.text(x0 + (j+.5)*w, .414, short, fontsize=7.5, fontweight='bold',
                ha='center', va='center', color=INK)
    profile_grid(ax, [x[1] for x in STAGES], stages, .389, .041, x0, w)
    # Light colour gives a quick pattern; every cell also carries its count and percent.
    ax.text(.035, .043, 'Cell: runs · within-stratum %', fontsize=7.1, ha='left', va='center', color=INK)
    for i in range(5):
        cell(ax, .665+i*.035, .030, .035, .024, HEAT(i/4), edge='#CAD8DE')
    ax.text(.656, .042, '0', fontsize=7.1, ha='right', va='center')
    ax.text(.853, .042, '100%', fontsize=7.1, ha='left', va='center')
    fig.savefig(output / 'RQ2_cause_stage_profiles.pdf')
    plt.close(fig)
    return {
        'strata': [s for _, s in STRATA],
        'cause_codes': [c for c, _ in CAUSES], 'cause_counts': causes.tolist(),
        'stage_codes': [s for s, _ in STAGES], 'stage_counts': stages.tolist(),
        'denominators': [50,50,50,50,200],
        'cause_assignments': int(causes[:,4].sum()),
        'stage_assignments': int(stages[:,4].sum()),
        'pre_agent_blocking': int(stages[:2,4].sum()),
    }


def cross_grid(ax, values: np.ndarray, labels: list[str], centers: list[float], x0=.44, w=.13, h=.077):
    for i, (lab, yc) in enumerate(zip(labels, centers)):
        ax.text(x0-.016, yc, lab, ha='right', va='center', fontsize=7.3, color=INK)
        for j, n in enumerate(values[i]):
            face = STATE_HEAT(n / 17)
            edge = BLUE if i == 0 and j == 0 and values.shape[0] == 2 else '#D7E1E6'
            lw = 1.35 if edge == BLUE else .5
            cell(ax, x0+j*w, yc-h/2, w, h, face, edge=edge, lw=lw)
            ax.text(x0+(j+.5)*w, yc, str(int(n)), ha='center', va='center',
                    fontsize=8.7 if edge == BLUE else 7.8,
                    fontweight='bold' if edge == BLUE else 'normal', color=INK)


def success_layers(a: np.ndarray, b: np.ndarray, output: Path) -> None:
    configure_style()
    fig, ax = matrix_canvas(2.88)
    ax.text(.035, .966, '(a) Relation between selected failures', fontsize=8.2,
            fontweight='bold', va='center')
    ax.text(.966, .966, f"{int(a[0,0])} / {int(a[0].sum())} not re-exercised", fontsize=7.2,
            fontweight='bold', color=BLUE, ha='right', va='center')
    x0=.44; w=.13
    for j, lab in enumerate(STATE_LABELS):
        ax.text(x0+(j+.5)*w, .850, lab, ha='center', va='center', fontsize=7.1, color=INK)
    cross_grid(ax, a, [f"Same mechanism and object (n={a[0].sum()})", f"Other relations (n={a[1].sum()})"], [.715,.610], x0, w)
    ax.plot([.035,.96],[.530,.530],color=GRID,lw=.7,clip_on=False)
    ax.text(.035, .497, '(b) Agent execution', fontsize=8.2, fontweight='bold', va='center')
    cross_grid(ax, b, [f"{label} (n={r.sum()})" for label,r in zip(("Executed normally","Executed with problem","Not executed"),b)], [.405,.305,.205], x0, w)
    ax.text(.035,.067,f"Cells show case counts; both panels partition the same {a.sum()} cases.",
            fontsize=7.1,ha='left',va='center',color=GRAY)
    fig.savefig(output / 'RQ3_cross_rq_states.pdf')
    plt.close(fig)
