"""Regenerate the numerical figures and the accepted article diagrams."""

import json
import shutil
import subprocess

import numpy as np

import figure_numeric
import figure_six


def render(root, output, results):
    figures=output/"figures"
    figures.mkdir(exist_ok=True)
    architecture = figures/"gh-aw-architecture.svg"
    shutil.copyfile(root/"figures/gh-aw-architecture.svg",architecture)
    flow=figures/"study-flow.svg"
    shutil.copyfile(root/"figures/study-flow.svg",flow)
    r1=results["rq1"]
    r2=results["rq2"]
    r3=results["rq3"]
    # Verify the authored study-flow diagram against the rebuilt counts.
    values=[*results["screening"]["release"].values(),r1["eligible_workflows"],r1["eligible_runs"],
            r1["cwf_segments"],sum(r["candidate_streaks"] for r in r2["sampling"]),
            r2["samples"],r2["unique_repositories"],r2["runs"],r3["cases"],2*r3["cases"]]
    flow_svg=" ".join(flow.read_text().split())
    for value in values:
        if f"{value:,}" not in flow_svg:
            raise ValueError(f"Figure 2 does not display computed value {value}")
    for row in r2["sampling"]:
        selected = row["endpoint_pairs"]+row["fallback_pairs"]
        if f"{row['stratum']} {selected}" not in flow_svg:
            raise ValueError(f"Figure 2 stratum result differs: {row['stratum']}")
    p3=figure_numeric.persistence(output,figures)
    p4=figure_numeric.profiles(r2,figures)
    figure_numeric.success_layers(np.asarray(r3["by_relation"]),np.asarray(r3["by_agent"]),figures)
    panel=figure_six.render(root,figures)
    # SVG remains usable without a vector export tool.
    inkscape=shutil.which("inkscape")
    if inkscape:
        for graphic in (architecture,flow,panel):
            subprocess.run([inkscape,str(graphic),"--export-type=pdf",
                            f"--export-filename={graphic.with_suffix('.pdf')}"],check=True)
    report={"figure3":p3,"figure4":p4,"figure5":{"by_relation":r3["by_relation"],"by_agent":r3["by_agent"]},
            "figure6_cases":["S044","S031","S016"],
            "diagram_pdfs":sorted(p.name for p in figures.glob("*.pdf"))}
    (output/"figure-data.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n")
