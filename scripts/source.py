"""Read and rebuild the fixed metadata projection used for RQ1–RQ3."""

import hashlib
import json
from pathlib import Path
import urllib.request

import duckdb

ROOT = Path(__file__).resolve().parents[1]
REVISION = "f50c109e3ebd832169f1035079943afe23c30dd7"
SOURCE = "https://huggingface.co/datasets/jaykay9999/GHAWTrace"
START = "2026-06-23T20:38:22Z"
END = "2026-09-21T20:38:22Z"
MANIFEST = ROOT / "data/release-files.json"


def connection():
    con = duckdb.connect()
    con.execute("SET threads=4")
    con.execute("SET memory_limit='4GB'")
    return con


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def raw_files():
    receipt = json.loads(MANIFEST.read_text())
    if receipt["revision"] != REVISION:
        raise ValueError("The source receipt is for a different dataset revision")
    return receipt["files"]


def verified(path, row):
    return path.is_file() and path.stat().st_size == row["bytes"] and sha256(path) == row["sha256"]


def fetch(root):
    """Fetch the four necessary metadata tables by pinned file hash."""
    for row in raw_files():
        path = root / row["path"]
        if verified(path, row):
            continue
        if path.exists():
            raise ValueError(f"Existing source file differs from fixed release: {path}")
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_name(path.name + ".partial")
        url = f"{SOURCE}/resolve/{REVISION}/{row['path']}"
        with urllib.request.urlopen(url, timeout=90) as response, temporary.open("wb") as out:
            for block in iter(lambda: response.read(1024 * 1024), b""):
                out.write(block)
        if not verified(temporary, row):
            raise ValueError(f"Downloaded source did not match the pinned hash: {path}")
        temporary.replace(path)
    print(f"Verified {len(raw_files())} metadata files at {REVISION}")


def rebuild(raw, output):
    """Join the fixed release and retain only the fields used by analysis."""
    entries = raw_files()
    for row in entries:
        if not verified(raw / row["path"], row):
            raise ValueError(f"Missing or changed pinned input: {raw / row['path']}")
    runs = [str(raw / row["path"]) for row in entries if row["path"].startswith("tables/runs/")]
    repositories = str(raw / "tables/repositories.parquet")
    workflows = str(raw / "tables/workflows.parquet")
    log_index = str(raw / "tables/logs.parquet")
    output.mkdir(parents=True, exist_ok=True)
    with connection() as con:
        counts = {}
        for name, source in [("repositories", repositories), ("workflows", workflows), ("runs", runs)]:
            counts[name] = con.execute("SELECT count(*) FROM read_parquet(?)", [source]).fetchone()[0]
        for name, source, key in [("repositories", repositories, "repo_id"), ("workflows", workflows, "(repo_id,path)"), ("runs", runs, "(repo_id,run_id)")]:
            distinct = con.execute(f"SELECT count(DISTINCT {key}) FROM read_parquet(?)", [source]).fetchone()[0]
            if distinct != counts[name]:
                raise ValueError(f"Duplicate study identity in the fixed {name} table")
        # This is the original screening join and UTC interval. A positive
        # index record for the snapshot attempt establishes nonempty logs.
        con.execute("""CREATE TEMP TABLE cohort AS
            WITH usable AS (
                SELECT DISTINCT repo_id,run_id,attempt
                FROM read_parquet(?) WHERE log_file_count > 0
            )
            SELECT r.repo_id,r.workflow_path,r.run_id,r.created_at,r.conclusion,
                   r.run_attempts,r.event,p.stars,p.is_fork,
                   json_extract_string(r.github_metadata_json,'$.run_started_at') AS final_started_at,
                   usable.run_id IS NOT NULL AS final_log
            FROM read_parquet(?) r
            JOIN read_parquet(?) p USING (repo_id)
            JOIN read_parquet(?) w ON r.repo_id=w.repo_id AND r.workflow_path=w.path
            LEFT JOIN usable ON r.repo_id=usable.repo_id AND r.run_id=usable.run_id
                 AND r.run_attempts=usable.attempt
            WHERE r.created_at BETWEEN ? AND ?
        """, [log_index, runs, repositories, workflows, START, END])
        export = output / "window_runs.parquet"
        con.execute("""COPY (SELECT * FROM cohort ORDER BY repo_id,workflow_path,created_at,run_id)
            TO ? (FORMAT PARQUET, COMPRESSION ZSTD, COMPRESSION_LEVEL 9, ROW_GROUP_SIZE 122880)""",
            [str(export)])
    (output / "release_counts.json").write_text(json.dumps(counts, indent=2) + "\n")
    return export
