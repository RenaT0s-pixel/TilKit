"""Local terminology dictionary with explicit provenance, language-aware search."""
import csv
import io
import unicodedata
from pathlib import Path
from importlib.resources import files
from functools import lru_cache
from .dataset import DatasetError, MAX_BYTES, MAX_RECORDS

LANGUAGES = ("ky", "ru", "en")
FIELDS = ("id","ky","ru","en","part_of_speech","example_ky","source","source_version","license","verification_status","symbol","code","entry_type","definition_ru","definition_en","sense_id","attribution_url","lemma","lemma_url","labels","script","alternate_senses","original_gloss")

@lru_cache(maxsize=1)
def _bundled():
    resources=files("tilkit").joinpath("resources")
    original=list(_parse(resources.joinpath("dictionary.csv").read_bytes()))
    by_id={r["id"]:r for r in original}
    for row in original:
        if row["part_of_speech"]=="currency":
            row["code"]=row["id"].split("-",1)[1]
        if row["part_of_speech"]=="annotation":
            row["meaning_warning"]="emoji_label_not_general_translation"
    with resources.joinpath("dictionary_overrides.csv").open(encoding="utf-8",newline="") as f:
        for change in csv.DictReader(f):
            row=by_id[change["id"]]
            field=change["field"]
            row.setdefault("local_overrides",[]).append({"field":field,"original":row[field],"value":change["value"],"reason":change["reason"]})
            row[field]=change["value"]
    drafts=list(_parse(resources.joinpath("dictionary_curated.csv").read_bytes()))
    lexical=list(_parse(resources.joinpath("dictionary_kaikki.csv").read_bytes(), allow_definitions=True))
    return tuple(original+drafts+lexical)

def _parse(data: bytes, *, allow_definitions=False):
    if len(data)>MAX_BYTES:
        raise DatasetError("Dictionary exceeds 10 MiB")
    try:
        text=data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise DatasetError("Dictionary must be UTF-8") from exc
    reader=csv.DictReader(io.StringIO(text, newline=""), strict=True)
    required = {"id", "ky", "ru", "en", "source", "license"}
    if not required.issubset(reader.fieldnames or []) or len(set(reader.fieldnames or []))!=len(reader.fieldnames or []):
        raise DatasetError("Dictionary CSV requires unique headers: id, ky, ru, en, source, license")
    seen=set()
    try:
        for i,r in enumerate(reader,2):
            if i>MAX_RECORDS+1: raise DatasetError("Too many dictionary records")
            definition=allow_definitions and r.get("entry_type") in ("definition","form_of","loanword_gloss")
            nonempty=required-{"ru","en"} if definition else required
            if None in r or any(not isinstance(r.get(k),str) or not r[k].strip() for k in nonempty):
                raise DatasetError(f"Dictionary row {i}: invalid or empty required field")
            if r["id"].strip() in seen: raise DatasetError(f"Dictionary row {i}: duplicate id")
            seen.add(r["id"].strip())
            record={k:(r.get(k) or "").strip() for k in FIELDS}
            if definition and (bool(record["definition_ru"]) == bool(record["definition_en"]) or record["ru"] or record["en"] or not record["sense_id"] or not record["attribution_url"]):
                raise DatasetError(f"Dictionary row {i}: invalid definition provenance or language")
            if definition and record["entry_type"]=="form_of" and (not record["lemma"] or not record["lemma_url"]):
                raise DatasetError(f"Dictionary row {i}: missing lemma provenance")
            if not record["script"]:record["script"]=headword_script(record["ky"])
            if not record["verification_status"]: record["verification_status"]="imported_unreviewed"
            yield record
    except csv.Error as exc:
        raise DatasetError(f"Invalid dictionary CSV: {exc}") from exc

def load_dictionary(data: bytes | None = None) -> list[dict]:
    """Return independent records. Imported source/license labels are claims, not verification."""
    import copy
    return [copy.deepcopy(r) for r in (_bundled() if data is None else _parse(data, allow_definitions=True))]

def headword_script(text):
    from .ky_quality import script
    letters=[c for c in text if c.isalpha()]
    kinds={script(c) or "Other" for c in letters}
    return next(iter(kinds)) if len(kinds)==1 else "Mixed" if kinds else "Common"

def _key(text: str) -> str:
    # Remove only combining acute accent, not Kyrgyz diacritics or ё/й.
    return unicodedata.normalize("NFC", unicodedata.normalize("NFD",text).replace("\u0301","")).strip().casefold().replace("ё","е")

def search_dictionary(query: str = "", language: str = "auto", *, entries: list[dict] | None = None,
                      category: str = "", offset: int = 0, limit: int = 20) -> dict:
    """Search and browse the complete dataset with bounded pagination."""
    if language not in (*LANGUAGES,"auto"):
        raise ValueError("language must be auto, ky, ru or en")
    if type(limit) is not int or not 1 <= limit <= 1000 or type(offset) is not int or offset < 0:
        raise ValueError("Invalid page limit or offset")
    q=_key(query)
    langs=LANGUAGES if language=="auto" else (language,)
    found=[]
    for entry in _bundled() if entries is None else entries:
        if (not category and entry.get("part_of_speech")=="symbol") or (category and category != (entry.get("part_of_speech") or "other")):
            continue
        keys=[_key(entry.get(l,"")) for l in langs] + [_key(entry.get("definition_"+l,"")) for l in langs if l in ("ru","en")] + [_key(entry.get("symbol","")), _key(entry.get("code",""))] + ([_key(entry.get("lemma",""))] if "ky" in langs else []) + [_key(o["original"]) for o in entry.get("local_overrides",[]) if o["field"] in langs]
        rank=0 if not q or q in keys else 1 if any(k.startswith(q) for k in keys) else 2 if len(q)>1 and any(q in k for k in keys) else 3
        if rank<3: found.append((rank,0 if entry.get("part_of_speech") in ("region","currency","language","script","month","weekday") else 2 if entry.get("part_of_speech")=="annotation" else 1,_key(entry["ky"]),entry["id"],entry))
    ordered=sorted(found,key=lambda x:x[:4])
    import copy
    return {"entries":[copy.deepcopy(x[4]) for x in ordered[offset:offset+limit]],"total":len(ordered),"offset":offset,"limit":limit}

def lookup(query: str, language: str = "auto", *, entries: list[dict] | None = None, limit: int = 50, category: str = "") -> list[dict]:
    if not _key(query): return []
    return search_dictionary(query,language,entries=entries,limit=limit,category=category)["entries"]

def dictionary_info(entries: list[dict] | None = None) -> dict:
    data=_bundled() if entries is None else entries
    categories={}
    for row in data:
        key=row.get("part_of_speech") or "other"
        categories[key]=categories.get(key,0)+1
    return {"count":len(data),"categories":categories,
            "human_verified":sum(row.get("verification_status")=="human_verified" for row in data),
            "cldr_count":sum(row.get("license")=="Unicode-3.0" for row in data), "draft_count":sum(row.get("verification_status")=="draft_unreviewed" for row in data),
            "definition_count":sum(row.get("entry_type")=="definition" for row in data),
            "lexical_count":sum(row.get("entry_type") in ("definition","form_of","loanword_gloss") for row in data),
            "form_count":sum(row.get("entry_type")=="form_of" for row in data),
            "loanword_gloss_count":sum(row.get("entry_type")=="loanword_gloss" for row in data),
            "definition_ru_count":sum(bool(row.get("definition_ru")) for row in data), "definition_en_count":sum(bool(row.get("definition_en")) for row in data),
            "sources":sorted({row.get("source","") for row in data})}
