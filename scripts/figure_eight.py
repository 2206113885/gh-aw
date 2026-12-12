"""Check the four Figure 8 traces against the sampled endings and compile the artwork."""

import json
import os
import re
import shutil
import subprocess
from typing import NamedTuple

from qualitative import read_csv


class Trace(NamedTuple):
    run_attempt: str
    exercised: str
    state: str
    modes: str
    jobs: tuple[str, ...]


# Panel order. Each trace concerns the subsequent success, including its actual attempt.
CASES = {
    "S031": Trace("30577251349/1", "no", "not_exercised", "M2;M4", ("agent",)),
    "S010": Trace("30246420757/1", "no", "not_exercised", "M2;M4", ("agent", "detection")),
    "S044": Trace("30253409242/1", "partial", "persists", "M2;M4", ("conclusion",)),
    "S016": Trace("34151287423/2", "yes", "resolved_in_observed_run", "M1;M4", ("agent", "safe_outputs")),
}


def validate(root, source):
    panels = re.findall(r"^\\Case\{[^}]+\}\{([a-d])\}\{[^}]+\}\{(S\d{3})\}",
                        source.read_text(encoding="utf-8"), re.MULTILINE)
    if panels != list(zip("abcd", CASES, strict=True)):
        raise ValueError("Figure 8 panel labels or case order differ from the manuscript")

    endings = {r["sample_id"]: r for r in read_csv(root/"data/rq3_endings.csv")}
    records = json.loads((root/"evidence/auxiliary_records.json").read_text(encoding="utf-8"))
    for case, trace in CASES.items():
        row = endings[case]
        run = f"{row['success_run_id']}/{row['success_attempt']}"
        if (run != trace.run_attempt or row["operation_exercised"] != trace.exercised
                or row["operation_state"] != trace.state or row["ending_modes"] != trace.modes):
            raise ValueError(f"Figure 8 run, attempt or labels differ from frozen case {case}")
        record = records[case]["roles"]["next_success"]
        jobs = record["observed_job_conclusions"]
        if record["observed_workflow_conclusion"] != "success" or any(
                jobs.get(job) != "success" for job in trace.jobs):
            raise ValueError(f"Figure 8 job or workflow conclusions differ from frozen case {case}")


def render(root, work):
    source = root/"figures/RQ3_error_propagation.tex"
    validate(root, source)
    compiler = shutil.which("tectonic")
    if not compiler:
        raise SystemExit("Place Tectonic on PATH to compile Figure 8, or use --statistics-only.")
    tex = work/source.name
    shutil.copyfile(source, tex)
    # Use the manuscript build timestamp for reproducible PDF metadata.
    subprocess.run([compiler, tex.name], cwd=work, check=True,
                   env=dict(os.environ, SOURCE_DATE_EPOCH="1797033600"))
    return tex.with_suffix(".pdf")
