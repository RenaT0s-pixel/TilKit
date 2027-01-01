"""Generate a reproducible 1M-row workload and measure CLI peak RSS on Linux."""
import argparse
import json
import os
from pathlib import Path
import resource
import sys
import tempfile
from time import perf_counter

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--directory",type=Path,required=True)
    args=p.parse_args()
    args.directory.mkdir(parents=True,exist_ok=True)
    # Ensure the SQLite temp files reside in the selected disk-backed directory.
    tempfile.tempdir=str(args.directory.resolve())
    from tilkit.cli import main as cli
    src=args.directory/"million.jsonl"
    with src.open("w",encoding="utf-8",newline="\n") as f:
        for i in range(1_000_000):
            f.write(json.dumps({"id":i,"text":"Бишкек — борбор шаар. "+str(i%1000),"source":"demo"},ensure_ascii=False,separators=(",",":"))+"\n")
    start=perf_counter()
    code=cli(["clean",str(src),"--output",str(args.directory/"clean.jsonl"),"--report",str(args.directory/"report.json"),"--drop-duplicates","--export-mode","clean","--overwrite"])
    result={"exit_code":code,"input_bytes":src.stat().st_size,"seconds":perf_counter()-start,"peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,"platform":sys.platform}
    print(json.dumps(result),file=sys.stderr)
    return code
if __name__=="__main__":raise SystemExit(main())
