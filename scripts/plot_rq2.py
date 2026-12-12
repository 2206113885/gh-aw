"""Figures 5 and 6. Run profiles and recurrence across sampled pairs."""

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import colors
from matplotlib.patches import Rectangle

from qualitative import SHORT

STRATA = tuple(SHORT.values())
CATEGORIES = {
    "W5": "Credentials and permissions",
    "W2": "Workflow configuration",
    "W4": "Workflow environment",
    "NEW:workflow_policy_gate": "Workflow policy gate blocking",
    "NEW:model_service_rate_limit": "Model service rate limiting",
    "W3": "Connectivity",
    "NEW:workflow_inference_budget_exhausted": "Workflow inference budget exhaustion",
    "NEW:artifact_contract_violation": "Runtime artifact contract violation",
    "W8": "Version control",
    "INSUFFICIENT": "Insufficient evidence",
}
STAGES = {
    "pre_activation": "Pre-activation", "activation": "Activation", "agent": "Agent Job",
    "detection": "Detection", "safe_outputs": "Safe Outputs", "conclusion": "Conclusion",
    "custom_job": "Custom job",
}

WIDTH = 130.7 * 72 / 25.4  # All geometry and font sizes are in PDF points.
INK, BLUE, GRID = "#111827", "#4477AA", "#d6dde1"
STAGE_COLORS = ("#F4D8B1", "#D9822B", BLUE, "#BFC6CD")
PAIR_COLORS = (BLUE, "#94B8D7", "#E1E5EA")
BODY, SMALL, TITLE = 9.05, 8.8, 10.7
STACK_TEXT = 8.7  # Shared by legends, scale ticks, row labels and percentages.
BAR_HEIGHT, PITCH, POOL_GAP = 11.8, 15., 4.5
STAGE_KEYS = ("Pre-activation", "Activation", "Agent Job")
OTHER = ("Detection", "Safe Outputs", "Conclusion", "Custom job")
SHORT_LABELS = {"Workflow policy gate blocking": "Policy gate blocking",
         "Workflow inference budget exhaustion": "Inference budget exhaustion",
         "Runtime artifact contract violation": "Artifact contract violation"}



def profiles(rq2):
    groups = {}
    for key, label in (*SHORT.items(), ("pooled", "All")):
        row = rq2["profiles"][key]
        if row["cause"].keys() - CATEGORIES.keys() or row["stage"].keys() - STAGES.keys():
            raise ValueError(f"Unmapped figure category or stage in {key}")
        groups[label] = {
            "runs": row["n"],
            "categories": {name: row["cause"].get(k, 0) for k, name in CATEGORIES.items()},
            "stages": {name: row["stage"].get(k, 0) for k, name in STAGES.items()},
        }
    return groups


def lum(color):
    channels = colors.to_rgb(color)
    linear = [x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in channels]
    return sum(x*w for x,w in zip(linear, (.2126,.7152,.0722)))


def foreground(fill):
    # The SVG/PDF pipeline encodes the fill as 8-bit sRGB before rendering.
    background = lum(colors.to_hex(fill))
    dark = lum(INK)
    dark_ratio = (max(background, dark) + .05) / (min(background, dark) + .05)
    white_ratio = 1.05 / (background + .05)
    return "#FFFFFF" if white_ratio > dark_ratio else INK


BLUES = mpl.colormaps["Blues"]
NORMALIZE = colors.Normalize(vmin=0, vmax=100, clip=True)


def heat(percent):
    return BLUES(.06 + (.85-.06) * NORMALIZE(percent))


def text(ax,x,y,value,size=BODY,align="left",ink=INK):
    return ax.text(x,y,value,va="center",ha=align,fontsize=size,color=ink,zorder=5)


def rect(ax,x,y,w,h,fill):
    ax.add_patch(Rectangle((x,y),w,h,facecolor=fill,edgecolor="none",linewidth=0,zorder=2))


def rule(ax,x1,y1,x2,y2,ink=GRID,lw=.48,zorder=1):
    ax.plot((x1,x2),(y1,y2),color=ink,linewidth=lw,solid_capstyle="butt",zorder=zorder)


def key(ax,x,y,title,fill):
    rect(ax,x,y-3.1,8.5,6.2,fill)
    text(ax,x+12,y,title,STACK_TEXT)


def color_key(ax,left,right,y):
    # Split at the native Matplotlib lookup-table boundaries. Each color here is
    # exactly the one selected by heat() at that threshold in a drawn cell.
    edges = [0] + [100*(i/BLUES.N-.06)/.79 for i in range(1,BLUES.N)
                   if .06 < i/BLUES.N < .85] + [100]
    for lo,hi in zip(edges, edges[1:]):
        x = left+(right-left)*lo/100
        width = (right-left)*(hi-lo)/100
        rect(ax,x,y,min(width+.36,right-x),3.5,heat((lo+hi)/2))
    for percent in (0,50,100):
        text(ax,left+(right-left)*percent/100,y+8.9,str(percent),SMALL,"center")


