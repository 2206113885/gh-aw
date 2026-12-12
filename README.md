# Does Success Mean Recovery? Replication package

This package reproduces the descriptive analyses for consecutive failures in GitHub Agentic Workflows. It covers the cohort, the selected failure pairs, the 28 streak endings, Tables 1–4, and Figures 1–6.

The source is [GH-AWTrace at revision f50c109e3ebd832169f1035079943afe23c30dd7](https://huggingface.co/datasets/jaykay9999/GHAWTrace/tree/f50c109e3ebd832169f1035079943afe23c30dd7). The analytical window is the closed UTC interval from 2026-06-23 20:38:22 to 2026-09-21 20:38:22. These second-level endpoints are the study's reconstruction from the fixed release. The dataset card gives calendar dates.

## Run the analysis offline

Use CPython 3.14. The clean check used CPython 3.14.7. Dependency versions are pinned in `requirements.txt`. Inkscape is optional and exports PDFs for the two schematic SVGs and Figure 6. Figures 3–5 are produced by Matplotlib. The figures use Arial when present and a bundled Matplotlib fallback otherwise.

Set up a virtual environment from the package root.

```sh
python3.14 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python reproduce.py --output results
```

The command builds the cohort from the compact window projection, checks historical Attempt completeness, reruns the seed-42 repository-first sampling, verifies selected Run IDs and actual Attempts, aggregates the stored labels, computes the three reported agreement metrics, and tests the outputs. Use `--statistics-only` to skip vector rendering. On a clean machine, allow a few minutes for dependencies and rendering. DuckDB limits itself to four threads and a 4 GB buffer budget.

Output includes `statistics.json`, the regenerated table CSVs, the series for Figure 3, the Figure 4 profiles, `figure-data.json`, and `checks.json`. The latter records expected and observed values and the result for each check. The full-release row in the offline Table 1 comes from the source-count receipt. To recalculate it from release tables, run the raw-input route below.

## Rebuild from the pinned source

If metadata is already downloaded, give the directory that contains `tables/`. Only `repositories.parquet`, `workflows.parquet`, the 165 `runs/` shards, and `logs.parquet` are needed.

```sh
python reproduce.py --raw /path/to/ghawtrace --output rebuilt-results
```

To acquire those same metadata files from Hugging Face, supply a destination. The acquisition step checks exact SHA-256 and sizes against the pinned [source manifest](data/release-files.json). It uses public downloads and checks existing files before reusing them.

```sh
python reproduce.py --fetch source-metadata --output rebuilt-results
```

The metadata download is approximately 1.53 GB. The pinned release contains final workflow conclusions and log availability. The earlier Attempt conclusions used in the paper came from the study's historical caches. Both replay routes use the packaged scalar projection of those caches. The analysis makes no GitHub Actions API requests.

## Review the data and evidence

The CSVs use English labels and concise English summaries. Each RQ2 code has a one-to-one translation, including distinct labels proposed before adjudication. The hashes in [provenance](data/provenance.json) identify the original study inputs, not the translated CSVs.

| File | Unit and fields |
| --- | --- |
| `data/window_runs.parquet` | All 2,453,263 in-window rows. `repo_id` and exact `workflow_path` identify a workflow, and `run_id` identifies a run within that repository. `created_at` and `final_started_at` preserve UTC times. `conclusion`, `run_attempts`, `event`, `stars`, and `is_fork` are release fields. `final_log` marks a nonempty archive for the final Attempt. |
| `data/earlier_attempts.parquet` | One expected earlier Attempt per repository/run/Attempt key. Contains its recorded conclusion, start, retrieval status and observed/expected commit SHAs for identity validation. Missing values and failed responses are preserved. |
| `data/release_counts.json` and `data/release-files.json` | Verified full-release counts and the fixed source-file manifest. |
| `data/rq2_streaks.csv` | One sampled streak per Case ID. Repository, workflow and success-count `block` identify the streak. Stratum, boundary, length, early/late positions, final relation and decision basis are preserved. N/F are non-fork/fork. S/A are at least one/no in-window success. |
| `data/rq2_runs.csv` | Two adjudicated failures per Case ID. Role, Run ID, Attempt, primary stage, semicolon-separated category set, subtypes, and archived member/line pointers. |
| `data/rq2_agreement_inputs.csv` | Independent labels from coders A and B before adjudication. Each coder assigned a stage and cause set per run and a relation per pair. [Source hashes](data/provenance.json). |
| `data/rq3_endings.csv` | One ending per Case ID. The earlier run is the shared RQ2 late failure. The row gives the next success and exact Attempt, main-agent state, original-operation state, modes and subtypes, scope fields and window flags. Semicolon-separated ending codes may overlap. |
| `evidence/archive_members.csv` | Repository ID, Run ID, actual Attempt, relative TAR and ZIP member, and SHA-256 for the referenced ZIP. |
| `evidence/rq3_log_locations.csv` and `evidence/auxiliary_records.json` | Frozen log member ranges and minimal historical job/configuration observations. The role joins to the RQ2 late run or RQ3 success for the same Case ID. |
| `data/provenance.json` | Frozen input hashes, raw-source revision, historical cache precedence, annotation provenance, and accepted RQ3 label version. |

The [Case Evidence Index](evidence/cases.md) traces all 12 cases discussed in the manuscript. Click the fixed TAR, locate the listed ZIP member, and use the log filename and 1-based line coordinates. To check the archives locally, point the script to the downloaded release directory that includes `logs/`.

```sh
python reproduce.py --statistics-only --evidence-raw /path/to/ghawtrace --output evidence-check
```

A rerun Attempt and a harness retry are different levels. S024's early RQ2 failure is run 34881068410, Attempt 2. S016's next success is run 34151287423, Attempt 2. The package references the original public log archives and provides small, redacted summaries for historical records outside the released tables.

## Methods and rights

- [Analysis protocol](docs/analysis-protocol.md) covers cohort selection, streak definitions and sensitivity analyses.
- [RQ2 codebook](docs/rq2-codebook.md) covers sampling, failure stages, causes and pair relations.
- [RQ3 codebook](docs/rq3-codebook.md) covers operation recovery and streak ending modes.
- [Rights and privacy](docs/rights.md) describes the source terms and redactions.
