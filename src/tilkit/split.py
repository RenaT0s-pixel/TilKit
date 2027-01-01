"""Deterministic partitioning shared by CLI, Python and Studio."""
import hashlib
from .dataset import DatasetError
from .transforms import near_key

PARTS=("train","val","test")

def parse_ratios(raw):
    try: ratios=tuple(float(v) for v in (raw.split(",") if isinstance(raw,str) else raw))
    except (TypeError,ValueError):raise DatasetError("Expected three numeric ratios") from None
    if len(ratios)!=3 or any(not 0<=v<=1 for v in ratios) or abs(sum(ratios)-1)>1e-9:
        raise DatasetError("Ratios must be three non-negative numbers summing to 1")
    return ratios

def iter_partitions(rows,report,ratios,seed):
    ratios=parse_ratios(ratios)
    if type(seed) is not int:raise DatasetError("seed must be an integer")
    for row in rows:
        meta=row[report["metadata_field"]]
        if meta["excluded"]:continue
        h=hashlib.sha256((str(seed)+"\0"+near_key(meta["normalized"])).encode()).digest()
        v=int.from_bytes(h[:8],"big")/2**64
        yield 0 if v<ratios[0] else 1 if v<sum(ratios[:2]) else 2,row

def split_summary(counts,ratios,seed):
    ratios=parse_ratios(ratios)
    total=sum(counts);actual=[n/total if total else 0.0 for n in counts]
    deviations=[round((a-r)*100,8) for a,r in zip(actual,ratios)]
    warnings=[{"partition":part,"deviation_pp":d} for part,d in zip(PARTS,deviations) if abs(d)>3.0] if total else []
    return {**dict(zip(PARTS,counts)),"ratios":ratios,"seed":seed,"actual_ratios":dict(zip(PARTS,actual)),
            "deviation_pp":dict(zip(PARTS,deviations)),"warnings":warnings}

def split_dataset(result,ratios=(.8,.1,.1),seed=42):
    """Return three lists of processed rows and a partition summary."""
    buckets=[[],[],[]]
    for i,row in iter_partitions(result.rows,result.report,ratios,seed):buckets[i].append(row)
    return {**dict(zip(PARTS,buckets)),"report":split_summary([len(b) for b in buckets],ratios,seed)}
