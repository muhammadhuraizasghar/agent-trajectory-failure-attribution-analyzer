from __future__ import annotations
import argparse, json, sys
from pathlib import Path
from .analyzer import analyze_trajectory
from .evaluate import evaluate
from .models import Trajectory
from .report import to_html, to_json
def main(argv:list[str]|None=None)->int:
    p=argparse.ArgumentParser(prog="trajectory-attribution")
    sub=p.add_subparsers(dest="cmd",required=True)
    a=sub.add_parser("analyze"); a.add_argument("file"); a.add_argument("--format",choices=["json","html"],default="json")
    a.add_argument("--out")
    e=sub.add_parser("evaluate"); e.add_argument("--count",type=int,default=60); e.add_argument("--seed",type=int,default=42)
    d=sub.add_parser("demo")
    args=p.parse_args(argv)
    try:
        if args.cmd=="evaluate":
            print(json.dumps(evaluate(args.count,args.seed),indent=2)); return 0
        if args.cmd=="demo":
            from .dataset import make_labeled
            traj,label=make_labeled(5,42)[0]
            print(json.dumps({"injected_causal_step":label,"report":analyze_trajectory(traj).to_dict()},indent=2)); return 0
        traj=Trajectory.from_dict(json.loads(Path(args.file).read_text()))
    except FileNotFoundError:
        print(f"error: no such file: {args.file}",file=sys.stderr); return 2
    except (IsADirectoryError,PermissionError,UnicodeDecodeError) as exc:
        # A directory path, an unreadable file, or non-UTF-8 bytes are
        # the same class of user input error as a missing file.
        print(f"error: cannot read {args.file}: {exc}",file=sys.stderr); return 2
    except json.JSONDecodeError as exc:
        print(f"error: {args.file} is not valid JSON: {exc}",file=sys.stderr); return 2
    except (KeyError,TypeError,ValueError) as exc:
        # A malformed trajectory (missing field, bare-string tool list,
        # duplicate step index) is user input to fix, not a crash: one
        # readable line and a nonzero exit pipelines can branch on.
        print(f"error: {exc}",file=sys.stderr); return 2
    report=analyze_trajectory(traj)
    text=to_html(report) if args.format=="html" else to_json(report)
    if args.out:
        try:
            Path(args.out).write_text(text)
        except OSError as exc:
            print(f"error: cannot write {args.out}: {exc}",file=sys.stderr); return 2
    else: print(text)
    return 0
if __name__=="__main__": sys.exit(main())
