"""Original frozen screening, streak, and Attempt SQL with portable file inputs."""

from pathlib import Path
import duckdb
from source import START, END, REVISION

def prepare(con, cohort):
    con.execute("CREATE TEMP TABLE cohort AS SELECT * FROM read_parquet(?)", [str(cohort)])
    con.execute("""CREATE TEMP TABLE decisive AS SELECT * FROM cohort
        WHERE conclusion IN ('success','failure','startup_failure')""")
    con.execute("""CREATE TEMP TABLE eligible AS SELECT d.* FROM decisive d JOIN (
        SELECT repo_id,workflow_path FROM decisive GROUP BY 1,2 HAVING count(*)>=2
    ) e USING (repo_id,workflow_path)""")


def metric(con: duckdb.DuckDBPyConnection, table: str) -> dict:
    q = f"""SELECT count(*) runs,count(DISTINCT (repo_id,workflow_path)) workflows,
       count(DISTINCT repo_id) repositories,
       count(*) FILTER(WHERE is_fork) fork_runs,
       count(*) FILTER(WHERE stars>=100) stars100_runs,
       count(DISTINCT event) trigger_types
       FROM {table}"""
    cur = con.execute(q)
    return dict(zip((x[0] for x in cur.description), cur.fetchone()))


def streaks(con: duckdb.DuckDBPyConnection, source: str, order_col: str,
            tie_col: str, label: str) -> dict:
    # The decisive sequence ignores inconclusive statuses. A failure block is
    # bounded when observed success occurs on both sides inside the window.
    con.execute(f"""CREATE OR REPLACE TEMP TABLE seq AS
      SELECT repo_id,workflow_path,run_id,conclusion,{order_col} AS event_time,
             row_number() OVER(PARTITION BY repo_id,workflow_path
                               ORDER BY {order_col},{tie_col}) AS pos,
             count(*) OVER(PARTITION BY repo_id,workflow_path) AS total,
             sum(CASE WHEN conclusion='success' THEN 1 ELSE 0 END) OVER(
               PARTITION BY repo_id,workflow_path ORDER BY {order_col},{tie_col}
               ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS block
      FROM {source}""")
    con.execute("""CREATE OR REPLACE TEMP TABLE segments AS
      WITH grouped AS (SELECT repo_id,workflow_path,block,COUNT(*) AS length,
             MIN(pos) AS first_pos,MAX(pos) AS last_pos,MAX(total) AS total,
             MIN(event_time) AS first_time,MAX(event_time) AS last_time,
             date_diff('second',MIN(event_time)::TIMESTAMP,
                              MAX(event_time)::TIMESTAMP) AS span_seconds
      FROM seq WHERE conclusion IN ('failure','startup_failure')
      GROUP BY 1,2,3)
      SELECT g.*,CASE WHEN n.conclusion='success' THEN
          date_diff('second',g.first_time::TIMESTAMP,n.event_time::TIMESTAMP)
          ELSE NULL END AS resolution_seconds
      FROM grouped g LEFT JOIN seq n ON g.repo_id=n.repo_id
        AND g.workflow_path=n.workflow_path AND n.pos=g.last_pos+1""")
    cur = con.execute("""SELECT count(*) eligible_workflows,
      count(*) FILTER(WHERE has_cwf) cwf_workflows
      FROM (SELECT repo_id,workflow_path,bool_or(length>=2) has_cwf
            FROM segments GROUP BY 1,2)""")
    wf_with_failure, cwf = cur.fetchone()
    denominator = con.execute(f"SELECT count(DISTINCT (repo_id,workflow_path)) FROM {source}").fetchone()[0]
    summary = {"label": label, "workflows": denominator,
               "workflows_with_any_failure": wf_with_failure,
               "cwf_workflows": cwf, "cwf_fraction": cwf / denominator if denominator else None}
    for where, key in (("length>=2", "cwf_segments"), ("TRUE", "all_failure_segments")):
        cur = con.execute(f"""SELECT
          CASE WHEN first_pos=1 AND last_pos=total THEN 'both_edges'
               WHEN first_pos=1 THEN 'left'
               WHEN last_pos=total THEN 'right' ELSE 'complete' END AS boundary,
          count(*) segments,sum(length) failure_events,
          min(length) min_length,median(length) median_length,
          quantile_cont(length,0.9) p90_length,max(length) max_length,
          median(span_seconds) median_span_seconds,
          quantile_cont(span_seconds,0.9) p90_span_seconds,
          max(span_seconds) max_span_seconds,
          median(resolution_seconds) median_resolution_seconds
          FROM segments WHERE {where} GROUP BY 1 ORDER BY 1""")
        fields = [x[0] for x in cur.description]
        summary[key] = [dict(zip(fields, row)) for row in cur.fetchall()]
    return summary


