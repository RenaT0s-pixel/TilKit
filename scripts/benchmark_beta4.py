"""Reproducible Linux benchmark, including full CLI clean export and report."""
import argparse
import json
import resource
import sys
import tempfile
from pathlib import Path
from time import perf_counter

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--directory",type=Path,required=True)
    p.add_argument("--rows",type=int,default=300_000)
    args=p.parse_args()
    args.directory.mkdir(parents=True,exist_ok=True)
    tempfile.tempdir=str(args.directory.resolve())
    from tilkit.cli import main as cli
    src=args.directory/f"input-{args.rows}.jsonl"
    with src.open("w",encoding="utf-8",newline="\n") as f:
        for i in range(args.rows):
            f.write(json.dumps({"id":i,"text":"Бишкек — борбор шаар. "+str(i%1000),"source":"demo"},ensure_ascii=False,separators=(",",":"))+"\n")
    start=perf_counter()
    code=cli(["clean",str(src),"--output",str(args.directory/f"clean-{args.rows}.jsonl"),"--report",str(args.directory/f"report-{args.rows}.json"),"--drop-duplicates","--export-mode","clean","--overwrite"])
    elapsed=perf_counter()-start
    result={"exit_code":code,"rows":args.rows,"input_bytes":src.stat().st_size,"seconds":elapsed,
            "rows_per_second":args.rows/elapsed,"peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,"platform":sys.platform}
    print(json.dumps(result),file=sys.stderr)
    return code
if __name__=="__main__":raise SystemExit(main())
