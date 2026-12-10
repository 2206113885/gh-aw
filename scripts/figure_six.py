"""Renderer for the three frozen Figure 6 panels."""

import html
import json

from qualitative import read_csv

W = 5.147 * 72  # final printed size, points
COL = {
    "ink": "#24313B", "muted": "#667581", "gray": "#718096",
    "blue": "#0072B2", "blue_pale": "#EEF6FA", "blue_line": "#88B7D1",
    "orange": "#D55E00", "orange_pale": "#FFF7F1",
    "teal": "#009E73", "line": "#C8D3DA", "pale": "#F6F8FA",
    "white": "#FFFFFF", "near_white": "#FBFCFD",
}

# The strings are concise transcriptions of the cited evidence. No generic stage
# is inferred: S044's local error is in Conclusion, not the Agent Job.
CASES = [
    dict(id="S044", panel="a", workflow="Documentation Sync", run="30253409242/1",
         original=[("PR create (403)", "not retested", "untested"),
                   ("Issue create (410)", "persists", "error")],
         local=["Conclusion", "POST /issues", "HTTP 410"],
         boundary=["Issue error", "recorded as", "warning"],
         trace_local=["POST /issues", "HTTP 410", "after Agent noop"],
         trace_boundary=["Issue warning", "recorded"], job="Conclusion"),
    dict(id="S031", panel="b", workflow="Devin remediate", run="30577251349/1",
         original=[("Classic PAT precheck", "not retested", "untested")],
         local=["Model stream", "missing finish_reason", "process exit 1"],
         boundary=["existing noop", "accepted by harness", "harness exit 0"],
         trace_local=["model stream", "missing finish_reason", "process exit 1"],
         trace_boundary=["Harness accepts", "existing noop", "exit 0"], job="Agent"),
    dict(id="S016", panel="c", workflow="Repo Assist", run="34151287423/2",
         original=[("Model-service request", "passes on re-execution", "passed")],
         local=["GitHub MCP", "repository read", "HTTP 401"],
         boundary=["report_incomplete", "accepted", "process exit 0"],
         trace_local=["GitHub MCP", "repository reads", "HTTP 401"],
         trace_boundary=["report_incomplete", "accepted", "process exit 0"], job="Agent"),
]