def attempts(con: duckdb.DuckDBPyConnection, history: Path) -> dict:
    con.execute("CREATE TEMP TABLE api_attempts AS SELECT * FROM read_parquet(?)", [str(history)])
    con.execute("""CREATE TEMP TABLE multi AS SELECT * FROM cohort WHERE run_attempts>1""")
    con.execute("""CREATE TEMP TABLE expected AS
      SELECT m.repo_id,m.run_id,m.workflow_path,m.run_attempts,
             range AS attempt
      FROM multi m,range(1,m.run_attempts)""")
    cur = con.execute("""SELECT count(DISTINCT (repo_id,run_id)) multi_runs,
      count(*) earlier_attempts FROM expected""")
    multi_runs, expected = cur.fetchone()
    con.execute("""CREATE TEMP TABLE verified AS
      SELECT e.*,a.conclusion,a.run_started_at,a.api_status,
             a.observed_sha AS api_head_sha,
             CASE WHEN a.api_status='ok' AND a.conclusion IS NOT NULL
                       AND a.run_started_at IS NOT NULL
                       AND a.observed_sha=a.expected_sha THEN TRUE ELSE FALSE END AS valid
      FROM expected e LEFT JOIN api_attempts a USING(repo_id,run_id,attempt)""")
    cur = con.execute("""SELECT count(*) FILTER(WHERE valid),
      count(DISTINCT (repo_id,run_id)) FILTER(WHERE valid),
      count(*) FILTER(WHERE api_status IS NULL),
      count(*) FILTER(WHERE api_status IS NOT NULL AND NOT valid),
      count(*) FILTER(WHERE run_started_at > ?) FROM verified""", [END])
    valid, runs_with_valid, missing, invalid, postboundary_earlier = cur.fetchone()
    # Complete at the workflow level: no declared earlier attempt is missing;
    # final attempt has an actual start time, and no attempt starts later than
    # the frozen boundary. This prevents unequal observation windows.
    con.execute("""CREATE TEMP TABLE complete_multi AS
      SELECT m.repo_id,m.workflow_path,m.run_id
      FROM multi m LEFT JOIN verified v USING(repo_id,run_id)
      GROUP BY m.repo_id,m.workflow_path,m.run_id,m.run_attempts,m.final_started_at,m.conclusion
      HAVING count(*)=max(m.run_attempts)-1 AND bool_and(v.valid)
        AND (m.conclusion NOT IN ('success','failure','startup_failure')
          OR (m.final_started_at IS NOT NULL AND m.final_started_at<=?))
        AND bool_and(v.run_started_at>=? AND v.run_started_at<=?)""", [END, START, END])
    con.execute("""CREATE TEMP TABLE complete_workflows AS
      SELECT e.repo_id,e.workflow_path FROM cohort e
      LEFT JOIN multi m USING(repo_id,workflow_path,run_id)
      LEFT JOIN complete_multi cm USING(repo_id,workflow_path,run_id)
      GROUP BY e.repo_id,e.workflow_path
      HAVING count(*) FILTER(WHERE m.run_id IS NOT NULL AND cm.run_id IS NULL)=0
        AND count(*) FILTER(WHERE e.conclusion IN
            ('success','failure','startup_failure')
            AND (e.final_started_at IS NULL OR e.final_started_at>?))=0
        AND count(*) FILTER(WHERE e.conclusion IN
            ('success','failure','startup_failure'))>=2""", [END])
    con.execute("""CREATE TEMP TABLE paired_runs AS
      SELECT e.* FROM eligible e JOIN complete_workflows USING(repo_id,workflow_path)""")
    con.execute("""CREATE TEMP TABLE paired_all_runs AS
      SELECT c.* FROM cohort c JOIN complete_workflows USING(repo_id,workflow_path)""")
    con.execute("""CREATE TEMP TABLE paired_attempts AS
      SELECT repo_id,workflow_path,run_id,run_attempts AS attempt,
             conclusion,final_started_at AS started_at FROM paired_all_runs
      UNION ALL
      SELECT v.repo_id,v.workflow_path,v.run_id,v.attempt,
             v.conclusion,v.run_started_at FROM verified v
      JOIN paired_all_runs p USING(repo_id,workflow_path,run_id)
      WHERE v.valid""")
    con.execute("""CREATE TEMP TABLE decisive_attempts AS SELECT * FROM paired_attempts
      WHERE conclusion IN ('success','failure','startup_failure')
        AND started_at>=? AND started_at<=?""", [START, END])
    summary = {"multi_runs_in_cohort": multi_runs,
      "expected_earlier_attempts": expected,
      "verified_earlier_attempts": valid,
      "runs_with_verified_earlier_attempt": runs_with_valid,
      "missing_cache_rows": missing,"invalid_cached_rows": invalid,
      "earlier_attempts_after_boundary": postboundary_earlier,
      "complete_multi_runs": con.execute("SELECT count(*) FROM complete_multi").fetchone()[0],
      "complete_workflows": con.execute("SELECT count(*) FROM complete_workflows").fetchone()[0],
      "paired_runs": con.execute("SELECT count(*) FROM paired_runs").fetchone()[0],
      "paired_all_runs": con.execute("SELECT count(*) FROM paired_all_runs").fetchone()[0],
      "paired_decisive_attempts": con.execute("SELECT count(*) FROM decisive_attempts").fetchone()[0]}
    summary["cache_status"] = con.execute("""SELECT coalesce(api_status,'not_cached'),count(*)
      FROM verified GROUP BY 1 ORDER BY 2 DESC""").fetchall()
    summary["run_level"] = streaks(con,"paired_runs","created_at","run_id","paired_run")
    con.execute("""CREATE TEMP TABLE run_cwf AS
      SELECT DISTINCT repo_id,workflow_path FROM segments WHERE length>=2""")
    summary["attempt_level"] = streaks(con,"decisive_attempts","started_at","run_id,attempt","paired_attempt")
    con.execute("""CREATE TEMP TABLE attempt_cwf AS
      SELECT DISTINCT repo_id,workflow_path FROM segments WHERE length>=2""")
    summary["workflow_classification"] = dict(zip(
      ("both_cwf","run_only_cwf","attempt_only_cwf"),
      con.execute("""SELECT count(*) FILTER(WHERE r.repo_id IS NOT NULL AND a.repo_id IS NOT NULL),
        count(*) FILTER(WHERE r.repo_id IS NOT NULL AND a.repo_id IS NULL),
        count(*) FILTER(WHERE r.repo_id IS NULL AND a.repo_id IS NOT NULL)
        FROM complete_workflows w LEFT JOIN run_cwf r USING(repo_id,workflow_path)
        LEFT JOIN attempt_cwf a USING(repo_id,workflow_path)""").fetchone()))
    return summary


