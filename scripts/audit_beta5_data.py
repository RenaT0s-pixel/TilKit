"""Report language predictions for real supplied texts, without dropping any."""
import argparse
from collections import Counter
import json
from pathlib import Path
from tilkit.ky_quality import language_quality
from tilkit import Options,process_dataset
from tilkit.transforms import near_key

def audit(path, pairs=None):
    counts=Counter();secondary=Counter();n=0
    with path.open(encoding="utf8") as f:
        for line in f:
            r=json.loads(line);n+=1
            counts[language_quality(r["text"])[0]]+=1
            if pairs:secondary[language_quality(r[pairs])[0]]+=1
    return {"rows":n,"primary_predictions":dict(counts),"translation_predictions":dict(secondary),
            "rows_dropped":0,"note":"predictions, not human-reviewed correctness; no filtering performed"}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ud-dir",required=True,type=Path)
    p.add_argument("--local-review-dir",type=Path)
    a=p.parse_args()
    result={"ud":{k:audit(a.ud_dir/(k+".jsonl")) for k in ("train","test","train-candidate","test-candidate")}}
    if a.local_review_dir:
        result["tatoeba"]={l:audit(a.local_review_dir/f"tatoeba-ky-{l}.jsonl",l) for l in ("en","ru")}
        result["manas"]=audit(a.local_review_dir/"manas-noncommercial.jsonl")
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
