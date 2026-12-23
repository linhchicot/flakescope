import argparse, json, sys
from .core import report, render_text
def main(argv=None):
    p=argparse.ArgumentParser(prog="flakescope",description="Find flaky tests from JUnit XML history. No upload, runs locally.")
    p.add_argument("paths",nargs="+",help="JUnit XML files or globs, oldest first")
    p.add_argument("--json",action="store_true"); p.add_argument("--fail-on-flaky",action="store_true",help="exit 1 if flaky tests found (CI gate)")
    p.add_argument("--ci-cost-per-min",type=float,default=0.08); p.add_argument("--engineer-per-hour",type=float,default=75)
    a=p.parse_args(argv)
    try:
        r=report(a.paths,a.ci_cost_per_min,a.engineer_per_hour)
    except FileNotFoundError as e:
        print(f"flakescope: error: {e}",file=sys.stderr); return 2
    print(json.dumps(r,indent=2) if a.json else render_text(r))
    return 1 if a.fail_on_flaky and r["flaky"] else 0
if __name__=="__main__": sys.exit(main())
