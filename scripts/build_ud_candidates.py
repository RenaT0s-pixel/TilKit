"""Conservative cross-split filtering for the supplied UD corpus."""
import argparse
import json
import re
import unicodedata
from pathlib import Path
from collections import Counter
from tilkit.transforms import near_key

NUM=re.compile(r"\d+(?:[.,]\d+)*")
TOKEN=re.compile(r"<NUM>|[^\W\d_]+",re.UNICODE)

def features(text):
    text=NUM.sub("<NUM>",unicodedata.normalize("NFC",text).casefold())
    tokens=TOKEN.findall(text)
    return frozenset(tokens)," ".join(tokens),near_key(text)

def match(a,b):
    sa,ta,ka=a;sb,tb,kb=b
    shared=len(sa&sb);union=len(sa)+len(sb)-shared
    j=shared/union if union else 0.0
    contains=(len(ta)>=25 and len(tb)>=25 and (ta in tb or tb in ta)) or (len(ka)>=25 and len(kb)>=25 and (ka in kb or kb in ka))
    exact=bool(ka and ka==kb)
    reasons=[]
    if exact:reasons.append("near_key_equal")
    if union and 10*shared>=7*union:reasons.append("token_jaccard_ge_0.7")
    if contains:reasons.append("containment_ge_25")
    return reasons,j

def load(p):
    return [json.loads(l) for l in p.read_text(encoding="utf8").splitlines()]

def write(p,rows):
    with p.open("w",encoding="utf8") as f:
        for row in rows:f.write(json.dumps(row,ensure_ascii=False,separators=(",",":"))+"\n")

def build(out):
    src={part:load(out/(part+".jsonl")) for part in ("train","test")}
    ref=[(r,features(r["text"])) for r in src["test"]]
    pairs=[];blocked=set()
    for r in src["train"]:
        feat=features(r["text"])
        for t,tf in ref:
            reasons,j=match(feat,tf)
            if reasons:
                blocked.add(r["id"])
                pairs.append({"train_id":r["id"],"test_id":t["id"],"reasons":reasons,"jaccard":round(j,6)})
    exclusions=[];stats={}
    for part in ("train","test"):
        keys=set();counts=Counter();kept=[]
        for row in src[part]:
            k=near_key(row["text"])
            reason=("overlaps_test" if part=="train" and row["id"] in blocked else
                    "within_split_near_duplicate" if k in keys else None)
            if reason:
                counts[reason]+=1;exclusions.append({"id":row["id"],"split":part,"reason":reason})
            else:keys.add(k);kept.append(row)
        write(out/(part+"-candidate.jsonl"),kept)
        stats[part]={"rows":len(kept),"excluded":dict(counts)}
    write(out/"candidate-exclusions.jsonl",exclusions)
    write(out/"cross-split-excluded-pairs.jsonl",pairs)
    return {"candidate":stats,"cross_split_matched_pairs":len(pairs),"cross_split_train_ids":len(blocked),
            "criteria":"NFC casefold; numeric spans → <NUM>; token set Jaccard >= .7 OR normalized text containment >= 25 characters OR near-key equal"}

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--ud-dir",type=Path,default=Path("datasets/ud"));a=p.parse_args()
    print(json.dumps(build(a.ud_dir),ensure_ascii=False,indent=2))
