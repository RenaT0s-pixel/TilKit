"""Evaluate the fixed licensed language sample and actual filtering behavior."""
from collections import Counter,defaultdict
import json
from pathlib import Path
from tilkit import Options,process_dataset
from tilkit.ky_quality import language_quality

def evaluate(path):
    rows=[json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line]
    matrix=defaultdict(Counter)
    for r in rows:
        predicted,_=language_quality(r["text"])
        matrix[r["language"]][predicted]+=1
    nky=sum(matrix["ky"].values())
    predicted_ky=sum(m["ky"] for m in matrix.values())
    filtered=process_dataset(rows,options=Options(language_filter="ky"))
    strict=process_dataset(rows,options=Options(language_filter="ky",language_filter_strict=True))
    return {"rows":len(rows),"matrix":{k:dict(v) for k,v in matrix.items()},
            "accuracy":sum(m[k] for k,m in matrix.items())/len(rows),
            "ky_recall":matrix["ky"]["ky"]/nky,
            "ky_precision":matrix["ky"]["ky"]/predicted_ky if predicted_ky else 0.0,
            "ky_as_ru_fraction":matrix["ky"]["ru"]/nky,
            "ky_retained_default":sum(r["language"]=="ky" for r in filtered.output_rows),
            "ky_retained_strict":sum(r["language"]=="ky" for r in strict.output_rows),
            "all_retained_default":filtered.report["output_rows"],
            "all_retained_strict":strict.report["output_rows"]}
if __name__=="__main__":
    import sys
    path=sys.argv[1] if len(sys.argv)>1 else "tests/data/lang_eval.jsonl"
    print(json.dumps(evaluate(path),ensure_ascii=False,indent=2))