def categories(ax, groups):
    text(ax,2,7,"(a) Failure categories",TITLE)
    left,right,zero,span = 141.,257.,274.,69.8
    cell_width = (right-left)/4
    text(ax,(left+right)/2,21,"Within-stratum (%)",BODY,"center")
    text(ax,zero,21,"All (%)")
    color_key(ax,left,right,27.4)
    for i,key_name in enumerate(STRATA):
        text(ax,left+(i+.5)*cell_width,49,key_name,SMALL,"center")
    names = groups["All"]["categories"]
    ordered = sorted((k for k in names if k!="Insufficient evidence"), key=lambda k:-names[k])
    ordered.append("Insufficient evidence")
    top,row_height = 56,16.5
    end = top+len(ordered)*row_height+5
    for tick in (0,30,60):
        x = zero + span*tick/60
        rule(ax,x,top-.7,x,end,"#a2afb9" if tick==0 else "#e4e9ec",.6 if tick==0 else .36)
        text(ax,x,49,str(tick),SMALL,"center")
    for name in ordered:
        if name=="Insufficient evidence":
            rule(ax,2,top+2.5,WIDTH-3,top+2.5)
            top += 5
        y = top+row_height/2
        text(ax,2,y,SHORT_LABELS.get(name,name))
        for i,g in enumerate(STRATA):
            pct = 100*groups[g]["categories"][name]/groups[g]["runs"]
            x = left+i*cell_width
            fill = heat(pct)
            rect(ax,x+.34,top+.40,cell_width-.68,row_height-.80,fill)
            text(ax,x+cell_width/2,y,f"{pct:g}",SMALL,"center",foreground(fill))
        pct = 100*names[name]/groups["All"]["runs"]
        length = span*pct/60
        rect(ax,zero,y-3.4,length,6.8,BLUE)
        text(ax,zero+length+3,y,f"{pct:g}%",SMALL)
        top += row_height
    return end


def percent_axis(ax,left,right,y):
    rule(ax,left,y,right,y,"#a3adb5",.44)
    for pct in (0,25,50,75,100):
        x = left+(right-left)*pct/100
        rule(ax,x,y,x,y+2.7,"#a3adb5",.44)
        text(ax,x,y+9.5,f"{pct}%",STACK_TEXT,"center")


def stacked(ax,entries,palette,first_y,right,*,show_recurring=False):
    left = 27.5
    total_x = 334.
    if show_recurring:
        text(ax,total_x,first_y-15,"Recurring (%)",STACK_TEXT,"center")
    for i,(name,counts) in enumerate(entries.items()):
        y = first_y+i*PITCH+(POOL_GAP if name=="All" else 0)
        text(ax,left-5.8,y,name,STACK_TEXT,"right")
        n = sum(counts)
        start = left
        for count,color in zip(counts,palette,strict=True):
            if count==0:
                continue
            fraction = count/n
            w = (right-left)*fraction
            rect(ax,start,y-BAR_HEIGHT/2,w,BAR_HEIGHT,color)
            if start>left:
                rule(ax,start,y-BAR_HEIGHT/2,start,y+BAR_HEIGHT/2,"white",.48,3)
            annotate = color!=palette[-1] if show_recurring else w>=24
            if annotate:
                text(ax,start+w/2,y,f"{100*fraction:g}%",STACK_TEXT,"center",foreground(color))
            start += w
        assert abs(start-right)<1e-7
        if show_recurring:
            text(ax,total_x,y,f"{sum(counts[:2])*100/n:g}%",STACK_TEXT,"center")
    percent_axis(ax,left,right,first_y+(len(entries)-1)*PITCH+POOL_GAP+11.6)


def run_profile(ax,groups):
    title_y = categories(ax,groups)+17
    text(ax,2,title_y,"(b) Primary blocking stages",TITLE)
    for name,fill,x in zip((*STAGE_KEYS,"Other stages"),STAGE_COLORS,(3,98,182,263),strict=True):
        key(ax,x,title_y+16,name,fill)
    rows = {}
    for k,g in groups.items():
        stages = g["stages"]
        rows[k] = [stages[n] for n in STAGE_KEYS] + [sum(stages[n] for n in OTHER)]
        assert sum(rows[k])==g["runs"]
    stacked(ax,rows,STAGE_COLORS,title_y+32,WIDTH-14)


def recurrence(ax,groups):
    key(ax,3,7,"Recurring: credentials or permissions in both runs",PAIR_COLORS[0])
    key(ax,3,20.5,"Recurring: other pairs",PAIR_COLORS[1])
    key(ax,138,20.5,"Other relations",PAIR_COLORS[2])
    stacked(ax,groups,PAIR_COLORS,41,297,show_recurring=True)



def draw(draw_panel, groups, height):
    fig = plt.figure(figsize=(WIDTH / 72, height / 72))
    ax = fig.add_axes((0, 0, 1, 1), xlim=(0, WIDTH), ylim=(height, 0))
    ax.set_axis_off()
    draw_panel(ax, groups)
    return fig
