"""Compare computed study results with the frozen manuscript and verify evidence IDs."""

from collections import defaultdict
import csv
import hashlib
import io
import json
import re
import tarfile
import zipfile

from qualitative import read_csv
from rq1 import write_csv
from source import REVISION


def verify(root, statistics, out):
    screen, rq1, rq2, rq3 = (statistics[k] for k in ("screening","rq1","rq2","rq3"))
    checks = []

    def check(name, actual, expected):
        checks.append(dict(check=name, observed=actual, manuscript_or_frozen_reference=expected, match=actual==expected))

    def fields(scope, observed, expected):
        for k,n in expected.items():
            check(f"{scope}: {k}",observed.get(k),n)

    def percentage(name, numerator, denominator, expected, digits=2):
        check(name,round(100*numerator/denominator,digits),expected)

    check("Fixed GH-AWTrace revision",screen["release_revision"],REVISION)
    check("Frozen UTC window",[screen["window_start_utc"],screen["window_end_utc"]],
          ["2026-06-23T20:38:22Z","2026-09-21T20:38:22Z"])
    # The first three figures are the manuscript artwork.
    for name, digest in {
        "documentation-sync.pdf": "e48f7dd8c9182b16d56bae2b1bfdb16fb4174b767c60c412a15a4890212c3f29",
        "gh-aw-architecture.pdf": "571fdca4d0dca89953503290358aea44aca740a2e7a8e83271788ff7f37fd6c7",
        "study-flow.pdf": "1c7b66dff8ab7e4bcc3959a9cce01832ba5c07b072e008228891b902616e0ebd",
    }.items():
        check(f"Diagram SHA-256: {name}", hashlib.sha256((root/"figures"/name).read_bytes()).hexdigest(), digest)
    table1=[]
    for name,columns in [
        ("release",[5051,25014,4112526]),("cohort",[2150,7812,2453263]),
        ("decisive",[1938,7114,732069]),("eligible",[1797,6414,731369])
    ]:
        row={key:screen[name][key] for key in ("repositories","workflows","runs")}
        fields(f"Table 1 {name}",row,dict(zip(row,columns)))
        table1.append({"stage":name}|row)
    write_csv(out/"table1-cohort.csv",table1)

    fields("RQ1",rq1,dict(eligible_workflows=6414,cwf_workflows=5355,cwf_segments=13085,
                          failed_runs=296094,cwf_failed_runs=285008))
    percentage("RQ1 workflow prevalence",rq1["cwf_workflows"],rq1["eligible_workflows"],83.49)
    percentage("RQ1 failure concentration",rq1["cwf_failed_runs"],rq1["failed_runs"],96.26)
    always=rq1["always_failed"]
    fields("RQ1 only failures",always,{"workflows":3780,"failed_runs":189487})
    percentage("RQ1 only-failure workflows",always["workflows"],rq1["eligible_workflows"],58.93)
    percentage("RQ1 failures in only-failure workflows",always["failed_runs"],rq1["failed_runs"],64.00)
    mixed=next(x for x in rq1["observed_outcome_mix"] if x["observed_outcomes"]=="mixed_success_failure")
    fields("RQ1 mixed workflows",mixed,{"workflows":2005,"cwf_workflows":1575,"failed_runs":106607,"cwf_failed_runs":95521})
    percentage("RQ1 mixed workflow prevalence",mixed["cwf_workflows"],mixed["workflows"],78.55)
    percentage("RQ1 mixed streak concentration",mixed["cwf_failed_runs"],mixed["failed_runs"],89.60)
    scheduled=next(x for x in rq1["triggers"] if x["trigger"]=="schedule")
    scheduled_always=next(x for x in rq1["always_failed_by_trigger"] if x["trigger"]=="schedule")
    percentage("RQ1 schedule fraction of failures",scheduled["failed_runs"],rq1["failed_runs"],75.40)
    percentage("RQ1 schedule failures in streaks",scheduled["cwf_failed_runs"],scheduled["failed_runs"],98.55)
    percentage("RQ1 scheduled failures from no-success workflows",scheduled_always["failed_runs"],scheduled["failed_runs"],80.08)
    high=rq1["stars_100"]
    fields("RQ1 high-star sensitivity",high,dict(eligible_workflows=889,cwf_workflows=663,failed_runs=54737,cwf_failed_runs=47292))
    high_profiles=[r for r in rq1["composition_by_stars_and_fork"] if r["stars_group"]=="stars_100_plus"]
    check("RQ1 high-star fork count",sum(r["workflows"] for r in high_profiles if r["is_fork"]),0)
    percentage("RQ1 high-star prevalence",high["cwf_workflows"],high["eligible_workflows"],74.58)
    percentage("RQ1 high-star failure concentration",high["cwf_failed_runs"],high["failed_runs"],86.40)
    paired=screen["attempt_robustness"]
    fields("RQ1 paired Attempt sensitivity",paired,dict(complete_workflows=6386,expected_earlier_attempts=32668,
                         verified_earlier_attempts=32630,invalid_cached_rows=38,missing_cache_rows=0))
    for name,count,pct in [("run_level",5329,83.45),("attempt_level",5354,83.84)]:
        check(f"RQ1 {name} streak workflows",paired[name]["cwf_workflows"],count)
        percentage(f"RQ1 {name} streak prevalence",paired[name]["cwf_workflows"],paired[name]["workflows"],pct)
    check("RQ1 Attempt classification transitions",paired["workflow_classification"],
          dict(both_cwf=5329,run_only_cwf=0,attempt_only_cwf=25))
    fields("Figure 4 pooled",rq1["all_cwf_segments"],dict(median_length=4,p90_length=55))
    fields("Figure 4 complete",rq1["complete_cwf_segments"],
           dict(segments=8136,failed_runs=60790,median_length=3,median_span_seconds=3312.5))
    truncated=rq1["censored_cwf_segments"]
    fields("Figure 4 window-truncated",truncated,dict(segments=4949,failed_runs=224218,median_length=13,median_span_seconds=2503841))
    percentage("RQ1 window-truncated streak share",truncated["segments"],rq1["cwf_segments"],37.82)
    percentage("RQ1 window-truncated share of streak failures",truncated["failed_runs"],rq1["cwf_failed_runs"],78.67)
    fields("RQ1 equal-workflow sensitivity",rq1["one_per_workflow"],dict(segments=5355,median_length=12,median_span_seconds=1811999))
    # Hash compares every input point for Figure 4 against the original CSV.
    expected=json.loads((root/"data/provenance.json").read_text())["original_sha256"]["rq1_segments"]
    check("Figure 4 full series SHA-256",hashlib.sha256((out/"RQ1_segments.csv").read_bytes()).hexdigest(),expected)

    fields("RQ2 sample",rq2,dict(samples=100,runs=200,unique_repositories=99))
    table2=rq2["sampling"]
    for row,values in zip(table2, [[4079,471,22,3],[524,79,19,6],[415,266,8,17],[2664,393,11,14]]):
        fields(f"Table 2 {row['stratum']}",row,dict(zip(
            ["candidate_streaks","candidate_repositories","endpoint_pairs","fallback_pairs"],values)))
    row={"stratum":"Total","candidate_streaks":sum(r["candidate_streaks"] for r in table2),
         "candidate_repositories":"","endpoint_pairs":sum(r["endpoint_pairs"] for r in table2),
         "fallback_pairs":sum(r["fallback_pairs"] for r in table2)}
    fields("Table 2 totals",row,dict(candidate_streaks=7682,endpoint_pairs=60,fallback_pairs=40))
    write_csv(out/"table2-sampling.csv",table2+[row])

    fields("Figure 5 stage",rq2["stage"],dict(pre_activation=10,activation=85,agent=95,detection=1,safe_outputs=5,conclusion=3,custom_job=1))
    fields("Figure 5 causes",rq2["cause"],dict(W5=114,W2=32,W4=24,W3=4,W8=2,INSUFFICIENT=8))
    percentage("RQ2 before main agent",rq2["stage"]["pre_activation"]+rq2["stage"]["activation"],rq2["runs"],47.5,1)
    for key,expected in {"W5":57,"W2":16,"W4":12}.items():
        percentage(f"RQ2 {key} share",rq2["cause"][key],rq2["runs"],expected)
    check("RQ2 Activation W5",rq2["activation_w5"],67)
    for row,values in zip(rq2["strata"],[[10,11,7,33],[30,8,24,23],[33,9,22,26],[41,4,32,13]]):
        fields(f"Figure 5 {row['stratum']}",row,dict(zip(("w5","w2","activation","agent"),values)))
    for label, expected in zip(("N-S", "F-S", "N-A", "F-A", "All"),
                               ([4, 12, 9], [13, 5, 7], [16, 5, 4], [19, 2, 4], [52, 24, 24]), strict=True):
        check(f"Figure 6 recurrence: {label}", rq2["recurrence"][label], expected)
    tab3=rq2["extensions"]
    for row,expected in zip(tab3,[[6,4],[4,3],[3,3],[7,4]]):
        fields(f"Table 3 {row['category']}",row,dict(runs=expected[0],streaks=expected[1]))
    write_csv(out/"table3-extensions.csv",tab3)
    fields("RQ2 open coding",rq2,dict(extension_affected_runs=20,extension_affected_streaks=14))
    fields("RQ2 cross-run relations",rq2["relation"],dict(same_cause=76,different_cause=21,related_changed_manifestation=2,unclear=1))
    fields("RQ2 recurring W5 and category sets",rq2,dict(same_and_both_w5=52,same_cause_sets=81,same_insufficient=2))
    fields("RQ2 matching sets by relation",rq2["same_cause_set_relations"],dict(same_cause=76,different_cause=3,related_changed_manifestation=1,unclear=1))
    percentage("RQ2 W5 in recurring pairs",rq2["same_and_both_w5"],rq2["relation"]["same_cause"],68.4,1)
    for group,expected in [("endpoint",(60,40,51,120,5,19,66.7,42.5)),("fallback",(40,36,63,80,36,31,90.0,78.8))]:
        row=rq2["selections"][group]
        fields(f"RQ2 {group} comparison",row,dict(zip(("pairs","same","w5_runs","runs","median_length","no_success"),expected)))
        percentage(f"RQ2 {group} recurrence",row["same"],row["pairs"],expected[6],1)
        percentage(f"RQ2 {group} credentials",row["w5_runs"],row["runs"],expected[7],1)
    for key,n,same,kappa in [("stage",200,197,0.975),("unordered_cause_set",200,187,0.901),("cross_run_relation",100,97,0.920)]:
        obs=rq2["agreement"][key]
        fields(f"RQ2 saved pre-adjudication records {key}",obs,dict(n=n,agreement_count=same))
        check(f"RQ2 printed kappa {key}",round(obs["kappa"],3),kappa)

    fields("RQ3 study design",rq3,dict(cases=28,both_rq_identity_rows=28,historic_job_run_records=54,historic_workflow_definitions=53))
    fields("Figure 3 follow-up strata",rq3["strata"],dict(nonfork_has_success=15,fork_has_success=13))
    fields("RQ3 boundaries",rq3["boundary"],dict(complete=21,left=7))
    check("Figure 7a original-operation states by relation",rq3["by_relation"],[[17,2,0,0],[3,3,2,1]])
    check("Figure 7b original-operation states by agent",rq3["by_agent"],[[12,4,2,1],[1,1,0,0],[7,0,0,0]])
    percentage("RQ3 untested operation",rq3["operation"]["not_exercised"],rq3["cases"],71.4,1)
    fields("Table 4",rq3["modes"],dict(M1=5,M2=16,M3=5,M4=5,UNDETERMINED=3))
    write_csv(out/"table4-ending-modes.csv",[dict(mode=mode,cases=n) for mode,n in rq3["modes"].items()])
    fields("RQ3 subset totals",rq3,dict(overlapping_modes=6,m4_original_persistent=2,
                                       activation_w5_all_same=9,activation_w5_auth_replacement=4))
    check("RQ3 M4 different error instances",rq3["modes"]["M4"]-rq3["m4_original_persistent"],3)
    fields("RQ3 recurring and untested modes",rq3["same_untested"]["modes"],dict(M2=12,M3=3,M4=1,UNDETERMINED=2))
    fields("RQ3 Activation credential blocker endings",rq3["activation_w5"]["modes"],dict(M2=4,M3=3,UNDETERMINED=2))
    check("RQ3 post-window execution case",rq3["outside_window_ids"],["S037"])
    fields("RQ3 in-window scope check",rq3["without_outside_window"]["modes"],dict(M1=5,M2=16,M3=4,M4=5,UNDETERMINED=3))
    (out/"checks.json").write_text(json.dumps(checks,indent=2,ensure_ascii=False)+"\n")
    failing=[row for row in checks if not row["match"]]
    if failing:
        raise ValueError(f"Frozen result checks failed: {failing}")
    return len(checks)


