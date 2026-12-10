"""Original frozen RQ1 descriptive analysis with portable output paths."""

from __future__ import annotations

import csv
import json
import math

import duckdb

from source import END, REVISION, START
from screening import streaks


def query_dicts(con: duckdb.DuckDBPyConnection, sql: str) -> list[dict]:
    cur = con.execute(sql)
    names = [d[0] for d in cur.description]
    return [dict(zip(names, row)) for row in cur.fetchall()]


def write_csv(path, rows: list[dict]) -> None:
    if not rows:
        raise ValueError(f"No rows for {path}")
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def details(con: duckdb.DuckDBPyConnection) -> None:
    # ``streaks`` creates seq and segments with exactly the frozen decisive
    # order/definition. Attach event metadata without rebuilding the sequence.
    con.execute("""CREATE TEMP TABLE segment_detail AS
      WITH seq_event AS (
        SELECT s.*,coalesce(e.event,'<null>') AS event
        FROM seq s JOIN eligible e USING(repo_id,workflow_path,run_id)
      ), trigger_counts AS (
        SELECT repo_id,workflow_path,block,
          count(DISTINCT event) AS distinct_triggers
        FROM seq_event WHERE conclusion IN ('failure','startup_failure')
        GROUP BY 1,2,3
      )
      SELECT g.*,CASE WHEN g.first_pos=1 AND g.last_pos=g.total THEN 'both_edges'
                    WHEN g.first_pos=1 THEN 'left'
                    WHEN g.last_pos=g.total THEN 'right'
                    ELSE 'complete' END AS boundary,
             se.event AS first_trigger,t.distinct_triggers
      FROM segments g JOIN seq_event se ON g.repo_id=se.repo_id
        AND g.workflow_path=se.workflow_path AND g.first_pos=se.pos
      JOIN trigger_counts t ON g.repo_id=t.repo_id
        AND g.workflow_path=t.workflow_path AND g.block=t.block""")
    con.execute("""CREATE TEMP TABLE workflow_detail AS
      SELECT repo_id,workflow_path,count(*) AS decisive_runs,
        count(*) FILTER(WHERE conclusion IN ('failure','startup_failure')) AS failed_runs,
        count(*) FILTER(WHERE conclusion='success') AS successful_runs,
        max(stars) AS stars,bool_or(is_fork) AS is_fork,
        date_diff('second',min(created_at)::TIMESTAMP,
                           max(created_at)::TIMESTAMP) AS observed_run_span_seconds
      FROM eligible GROUP BY 1,2""")


def segment_stats(con: duckdb.DuckDBPyConnection, where: str) -> dict:
    return query_dicts(con, f"""SELECT count(*) AS segments,
      sum(length) AS failed_runs,
      median(length) AS median_length,
      quantile_cont(length,0.9) AS p90_length,
      quantile_cont(length,0.99) AS p99_length,
      max(length) AS max_length,
      median(span_seconds) AS median_span_seconds,
      quantile_cont(span_seconds,0.9) AS p90_span_seconds,
      quantile_cont(span_seconds,0.99) AS p99_span_seconds,
      max(span_seconds) AS max_span_seconds,
      median(resolution_seconds) AS median_resolution_seconds,
      quantile_cont(resolution_seconds,0.9) AS p90_resolution_seconds,
      count(*) FILTER(WHERE span_seconds>86400) AS span_over_1d,
      count(*) FILTER(WHERE span_seconds>604800) AS span_over_7d,
      count(*) FILTER(WHERE resolution_seconds>86400) AS resolution_over_1d,
      count(*) FILTER(WHERE resolution_seconds>604800) AS resolution_over_7d
      FROM segment_detail WHERE {where}""")[0]


