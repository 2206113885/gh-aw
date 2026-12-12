"""Replay the frozen RQ2 sample and aggregate the recorded RQ2/RQ3 judgments."""

from collections import Counter, defaultdict
import csv
from datetime import datetime
import json
import random
from statistics import median

from rq1 import write_csv
from screening import streaks
from source import END

STRATA = ["nonfork_has_success", "fork_has_success",
          "nonfork_always_failed", "fork_always_failed"]
SHORT = dict(zip(STRATA, ["N-S", "F-S", "N-A", "F-A"]))
NEW = [
    "NEW:model_service_rate_limit",
    "NEW:workflow_inference_budget_exhausted",
    "NEW:artifact_contract_violation",
    "NEW:workflow_policy_gate",
]
STATES = ["not_exercised", "resolved_in_observed_run", "persists", "insufficient_evidence"]
AGENT = ["executed_successfully", "executed_with_problem", "not_executed"]
MODES = ["M1", "M2", "M3", "M4", "UNDETERMINED"]


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def labels(value):
    return frozenset(label.strip() for label in value.split(";") if label.strip())


def grouped(rows, key):
    groups = defaultdict(list)
    for row in rows:
        groups[row[key]].append(row)
    return groups


def records(con, sql):
    cursor = con.execute(sql)
    names = [d[0] for d in cursor.description]
    return [dict(zip(names, row)) for row in cursor.fetchall()]


def sample_frame(con, samples, annotations):
    streaks(con, "eligible", "created_at", "run_id", "sampling_frame")
    frame = records(con, """
        WITH logged_failures AS (
            SELECT s.repo_id,s.workflow_path,s.block,
                   min(s.pos) AS early_pos,max(s.pos) AS late_pos,count(*) AS logged
            FROM seq s JOIN eligible e USING(repo_id,workflow_path,run_id)
            WHERE e.final_log AND s.conclusion IN ('failure','startup_failure')
            GROUP BY 1,2,3 HAVING count(*)>=2
        )
        SELECT g.repo_id,g.workflow_path,g.block,g.length,g.span_seconds,
               CASE WHEN g.first_pos=1 AND g.last_pos=g.total THEN 'both_edges'
                    WHEN g.first_pos=1 THEN 'left'
                    WHEN g.last_pos=g.total THEN 'right'
                    ELSE 'complete' END AS boundary,
               e.run_id AS early_run,er.run_attempts AS early_attempt,
               l.run_id AS late_run,lr.run_attempts AS late_attempt,
               e.pos-g.first_pos+1 AS early_position,l.pos-g.first_pos+1 AS late_position,
               final.run_id AS actual_last_run,success.run_id AS success_run,
               sr.run_attempts AS success_attempt,
               (CASE WHEN er.is_fork THEN 'fork' ELSE 'nonfork' END) || '_' ||
                 (CASE WHEN g.first_pos=1 AND g.last_pos=g.total THEN 'always_failed'
                  ELSE 'has_success' END) AS stratum
        FROM logged_failures f JOIN segments g USING(repo_id,workflow_path,block)
        JOIN seq e ON e.repo_id=g.repo_id AND e.workflow_path=g.workflow_path AND e.pos=f.early_pos
        JOIN seq l ON l.repo_id=g.repo_id AND l.workflow_path=g.workflow_path AND l.pos=f.late_pos
        JOIN seq final ON final.repo_id=g.repo_id AND final.workflow_path=g.workflow_path AND final.pos=g.last_pos
        LEFT JOIN seq success ON success.repo_id=g.repo_id AND success.workflow_path=g.workflow_path
             AND success.pos=g.last_pos+1 AND success.conclusion='success'
        JOIN eligible er ON er.repo_id=g.repo_id AND er.run_id=e.run_id
        JOIN eligible lr ON lr.repo_id=g.repo_id AND lr.run_id=l.run_id
        LEFT JOIN eligible sr ON sr.repo_id=g.repo_id AND sr.run_id=success.run_id
        ORDER BY g.repo_id,g.workflow_path,g.block
    """)
    groups = grouped(frame,"stratum")
    frozen = {row["sample_id"]:row for row in samples}
    run = {(r["sample_id"],r["role"]):r for r in annotations}
    rng = random.Random(42)
    selected = {}
    table = []
    for stratum in STRATA:
        by_repo = grouped(groups[stratum], "repo_id")
        chosen_repos = rng.sample(sorted(by_repo),25)
        endpoints = 0
        for repo_id in chosen_repos:
            row = rng.choice(by_repo[repo_id])
            case = f"S{len(selected)+1:03d}"
            row["sample_id"] = case
            saved = frozen[case]
            for key in ("repo_id","workflow_path","block","stratum","boundary","length",
                        "early_position","late_position"):
                if str(row[key]) != saved[key]:
                    raise ValueError(f"Sampling mismatch for {case} {key}")
            for role in ("early","late"):
                if (str(row[f"{role}_run"]),str(row[f"{role}_attempt"])) != (run[case,role]["run_id"],run[case,role]["attempt"]):
                    raise ValueError(f"Actual run or attempt differs for {case} {role}")
            row["endpoint"] = row["early_position"] == 1 and row["late_position"] == row["length"]
            endpoints += row["endpoint"]
            selected[case] = row
        table.append(dict(stratum=SHORT[stratum],candidate_streaks=len(groups[stratum]),
                          candidate_repositories=len(by_repo),endpoint_pairs=endpoints,fallback_pairs=25-endpoints))
    return selected, table


