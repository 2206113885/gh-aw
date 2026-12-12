# Does Success Mean Recovery?

Replication package for the study of consecutive failures in GitHub Agentic Workflows. It reproduces Tables 1–4 and Figures 1–8 from [GH-AWTrace](https://huggingface.co/datasets/jaykay9999/GHAWTrace/tree/f50c109e3ebd832169f1035079943afe23c30dd7) and the study annotations.

## Run locally

Use Python 3.14. For all eight PDFs, put Inkscape on PATH and install Latin Modern Roman 10 Regular. If font discovery fails, set `LMROMAN_FONT` to the full path of `lmroman10-regular.otf`. Figure 8 uses Arial or a system fallback.

```sh
python3.14 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python reproduce.py --output results
```

After setup, the analysis runs offline. Expect 212 checks in `results/checks.json`. Use `--statistics-only` to skip rendering and its system dependencies.

`results/figures/` contains the original vector diagrams (1–3), the plots computed from streaks, failure pairs and endings (4–7), and the case traces (8). See `results/figure-data.json` for the file map and counts. `results/RQ2_recurrence.csv` records the Figure 6 counts by stratum, counting each sampled pair once.

## Methods and evidence

- [Analysis protocol](docs/analysis-protocol.md) covers the cohort, failure streaks and sensitivity analyses.
- [RQ2](docs/rq2-codebook.md) covers sampling, failure pairs and agreement. [RQ3](docs/rq3-codebook.md) covers streak endings. Join the CSVs by `sample_id`. English labels preserve distinct pre-adjudication codes.
- [Case index](evidence/cases.md) links the logs. [Source hashes](data/provenance.json) identify original inputs before translation. See [rights and privacy](docs/rights.md).

## Optional source checks

Rebuild the cohort and Table 1 release counts from a directory containing `tables/`, or download the [pinned metadata](data/release-files.json) (about 1.53 GB). Both routes use the packaged earlier attempts.

```sh
python reproduce.py --raw /path/to/ghawtrace --output rebuilt-results
# Alternatively, download and rebuild
python reproduce.py --fetch source-metadata --output rebuilt-results
```

With the original `logs/` directory, verify the 37 ZIP archives and log references for the 12 cited cases.

```sh
python reproduce.py --statistics-only --evidence-raw /path/to/ghawtrace --output evidence-check
```
