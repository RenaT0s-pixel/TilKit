"""Full CLI benchmark with reproducible UD train recombinations or repeated demo text."""
import argparse, json, pathlib, tempfile, time, sys, platform
try:import resource
except ImportError:resource=None
from tilkit.cli import main as cli

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--directory",type=pathlib.Path,required=True)
    p.add_argument("--rows",type=int,default=300000)
    p.add_argument("--backend",choices=["memory","sqlite"],required=True)
    p.add_argument("--workload",choices=["recombined","repeated"],default="recombined")
    p.add_argument("--result",type=pathlib.Path)
    a=p.parse_args()
    a.directory.mkdir(parents=True,exist_ok=True);tempfile.tempdir=str(a.directory.resolve())
    source=pathlib.Path(__file__).resolve().parents[1]/"datasets/ud/train-candidate.jsonl"
    texts=[json.loads(x)["text"] for x in source.read_text(encoding="utf8").splitlines()]
    src=a.directory/"input.jsonl"
    n=len(texts)
    with src.open("w",encoding="utf8",newline="\n") as f:
        for i in range(a.rows):
            t=texts[i%n]+" "+texts[(i//n+(i%n)*17)%n] if a.workload=="recombined" else "Бишкек — борбор шаар. "+str(i%1000)
            f.write(json.dumps({"id":i,"text":t,"source":"UD train recombination" if a.workload=="recombined" else "demo"},ensure_ascii=False,separators=(",",":"))+"\n")
    report=a.directory/"report.json"
    start=time.perf_counter()
    code=cli(["clean",str(src),"--output",str(a.directory/"clean.jsonl"),"--report",str(report),"--drop-duplicates","--export-mode","clean","--backend",a.backend,"--overwrite"])
    elapsed=time.perf_counter()-start
    r=json.loads(report.read_text(encoding="utf8")) if code==0 else {}
    result={"exit_code":code,"workload":a.workload,"backend":a.backend,"rows":a.rows,"input_bytes":src.stat().st_size,
            "seconds":elapsed,"rows_per_second":a.rows/elapsed,"output_rows":r.get("output_rows"),
            "peak_rss_kib_linux":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss if resource and sys.platform=="linux" else None,
            "python":platform.python_version(),"platform":platform.platform()}
    if a.result:a.result.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),file=sys.stderr)
    return code
if __name__=="__main__":raise SystemExit(main())