def agreement(annotations):
    groups = {coder:{r["sample_id"]:r for r in rows}
              for coder,rows in grouped(annotations,"coder").items()}
    a,b = groups["A"],groups["B"]
    if set(a)!=set(b) or len(a)!=100:
        raise ValueError("The two recorded coder inputs must cover the same 100 cases")
    dimensions = {
        "stage": [(a[i][f"{role}_stage"],b[i][f"{role}_stage"]) for i in a for role in ("early","late")],
        "unordered_cause_set": [(labels(a[i][f"{role}_category"]),labels(b[i][f"{role}_category"]))
                               for i in a for role in ("early","late")],
        "cross_run_relation": [(a[i]["relation"],b[i]["relation"]) for i in a],
    }
    result = {}
    for dimension,pairs in dimensions.items():
        left = Counter(a for a,_ in pairs)
        right = Counter(b for _,b in pairs)
        n = len(pairs)
        observed = sum(a==b for a,b in pairs)
        expected = sum(left[k]*right[k] for k in left)/n**2
        result[dimension] = dict(n=n,agreement_count=observed,expected_agreement=expected,
                                 kappa=(observed/n-expected)/(1-expected) if expected<1 else None)
    return result


def summarize_rq2(streaks_selected, samples, runs, by_coder, output):
    by_case = grouped(runs,"sample_id")
    relation = {r["sample_id"]:r["relation"] for r in samples}
    extensions=set(NEW)
    categories=Counter()
    stages=Counter()
    coded = {}
    for case,pair in by_case.items():
        if len(pair)!=2 or {r["role"] for r in pair}!={"early","late"}:
            raise ValueError(f"Expected exactly two coded failed runs for {case}")
        for r in pair:
            r["categories"]=labels(r["category"])
            r["stratum"]=streaks_selected[case]["stratum"]
            r["relation"]=relation[case]
            categories.update(r["categories"])
            stages.update([r["stage"]])
        coded[case]={r["role"]:r for r in pair}
    exact = {case for case,p in coded.items() if p["early"]["categories"]==p["late"]["categories"]}
    same = {case for case,rel in relation.items() if rel=="same_cause"}
    if not same<=exact:
        raise ValueError("A same-mechanism pair has different cause sets")
    profile_rows={}
    strata_rows = []
    for stratum in ["pooled",*STRATA]:
        subset=[r for r in runs if stratum=="pooled" or r["stratum"]==stratum]
        profile_rows[stratum] = {
            "n":len(subset),
            "cause":dict(Counter(c for r in subset for c in r["categories"])),
            "stage":dict(Counter(r["stage"] for r in subset)),
        }
        if stratum!="pooled":
            strata_rows.append(dict(stratum=SHORT[stratum],n=len(subset),
                w5=sum("W5" in r["categories"] for r in subset),
                w2=sum("W2" in r["categories"] for r in subset),
                activation=sum(r["stage"]=="activation" for r in subset),
                agent=sum(r["stage"]=="agent" for r in subset)))
    for filename,dimension,label in [("RQ2_category_distribution.csv","cause","category"),
                                      ("RQ2_stage_distribution.csv","stage","stage")]:
        write_csv(output/filename,[dict(stratum=key,**{label:code},runs=n)
                for key,row in profile_rows.items() for code,n in sorted(row[dimension].items())])
    table3 = [dict(category=code,runs=categories[code],
                   streaks=sum(any(code in r["categories"] for r in pair) for pair in by_case.values())) for code in NEW]
    # Each streak contributes once. A W5 recurrence requires W5 in both
    # selected runs and an independently coded same-cause relation.
    recurrence = {}
    for key, label in (*SHORT.items(), ("pooled", "All")):
        cases = [i for i in coded if key == "pooled" or streaks_selected[i]["stratum"] == key]
        recurring = [i for i in cases if i in same]
        both = sum(all("W5" in r["categories"] for r in by_case[i]) for i in recurring)
        recurrence[label] = [both, len(recurring) - both, len(cases) - len(recurring)]
    write_csv(output/"RQ2_recurrence.csv", [
        dict(stratum=label, recurring_both_w5=a, recurring_other=b, other_relations=c)
        for label, (a, b, c) in recurrence.items()
    ])
    comparisons={}
    for endpoint in (True,False):
        cases=[case for case,r in streaks_selected.items() if r["endpoint"]==endpoint]
        comparisons["endpoint" if endpoint else "fallback"] = dict(
            pairs=len(cases),same=sum(case in same for case in cases),
            w5_runs=sum("W5" in r["categories"] for case in cases for r in by_case[case]),
            runs=len(cases)*2,median_length=median(streaks_selected[case]["length"] for case in cases),
            no_success=sum(streaks_selected[case]["boundary"]=="both_edges" for case in cases))
    return dict(samples=len(samples),runs=len(runs),unique_repositories=len({r["repo_id"] for r in samples}),
            stage=stages,cause=categories,activation_w5=sum(r["stage"]=="activation" and "W5" in r["categories"] for r in runs),
            strata=strata_rows,profiles=profile_rows,recurrence=recurrence,extensions=table3,
            extension_affected_runs=sum(bool(r["categories"]&extensions) for r in runs),
            extension_affected_streaks=sum(any(r["categories"]&extensions for r in pair) for pair in by_case.values()),
            relation=Counter(relation.values()),same_and_both_w5=sum(all("W5" in r["categories"] for r in by_case[i]) for i in same),
            same_cause_sets=len(exact),same_cause_set_relations=Counter(relation[i] for i in exact),
            same_insufficient=sum(coded[i]["early"]["categories"]=={"INSUFFICIENT"} for i in exact),
            selections=comparisons,agreement=agreement(by_coder)),coded


