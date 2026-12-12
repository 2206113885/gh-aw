"""Collect the manuscript diagrams and draw Figures 4–8 from the analysis."""

import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

import matplotlib as mpl
mpl.use("Agg")
from matplotlib import font_manager, pyplot as plt

import figure_eight
import plot_rq1
import plot_rq2
import plot_rq3

DIAGRAMS = ("documentation-sync", "gh-aw-architecture", "study-flow")
PLOTS = ("RQ1_persistence", "RQ2_cause_stage_profiles", "RQ2_relations_credentials",
         "RQ3_cross_rq_states", "RQ3_error_propagation")


def find_font():
    name = "lmroman10-regular.otf"
    if "LMROMAN_FONT" in os.environ:
        choices = [Path(os.environ["LMROMAN_FONT"]).expanduser()]
    else:
        choices = [Path(f.fname) for f in font_manager.fontManager.ttflist
                   if Path(f.fname).name.lower() == name]
        if shutil.which("kpsewhich"):
            result = subprocess.run(["kpsewhich", name], capture_output=True, text=True)
            if result.returncode == 0:
                choices.append(Path(result.stdout.strip()))
        for cache in ("Library/Caches/TectonicProject.Tectonic", ".cache/Tectonic"):
            choices.extend((Path.home()/cache/"bundles/data").glob("*/" + name))
    for path in choices:
        if path.is_file() and font_manager.get_font(str(path)).postscript_name == "LMRoman10-Regular":
            return path.resolve()
    raise SystemExit(f"Set LMROMAN_FONT to the path of {name}, or use --statistics-only.")


def render(root, output, results):
    inkscape = shutil.which("inkscape")
    if not inkscape:
        raise SystemExit("Place Inkscape on PATH for PDF export, or use --statistics-only.")
    font = find_font()
    font_manager.fontManager.addfont(str(font))
    family = font_manager.FontProperties(fname=str(font)).get_name()
    figures = output/"figures"
    figures.mkdir(exist_ok=True)
    for name in DIAGRAMS:
        shutil.copyfile(root/"figures"/(name+".pdf"), figures/(name+".pdf"))

    r1, r2, r3 = (results[key] for key in ("rq1", "rq2", "rq3"))
    streaks = plot_rq1.read_streaks(output/"RQ1_segments.csv")
    profiles = plot_rq2.profiles(r2)
    plots = (
        lambda: plot_rq1.draw(streaks),
        lambda: plot_rq2.draw(plot_rq2.run_profile, profiles, 369),
        lambda: plot_rq2.draw(plot_rq2.recurrence, r2["recurrence"], 134),
        lambda: plot_rq3.draw(r3, font),
    )
    with TemporaryDirectory() as directory:
        work = Path(directory)
        fonts = work/"fonts"
        fonts.mkdir()
        shutil.copyfile(font, fonts/font.name)
        config = ET.Element("fontconfig")
        ET.SubElement(config, "dir").text = str(fonts)
        ET.SubElement(config, "cachedir").text = str(work/"cache")
        ET.ElementTree(config).write(work/"fonts.conf", encoding="utf-8", xml_declaration=True)
        env = dict(os.environ, FONTCONFIG_FILE=str(work/"fonts.conf"))
        style = {"font.family": family, "svg.fonttype": "none", "text.usetex": False,
                 "svg.hashsalt": "workflow-streaks", "figure.facecolor": "white"}
        for name, draw in zip(PLOTS[:-1], plots, strict=True):
            with mpl.rc_context(style):
                fig = draw()
                svg = work/(name+".svg")
                fig.savefig(svg, format="svg", metadata={"Date": None})
                plt.close(fig)
            subprocess.run([inkscape, str(svg), "--export-filename="+str(figures/(name+".pdf"))],
                           env=env, check=True)
        # Figure 8 uses the original sans-serif typeface.
        panel = figure_eight.render(root, work)
        subprocess.run([inkscape, str(panel), "--export-filename="+str(figures/(PLOTS[-1]+".pdf"))],
                       check=True)

    report = {
        "files": {str(i): name+".pdf" for i, name in enumerate(DIAGRAMS + PLOTS, 1)},
        "figure4": {key: r1[key] for key in ("complete_cwf_segments", "censored_cwf_segments")},
        "figure5": profiles,
        "figure6": {"columns": ["recurring_both_w5", "recurring_other", "other_relations"],
                    "counts": r2["recurrence"]},
        "figure7": {"states": plot_rq3.STATES, "by_relation": r3["by_relation"], "by_agent": r3["by_agent"]},
        "figure8_cases": [p["id"] for p in figure_eight.CASES],
    }
    (output/"figure-data.json").write_text(json.dumps(report, indent=2)+"\n")