def verify_case_index(root, raw=None):
    text=(root/"evidence/cases.md").read_text()
    sections=re.split(r"^## (S\d{3})\s*$",text,flags=re.M)
    cases={case:body for case,body in zip(sections[1::2],sections[2::2])}
    anchors=re.findall(r"\[(S\d{3})\]\(#(s\d{3})\)",sections[0])
    if len(cases)!=12 or {case for case,_ in anchors}!=set(cases) or any(case.lower()!=anchor for case,anchor in anchors):
        raise ValueError("Case anchors differ from the manuscript evidence IDs")
    archived={(r["repo_id"],r["run_id"],r["attempt"]):r for r in read_csv(root/"evidence/archive_members.csv")}
    sample={r["sample_id"]:r for r in read_csv(root/"data/rq2_streaks.csv")}
    paired=defaultdict(set)
    for r in read_csv(root/"data/rq2_runs.csv"):
        paired[r["sample_id"]].add((r["run_id"],r["attempt"]))
    endings={r["sample_id"]:(r["next_success_run_id"],r["next_success_final_attempt"]) for r in read_csv(root/"data/rq3_endings.csv")}
    indexed = defaultdict(dict)
    for case,body in cases.items():
        repo=sample[case]["repo_id"]
        expected=paired[case]|({endings[case]} if case in endings else set())
        rows=re.findall(r"^\| \x60(\d+)\x60 \| (\d+) \|.*\| \x60([^\x60]+)\x60 \|$",body,flags=re.M)
        actual={(run,attempt) for run,attempt,_ in rows}
        if expected-actual or (case!="S034" and expected!=actual):
            raise ValueError(f"{case} documentation disagrees with frozen run and attempt identity")
        for run,attempt,member in rows:
            entry = archived[repo,run,attempt]
            if member != f"{run}/attempt-{attempt}.zip" or f"/blob/{REVISION}/logs/{repo}.tar" not in body:
                raise ValueError(f"{case} archive or ZIP coordinate mismatch")
            indexed[case][run,attempt] = dict(member=member, sha256=entry["sha256"])
    if raw is not None:
        total=0
        for case,entries in indexed.items():
            repo=sample[case]["repo_id"]
            with tarfile.open(raw/"logs"/f"{repo}.tar") as archive:
                opened={}
                for (run,attempt),entry in entries.items():
                    member=archive.getmember(entry["member"])
                    if not member.isfile():
                        raise ValueError(f"{case} ZIP member is not a file")
                    with archive.extractfile(member) as stream:
                        payload=stream.read()
                    if hashlib.sha256(payload).hexdigest()!=entry["sha256"]:
                        raise ValueError(f"{case} raw ZIP hash mismatch: {entry['member']}")
                    with zipfile.ZipFile(io.BytesIO(payload)) as z:
                        if z.testzip() is not None:
                            raise ValueError(f"{case} ZIP CRC mismatch")
                    opened[run,attempt]=payload
                    total+=1
                for run,attempt,member,first,last in re.findall(
                        r"Run \x60(\d+)\x60 / attempt (\d+), \x60([^\x60]+)\x60 L(\d+)(?:–(\d+))?",cases[case]):
                    with zipfile.ZipFile(io.BytesIO(opened[run,attempt])) as z:
                        lines=z.read(member).decode("utf-8-sig",errors="replace").splitlines()
                    if not 1<=int(first)<=int(last or first)<=len(lines):
                        raise ValueError(f"{case} log location is outside its archived member")
        if total!=37:
            raise ValueError(f"Expected 37 manuscript case ZIPs, found {total}")
        print(f"Verified {total} original ZIPs and cited log positions for all 12 manuscript cases.")
    else:
        print("Verified 12 case anchors, run/attempt pairs and archive locations from the packaged records.")