def summarize_rq3(choices, coded, endings, auxiliary):
    expected = {i for i,r in choices.items() if r["success_run"] is not None}
    if expected != {r["sample_id"] for r in endings}:
        raise ValueError("The frozen RQ3 endings do not match the sampled subsequent successes")
    for r in endings:
        i=r["sample_id"]
        c=choices[i]
        last=coded[i]["late"]
        if c["actual_last_run"]!=c["late_run"] or (
            str(c["success_run"]),str(c["success_attempt"])) != (r["next_success_run_id"],r["next_success_final_attempt"]):
            raise ValueError(f"Run or attempt identity mismatch in shared RQ2/RQ3 case {i}")
        r["relation"]=last["relation"]
        r["stratum"]=c["stratum"]
        r["boundary"]=c["boundary"]
        r["late_activation_w5"]=last["stage"]=="activation" and "W5" in last["categories"]
        r["modes"]=labels(r["final_ending_path_codes"])
        r["state"]=r["final_failure_resolution"]
        r["agent"]=r["final_agent_execution"]
        r["outside_window"] = False
        for side in ("last_failure", "next_success"):
            role = auxiliary[i]["roles"][side]
            times = [role[k] for k in ("log_last_timestamp", "latest_job_completion") if role[k]]
            outside = any(datetime.fromisoformat(t) > datetime.fromisoformat(END) for t in times)
            if str(outside) != r[f"{side}_execution_evidence_after_window"]:
                raise ValueError(f"Execution-window status differs for {i} {side}")
            r["outside_window"] |= outside
    def summarize(subset):
        a=Counter(("same_cause" if r["relation"]=="same_cause" else "other_relations",r["state"]) for r in subset)
        b=Counter((r["agent"],r["state"]) for r in subset)
        counts=Counter(m for r in subset for m in r["modes"])
        return dict(cases=len(subset),operation=Counter(r["state"] for r in subset),
            agent=Counter(r["agent"] for r in subset),modes={m:counts[m] for m in MODES},
            by_relation=[[a[r,s] for s in STATES] for r in ("same_cause","other_relations")],
            by_agent=[[b[r,s] for s in STATES] for r in AGENT],
            overlapping_modes=sum(len(r["modes"])>1 for r in subset))
    same=[r for r in endings if r["relation"]=="same_cause"]
    untested=[r for r in same if r["state"]=="not_exercised"]
    activation=[r for r in endings if r["late_activation_w5"]]
    local=[r for r in endings if "M4" in r["modes"]]
    records_by_role=[r for case in auxiliary.values() for r in case["roles"].values()]
    return summarize(endings)|dict(
        both_rq_identity_rows=len(endings), strata=Counter(r["stratum"] for r in endings),
        boundary=Counter(r["boundary"] for r in endings),
        same_relation=summarize(same),same_untested=summarize(untested),
        activation_w5=summarize(activation), activation_w5_all_same=sum(r["relation"]=="same_cause" for r in activation),
        activation_w5_auth_replacement=sum({"M2b","M2c"} <= labels(r["final_m2_subtypes"]) for r in activation),
        m4_original_persistent=sum(r["state"]=="persists" for r in local),
        without_outside_window=summarize([r for r in endings if not r["outside_window"]]),
        outside_window_ids=[r["sample_id"] for r in endings if r["outside_window"]],
        historic_job_run_records=sum(r["attempt_record_status"]=="ok" and r["job_record_status"]=="ok" for r in records_by_role),
        historic_workflow_definitions=sum(r["workflow_at_head_status"]=="ok" for r in records_by_role),
        shared_last_failure_ids={r["sample_id"]:coded[r["sample_id"]]["late"]["run_id"] for r in endings},
    )


def analyze(con, data, evidence, output):
    samples=read_csv(data/"rq2_streaks.csv")
    runs=read_csv(data/"rq2_runs.csv")
    choices,table2=sample_frame(con,samples,runs)
    stats2,coded=summarize_rq2(choices,samples,runs,read_csv(data/"rq2_agreement_inputs.csv"),output)
    stats3=summarize_rq3(choices,coded,read_csv(data/"rq3_endings.csv"),
                         json.loads((evidence/"auxiliary_records.json").read_text()))
    return stats2|{"sampling":table2},stats3