class SVG:
    def __init__(self, height: float, title: str):
        self.h = height
        self.parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
            f'width="5.147in" height="{height/72:.6f}in" viewBox="0 0 {W:.3f} {height:.3f}">',
            f'<title>{html.escape(title)}</title>',
            '<desc>Three frozen RQ3 case traces; blue outlined areas mark the observed error-handling boundary.</desc>',
        ]

    def add(self, s: str): self.parts.append(s)
    def layer(self, ident: str, name: str):
        self.add(f'<g id="{ident}" inkscape:groupmode="layer" inkscape:label="{html.escape(name)}">')
    def group(self, ident: str): self.add(f'<g id="{ident}">')
    def end(self): self.add('</g>')
    def rect(self, x, y, w, h, fill="none", stroke="none", sw=.7, rx=0, dash=""):
        self.add(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
                 f'rx="{rx:.2f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw:.2f}"'
                 + (f' stroke-dasharray="{dash}"' if dash else '') + '/>')
    def line(self, x1, y1, x2, y2, stroke=None, sw=.7, dash=""):
        self.add(f'<path d="M {x1:.2f},{y1:.2f} L {x2:.2f},{y2:.2f}" fill="none" '
                 f'stroke="{stroke or COL["line"]}" stroke-width="{sw:.2f}"'
                 + (f' stroke-dasharray="{dash}"' if dash else '') + '/>')
    def text(self, x, y, s, size=7.6, color=None, weight=400, anchor="start", family="Arial, Helvetica, sans-serif"):
        self.add(f'<text x="{x:.2f}" y="{y:.2f}" font-family="{family}" font-size="{size:.2f}" '
                 f'font-weight="{weight}" fill="{color or COL["ink"]}" text-anchor="{anchor}" '
                 f'xml:space="preserve">{html.escape(s)}</text>')
    def h_arrow(self, x1, x2, y, color=None, sw=.85):
        c = color or COL["gray"]
        self.line(x1,y,x2-3,y,c,sw)
        self.add(f'<path d="M {x2-3:.2f},{y-2.1:.2f} L {x2:.2f},{y:.2f} L {x2-3:.2f},{y+2.1:.2f}" '
                 f'fill="none" stroke="{c}" stroke-width="{sw:.2f}" stroke-linecap="round" stroke-linejoin="round"/>')
    def v_arrow(self, x, y1, y2, color=None, sw=.85):
        c = color or COL["gray"]
        self.line(x,y1,x,y2-3,c,sw)
        self.add(f'<path d="M {x-2.1:.2f},{y2-3:.2f} L {x:.2f},{y2:.2f} L {x+2.1:.2f},{y2-3:.2f}" '
                 f'fill="none" stroke="{c}" stroke-width="{sw:.2f}" stroke-linecap="round" stroke-linejoin="round"/>')
    def status(self,x,y,kind,r=4.7):
        if kind == "passed":
            c=COL["teal"]
            self.add(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="white" stroke="{c}" stroke-width=".90"/>')
            self.add(f'<path d="M {x-2.3:.2f},{y:.2f} l 1.6,1.7 3.4,-3.8" fill="none" stroke="{c}" stroke-width="1.05" stroke-linecap="round" stroke-linejoin="round"/>')
        elif kind == "untested":
            c=COL["gray"]
            self.add(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="white" stroke="{c}" stroke-width=".85" stroke-dasharray="2,1.5"/>')
            self.line(x-2.1,y,x+2.1,y,c,.8)
        else:
            c=COL["orange"]
            self.add(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="white" stroke="{c}" stroke-width=".90"/>')
            self.line(x,y-2.4,x,y+.5,c,1)
            self.add(f'<circle cx="{x:.2f}" cy="{y+2.15:.2f}" r=".55" fill="{c}"/>')
    def finish(self):
        return '\n'.join(self.parts + ['</svg>']) + '\n'


def candidate_b() -> SVG:
    s=SVG(340, "Figure 5 candidate B: nested execution traces")
    xs=[7,128,249]
    pw=114.5
    s.layer("background", "01 Three case panels and runtime containers")
    s.rect(0,0,W,340,COL["white"])
    for x,c in zip(xs,CASES):
        s.rect(x,5,pw,329,COL["near_white"],COL["line"],.75,2)
        s.line(x+6,39,x+pw-6,39,COL["line"],.7)
        s.line(x+6,113,x+pw-6,113,COL["line"],.7)
        s.rect(x+6,120,pw-12,208,COL["white"],COL["line"],.85,2)
        s.rect(x+12,141,pw-24,158,COL["near_white"],COL["line"],.8,2)
    s.end()
    s.layer("connectors", "02 Local error to accepted outcome traces")
    for x,c in zip(xs,CASES):
        cx=x+pw/2
        s.v_arrow(cx,216,223,COL["orange"],.9)
        s.v_arrow(cx,266,274,COL["blue"],.9)
        s.v_arrow(cx,300,307,COL["gray"],.85)
    s.end()
    s.layer("original-objects", "03 Original failure objects and observed retest state")
    for x,c in zip(xs,CASES):
        s.group("original-"+c["id"])
        s.text(x+7,19,f'({c["panel"]})',8.9,COL["ink"],700)
        s.text(x+7,32,c["workflow"],7.4,COL["muted"])
        s.text(x+7,52,"ORIGINAL OBJECT",7.3,COL["muted"],700)
        if c["id"]=="S044":
            s.status(x+13,69,"untested",4.2)
            s.text(x+22,71,"PR create (403)",7.6)
            s.text(x+22,83,"not retested",7.6,COL["muted"],700)
            s.status(x+13,99,"error",4.2)
            s.text(x+22,98,"Issue create (410)",7.6)
            s.text(x+22,109,"persists",7.6,COL["orange"],700)
        elif c["id"]=="S031":
            s.status(x+13,73,"untested",4.2)
            s.text(x+22,70,"classic PAT type",7.6)
            s.text(x+22,84,"precheck rejected",7.6)
            s.text(x+22,101,"not retested",7.6,COL["muted"],700)
        else:
            s.text(x+22,70,"Model-service request",7.45)
            s.text(x+22,84,"previous HTTP 401",7.45,COL["muted"])
            s.status(x+13,99,"passed",4.2)
            s.text(x+22,103,"passes on re-execution",7.3,COL["teal"],700)
        s.end()
    s.end()
    s.layer("runtime-structure", "04 Nested workflow and job labels")
    for x,c in zip(xs,CASES):
        s.group("runtime-"+c["id"])
        s.text(x+13,134,"WORKFLOW RUN",7.3,COL["muted"],700)
        s.text(x+19,155,c["job"].upper()+" JOB",7.3,COL["muted"],700)
        s.end()
    s.end()
    s.layer("local-events", "05 Local errors inside job execution")
    for x,c in zip(xs,CASES):
        s.group("event-"+c["id"])
        s.rect(x+18,163,pw-36,53,COL["orange_pale"],COL["line"],.7,2)
        s.rect(x+18,163,2.5,53,COL["orange"])
        vals=c["trace_local"]
        if c["id"]=="S031":
            vals=["model stream", "missing", "finish_reason", "process exit 1"]
            positions=(174,185,196,208)
        else:
            positions=(179,193,207)
        for yy,t in zip(positions,vals):
            is_error=("401" in t or "410" in t or "exit 1" in t)
            s.text(x+25,yy,t,7.45,COL["orange"] if is_error else COL["ink"],700 if is_error else 400)
        s.end()
    s.end()
    s.layer("handling", "06 Blue observed handling boundaries")
    for x,c in zip(xs,CASES):
        s.group("boundary-"+c["id"])
        s.rect(x+18,224,pw-36,42,COL["blue_pale"],COL["blue"],1.1,2)
        ys=(238,249,260) if c["id"] in ("S031","S016") else (242,256)
        for yy,t in zip(ys,c["trace_boundary"]):
            last=(t==c["trace_boundary"][-1])
            s.text(x+24,yy,t,7.4,COL["blue"] if last else COL["ink"],700 if last else 400)
        s.end()
    s.end()
    s.layer("outcomes", "07 Job and workflow conclusions")
    for x,c in zip(xs,CASES):
        s.group("outcome-"+c["id"])
        s.status(x+25,283,"passed",4.1)
        s.text(x+35,281,c["job"]+" job",7.45)
        s.text(x+35,293,"success",7.45,COL["ink"],700)
        s.status(x+25,317,"passed",4.1)
        s.text(x+35,319,"Workflow success",7.45,COL["ink"],700)
        s.end()
    s.end()
    return s


def render(root, output):
    endings = {r["sample_id"]:r for r in read_csv(root/"data/rq3_endings.csv")}
    recorded = json.loads((root/"evidence/auxiliary_records.json").read_text())
    expected = {
        "S044":("partial","persists","M2;M4"),
        "S031":("no","not_exercised","M2;M4"),
        "S016":("yes","resolved_in_observed_run","M1;M4"),
    }
    for panel in CASES:
        case = panel["id"]
        ending=endings[case]
        actual_ids = ending["next_success_run_id"] + "/" + ending["next_success_final_attempt"]
        labels=tuple(ending[key] for key in ("final_failure_path_exercised","final_failure_resolution","final_ending_path_codes"))
        job=recorded[case]["roles"]["next_success"]
        if (actual_ids!=panel["run"] or labels!=expected[case] or job["observed_workflow_conclusion"]!="success" or
                job["observed_job_conclusions"].get(panel["job"].lower())!="success"):
            raise ValueError(f"Figure 6 panel differs from frozen case {case}")
    path=output/"RQ3_error_propagation.svg"
    path.write_text(candidate_b().finish(),encoding="utf-8")
    return path
