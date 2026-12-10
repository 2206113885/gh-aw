"""Run the reproducibility package with a compact, offline default."""

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT/"scripts"))

import qualitative
import rq1
import screening
import source


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("results"), help="generated result directory")
    parser.add_argument("--raw", type=Path, help="fixed release directory containing tables/; rebuild the window")
    parser.add_argument("--fetch", type=Path, metavar="DIRECTORY", help="download the needed fixed tables and rebuild")
    parser.add_argument("--evidence-raw", type=Path, metavar="DIRECTORY", help="optional local directory containing logs/ for cited evidence verification")
    parser.add_argument("--statistics-only", action="store_true", help="skip figure generation")
    args = parser.parse_args()
    if args.raw is not None and args.fetch is not None:
        parser.error("choose --raw or --fetch")
    output = args.output.resolve()
    for protected in (ROOT/"data", ROOT/"evidence",ROOT/"scripts",ROOT/"figures",ROOT/"docs"):
        if output == protected or protected in output.parents:
            parser.error("use a separate output directory")
    output.mkdir(parents=True,exist_ok=True)
    data=ROOT/"data"
    evidence=ROOT/"evidence"
    if args.fetch:
        source.fetch(args.fetch)
    raw=args.raw or args.fetch
    input_data = output/"rebuilt" if raw else data
    window = source.rebuild(raw,input_data) if raw else data/"window_runs.parquet"
    with source.connection() as con:
        screening.prepare(con,window)
        cohort = screening.summarize(con,json.loads((input_data/"release_counts.json").read_text()),
                                     data/"earlier_attempts.parquet")
        result1 = rq1.summarize(con,output)
        result2,result3 = qualitative.analyze(con,data,evidence,output)
    results={"screening":cohort,"rq1":result1,"rq2":result2,"rq3":result3}
    (output/"statistics.json").write_text(json.dumps(results,ensure_ascii=False,indent=2)+"\n")
    from verification import verify, verify_case_index
    checks=verify(ROOT,results,output)
    verify_case_index(ROOT,args.evidence_raw)
    if not args.statistics_only:
        from figures_main import render
        render(ROOT,output,results)
    print(f"Passed {checks} frozen manuscript checks. Results in {output}")


if __name__=="__main__":
    main()