def summarize(con, release_counts, history):
    counts = {"release_revision": REVISION,"window_start_utc": START,
      "window_end_utc": END,"cohort":metric(con,"cohort"),
      "decisive":metric(con,"decisive"),"eligible":metric(con,"eligible")}
    counts["release"] = release_counts
    for source,name in (("cohort","stars100_cohort"),("decisive","stars100_decisive"),
                        ("eligible","stars100_eligible")):
        counts[name] = metric(con,f"(SELECT * FROM {source} WHERE stars>=100)")
    counts["snapshot_timing"] = dict(zip(
      ("decisive_final_started_after_boundary","decisive_final_start_missing"),
      con.execute("""SELECT count(*) FILTER(WHERE final_started_at>?),
        count(*) FILTER(WHERE final_started_at IS NULL) FROM decisive""",[END]).fetchone()))
    counts["nondecisive_by_conclusion"] = con.execute("""SELECT coalesce(conclusion,'<null>'),count(*)
      FROM cohort WHERE conclusion NOT IN ('success','failure','startup_failure')
      OR conclusion IS NULL GROUP BY 1 ORDER BY 2 DESC""").fetchall()
    counts["eligible_by_conclusion"] = con.execute("""SELECT conclusion,count(*)
      FROM eligible GROUP BY 1 ORDER BY 1""").fetchall()
    counts["main"] = streaks(con,"eligible","created_at","run_id","all_repositories")
    con.execute("CREATE TEMP TABLE stars_100 AS SELECT * FROM eligible WHERE stars>=100")
    counts["stars_100"] = streaks(con,"stars_100","created_at","run_id","stars_at_least_100")
    counts["attempt_robustness"] = attempts(con, history)
    return counts