def summarize(con, output):
    baseline = streaks(con, "eligible", "created_at", "run_id", "rq1")
    details(con)

    all_failed = con.execute("SELECT sum(failed_runs) FROM workflow_detail").fetchone()[0]
    cwf_failed = con.execute(
        "SELECT sum(length) FROM segment_detail WHERE length>=2").fetchone()[0]
    all_segments = con.execute("SELECT count(*) FROM segment_detail").fetchone()[0]
    cwf_segments = con.execute(
        "SELECT count(*) FROM segment_detail WHERE length>=2").fetchone()[0]
    following_failed = all_failed - all_segments
    always = query_dicts(con, """SELECT count(*) AS workflows,
      sum(failed_runs) AS failed_runs,
      median(decisive_runs) AS median_runs,
      quantile_cont(decisive_runs,0.9) AS p90_runs,
      max(decisive_runs) AS max_runs,
      median(observed_run_span_seconds) AS median_observed_span_seconds
      FROM workflow_detail WHERE successful_runs=0""")[0]

    boundary = query_dicts(con, """SELECT boundary,count(*) AS segments,
      sum(length) AS failed_runs,
      median(length) AS median_length,
      quantile_cont(length,0.9) AS p90_length,
      quantile_cont(length,0.99) AS p99_length,
      max(length) AS max_length,
      median(span_seconds) AS median_span_seconds,
      quantile_cont(span_seconds,0.9) AS p90_span_seconds,
      quantile_cont(span_seconds,0.99) AS p99_span_seconds,
      max(span_seconds) AS max_span_seconds,
      median(resolution_seconds) AS median_resolution_seconds,
      quantile_cont(resolution_seconds,0.9) AS p90_resolution_seconds,
      max(resolution_seconds) AS max_resolution_seconds
      FROM segment_detail WHERE length>=2 GROUP BY boundary
      ORDER BY CASE boundary WHEN 'complete' THEN 1 WHEN 'left' THEN 2
                             WHEN 'right' THEN 3 ELSE 4 END""")
    length_bins = query_dicts(con, """SELECT
      CASE WHEN length=2 THEN '2' WHEN length=3 THEN '3'
           WHEN length BETWEEN 4 AND 9 THEN '4-9'
           WHEN length BETWEEN 10 AND 49 THEN '10-49'
           ELSE '50+' END AS length_bin,
      CASE WHEN boundary='complete' THEN 'complete' ELSE 'censored' END AS observation,
      count(*) AS segments,sum(length) AS failed_runs
      FROM segment_detail WHERE length>=2 GROUP BY 1,2 ORDER BY 1,2""")
    activity = query_dicts(con, """SELECT
      CASE WHEN w.decisive_runs=2 THEN '2' WHEN w.decisive_runs BETWEEN 3 AND 4 THEN '3-4'
           WHEN w.decisive_runs BETWEEN 5 AND 9 THEN '5-9'
           WHEN w.decisive_runs BETWEEN 10 AND 49 THEN '10-49' ELSE '50+' END AS run_bin,
      count(*) AS workflows,
      count(*) FILTER(WHERE s.cwf_count>0) AS cwf_workflows,
      count(*) FILTER(WHERE w.successful_runs=0) AS always_failed_workflows,
      sum(w.failed_runs) AS failed_runs
      FROM workflow_detail w LEFT JOIN (
        SELECT repo_id,workflow_path,count(*) AS cwf_count
        FROM segment_detail WHERE length>=2 GROUP BY 1,2
      ) s USING(repo_id,workflow_path)
      GROUP BY 1 ORDER BY CASE run_bin WHEN '2' THEN 1 WHEN '3-4' THEN 2
                                      WHEN '5-9' THEN 3 WHEN '10-49' THEN 4 ELSE 5 END""")
    trigger = query_dicts(con, """WITH event_runs AS (
      SELECT coalesce(e.event,'<null>') AS trigger,
        count(*) AS decisive_runs,
        count(*) FILTER(WHERE e.conclusion IN ('failure','startup_failure')) AS failed_runs,
        count(*) FILTER(WHERE e.conclusion IN ('failure','startup_failure')
                              AND g.length>=2) AS cwf_failed_runs,
        count(*) FILTER(WHERE e.conclusion IN ('failure','startup_failure')
                              AND s.pos>g.first_pos) AS following_failed_runs,
        count(DISTINCT (e.repo_id,e.workflow_path)) AS exposed_workflows
      FROM eligible e JOIN seq s USING(repo_id,workflow_path,run_id)
      LEFT JOIN segment_detail g ON s.repo_id=g.repo_id
        AND s.workflow_path=g.workflow_path AND s.block=g.block
        AND e.conclusion IN ('failure','startup_failure')
      GROUP BY 1
    ), event_segments AS (
      SELECT first_trigger AS trigger,
        count(*) AS cwf_segments,
        count(*) FILTER(WHERE boundary='complete') AS complete_segments,
        median(length) AS median_length,
        median(span_seconds) AS median_span_seconds,
        median(resolution_seconds) AS median_resolution_seconds,
        count(*) FILTER(WHERE distinct_triggers=1) AS single_trigger_segments
      FROM segment_detail WHERE length>=2 GROUP BY 1
    ) SELECT r.*,coalesce(s.cwf_segments,0) AS cwf_segments,
        coalesce(s.complete_segments,0) AS complete_segments,
        s.median_length,s.median_span_seconds,s.median_resolution_seconds,
        coalesce(s.single_trigger_segments,0) AS single_trigger_segments
      FROM event_runs r LEFT JOIN event_segments s USING(trigger)
      ORDER BY r.failed_runs DESC, r.trigger""")
    # A fixed hash selects one observed CWF per workflow, as in Stuck on Red's
    # one-per-workflow check, without random state or a new screening criterion.
    one_per_workflow = query_dicts(con, """WITH ranked AS (
      SELECT *,row_number() OVER(PARTITION BY repo_id,workflow_path
        ORDER BY hash(repo_id,workflow_path,block,20261128)) AS rn
      FROM segment_detail WHERE length>=2
    ) SELECT count(*) AS segments,median(length) AS median_length,
      median(span_seconds) AS median_span_seconds,
      count(*) FILTER(WHERE boundary='complete') AS complete_segments,
      median(resolution_seconds) AS median_complete_resolution_seconds
      FROM ranked WHERE rn=1""")[0]
    concentration = query_dicts(con, """WITH ranked AS (
      SELECT failed_runs,row_number() OVER(ORDER BY failed_runs DESC,repo_id,workflow_path) AS rn
      FROM workflow_detail
    ) SELECT sum(failed_runs) FILTER(WHERE rn<=?) AS top_1pct_failed_runs,
      max(failed_runs) AS max_failed_runs_per_workflow FROM ranked""".replace("?", str(math.ceil(baseline["workflows"] * .01))))[0]
    mixed = query_dicts(con, """SELECT count(*) AS multi_trigger_segments,
      count(*) FILTER(WHERE boundary='complete') AS complete_multi_trigger_segments
      FROM segment_detail WHERE length>=2 AND distinct_triggers>1""")[0]
    composition = query_dicts(con, """WITH wf AS (
      SELECT w.*,coalesce(s.cwf_segments,0) AS cwf_segments,
        coalesce(s.cwf_failed_runs,0) AS cwf_failed_runs
      FROM workflow_detail w LEFT JOIN (
        SELECT repo_id,workflow_path,count(*) AS cwf_segments,
          sum(length) AS cwf_failed_runs
        FROM segment_detail WHERE length>=2 GROUP BY 1,2
      ) s USING(repo_id,workflow_path)
    ) SELECT CASE WHEN stars>=100 THEN 'stars_100_plus'
                  WHEN stars IS NULL THEN 'stars_missing'
                  ELSE 'stars_below_100' END AS stars_group,
             is_fork,count(*) AS workflows,
             count(*) FILTER(WHERE cwf_segments>0) AS cwf_workflows,
             count(*) FILTER(WHERE successful_runs=0) AS always_failed_workflows,
             count(*) FILTER(WHERE failed_runs=0) AS only_success_workflows,
             count(*) FILTER(WHERE failed_runs>0 AND successful_runs>0) AS mixed_workflows,
             sum(failed_runs) AS failed_runs,
             sum(cwf_failed_runs) AS cwf_failed_runs
      FROM wf GROUP BY 1,2 ORDER BY 1,2""")
    outcome_mix = query_dicts(con, """WITH wf AS (
      SELECT w.*,coalesce(s.cwf_segments,0) AS cwf_segments,
        coalesce(s.cwf_failed_runs,0) AS cwf_failed_runs
      FROM workflow_detail w LEFT JOIN (
        SELECT repo_id,workflow_path,count(*) AS cwf_segments,
          sum(length) AS cwf_failed_runs
        FROM segment_detail WHERE length>=2 GROUP BY 1,2
      ) s USING(repo_id,workflow_path)
    ) SELECT CASE WHEN successful_runs=0 THEN 'only_failure'
                  WHEN failed_runs=0 THEN 'only_success'
                  ELSE 'mixed_success_failure' END AS observed_outcomes,
             count(*) AS workflows,
             count(*) FILTER(WHERE cwf_segments>0) AS cwf_workflows,
             sum(decisive_runs) AS decisive_runs,
             sum(failed_runs) AS failed_runs,
             sum(cwf_failed_runs) AS cwf_failed_runs
      FROM wf GROUP BY 1 ORDER BY 1""")
    always_trigger = query_dicts(con, """SELECT coalesce(e.event,'<null>') AS trigger,
      count(*) AS failed_runs,
      count(DISTINCT (e.repo_id,e.workflow_path)) AS workflows
      FROM eligible e JOIN workflow_detail w USING(repo_id,workflow_path)
      WHERE w.successful_runs=0 GROUP BY 1 ORDER BY failed_runs DESC,trigger""")

    # Repeat the new run-weighted quantities on the pre-specified Stars subset.
    con.execute("CREATE OR REPLACE TEMP TABLE stars_100 AS SELECT * FROM eligible WHERE stars>=100")
    high = streaks(con, "stars_100", "created_at", "run_id", "stars100_rq1")
    high_failed = con.execute("""SELECT count(*) FROM stars_100
      WHERE conclusion IN ('failure','startup_failure')""").fetchone()[0]
    high_cwf_failed = con.execute("""SELECT sum(length) FROM segments WHERE length>=2""").fetchone()[0]
    high_always = con.execute("""SELECT count(*) FROM (
      SELECT repo_id,workflow_path FROM stars_100 GROUP BY 1,2
      HAVING count(*) FILTER(WHERE conclusion='success')=0)""").fetchone()[0]

    stats = {
      "release_revision": REVISION,"window_start_utc": START,"window_end_utc": END,
      "eligible_workflows": baseline["workflows"],
      "eligible_runs": con.execute("SELECT count(*) FROM eligible").fetchone()[0],
      "workflows_with_any_failure": baseline["workflows_with_any_failure"],
      "cwf_workflows": baseline["cwf_workflows"],
      "cwf_workflow_fraction": baseline["cwf_fraction"],
      "failed_runs": all_failed,"cwf_failed_runs": cwf_failed,
      "cwf_failed_run_fraction": cwf_failed/all_failed,
      "following_failed_runs": following_failed,
      "following_failed_run_fraction": following_failed/all_failed,
      "all_failure_segments": all_segments,"cwf_segments": cwf_segments,
      "always_failed": always,
      "all_cwf_segments": segment_stats(con,"length>=2"),
      "complete_cwf_segments": segment_stats(con,"length>=2 AND boundary='complete'"),
      "censored_cwf_segments": segment_stats(con,"length>=2 AND boundary!='complete'"),
      "boundary": boundary,"length_bins": length_bins,"activity_bins": activity,
      "triggers": trigger,"mixed_trigger": mixed,
      "composition_by_stars_and_fork": composition,
      "observed_outcome_mix": outcome_mix,
      "always_failed_by_trigger": always_trigger,
      "one_per_workflow": one_per_workflow,
      "concentration": {**concentration,
        "top_1pct_workflows": math.ceil(baseline["workflows"]*.01),
        "top_1pct_fraction_of_failed_runs": concentration["top_1pct_failed_runs"]/all_failed},
      "stars_100": {"eligible_workflows":high["workflows"],
        "cwf_workflows":high["cwf_workflows"],"cwf_workflow_fraction":high["cwf_fraction"],
        "failed_runs":high_failed,"cwf_failed_runs":high_cwf_failed,
        "cwf_failed_run_fraction":high_cwf_failed/high_failed,
        "always_failed_workflows":high_always},
    }
    segments = query_dicts(con, """SELECT repo_id,workflow_path,block,boundary,
      length,span_seconds,resolution_seconds,first_trigger,distinct_triggers
      FROM segment_detail WHERE length>=2 ORDER BY repo_id,workflow_path,block""")
    # The Stars call replaces ``segments`` and ``seq`` but segment_detail is
    # materialized, so all exported rows remain from the full cohort.
    write_csv(output / "RQ1_segments.csv", segments)
    write_csv(output / "RQ1_triggers.csv", trigger)
    (output / "RQ1_statistics.json").write_text(
        json.dumps(stats,ensure_ascii=False,indent=2,default=str)+"\n")
    return stats
