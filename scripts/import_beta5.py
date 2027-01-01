"""Reproducibly import the six supplied source files. Standard library only.

Public release output: Kaikki sense CSV, UD train/test files, manifest.
Optional LOCAL output: Tatoeba (incomplete author attribution) and Manas NC.
Do not publish the local output with the MIT project.
"""
import argparse
import collections
import csv
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata
from urllib.parse import quote
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from tilkit.dictionary import FIELDS, headword_script
from tilkit.transforms import near_key

KAIKKI_LICENSE = "CC-BY-SA-4.0"
UD_LICENSE = "CC-BY-SA-4.0"
UD_URL = "https://github.com/UniversalDependencies/UD_Kyrgyz-KTMU"
MANAS_URL = "https://fedora.clarin-d.uni-saarland.de/kyrgyz/index.html"
MANAS_MD5 = "c2fa518f25dcc4b320ef9c1d63cff444"

def hash_file(path, algorithm="sha256"):
    with path.open("rb") as f:
        return hashlib.file_digest(f, algorithm).hexdigest()

def source_record(path):
    return {"filename": path.name, "bytes": path.stat().st_size, "sha256": hash_file(path)}

def key(s):
    return unicodedata.normalize("NFC", s).strip().casefold()

def write_jsonl(out, row):
    out.write(json.dumps(row, ensure_ascii=False, separators=(",", ":"))+"\n")

LABEL_PREFIX=re.compile(r"^\s*([а-яё]+\.)\s+",re.I)

def lexicon_rows(path, lang):
    """One original sense per row. Never align translations by spelling."""
    source = ("https://kaikki.org/dictionary/Kyrgyz/index.html" if lang=="en" else
              "https://kaikki.org/ruwiktionary/Киргизский/index.html")
    sha = hash_file(path)
    seen=set()
    with path.open(encoding="utf-8-sig") as f:
        for lineno,line in enumerate(f,1):
            record=json.loads(line)
            if record.get("lang_code")!="ky":
                raise ValueError(f"{path.name}:{lineno}: unexpected language")
            word=record["word"]
            if not isinstance(word,str) or not word.strip():raise ValueError("Missing headword")
            for sense in record.get("senses",[]):
                sid=sense.get("id")
                glosses=sense.get("glosses")
                if not isinstance(sid,str) or not sid or not isinstance(glosses,list) or not glosses or not all(isinstance(g,str) and g.strip() for g in glosses):
                    raise ValueError(f"{path.name}:{lineno}: missing sense id/gloss")
                if sid in seen:raise ValueError(f"Duplicate sense ID {sid}")
                seen.add(sid)
                labels=list(dict.fromkeys(sense.get("tags",[])+sense.get("topics",[])))
                cleaned=[]
                for gloss in glosses:
                    if lang=="ru":
                        while m:=LABEL_PREFIX.match(gloss):
                            labels.append(m[1]);gloss=gloss[m.end():]
                    cleaned.append(gloss)
                definition="; ".join(cleaned).strip() or "; ".join(glosses)
                lemmas=[v["word"] for v in sense.get("form_of",[]) if isinstance(v.get("word"),str) and v["word"].strip()]
                kind="form_of" if lemmas else "loanword_gloss" if key(definition)==key(word) else "definition"
                attribution=f"https://{lang}.wiktionary.org/wiki/"+quote(word,safe="")+"#"+("Kyrgyz" if lang=="en" else quote("Киргизский"))
                yield {"id":"kaikki-"+lang+"-"+sid,"ky":word,"ru":"","en":"",
                    "part_of_speech":record.get("pos",""),"source":source,
                    "source_version":"upload SHA256 "+sha,"license":KAIKKI_LICENSE,
                    "verification_status":"upstream_unreviewed","entry_type":kind,
                    "definition_"+lang:definition,"original_gloss":"; ".join(glosses),
                    "labels":json.dumps(list(dict.fromkeys(labels)),ensure_ascii=False),
                    "script":headword_script(word),"lemma":"; ".join(lemmas),
                    "lemma_url":f"https://{lang}.wiktionary.org/wiki/"+quote(lemmas[0],safe="") if lemmas else "",
                    "sense_id":sid,"attribution_url":attribution}

def import_lexicons(paths, out):
    report={}; sets={}; merges=[]
    with out.open("w",encoding="utf8",newline="") as fp:
        w=csv.DictWriter(fp,fieldnames=FIELDS);w.writeheader()
        for lang,path in paths:
            words=set();unique={};counts=collections.Counter();original_count=0
            for row in lexicon_rows(path,lang):
                original_count+=1
                # EN audit's 11 duplicate displayed values: preserve provenance
                # and alternative labels (e.g. mouse/computing) instead of erasing senses.
                normalized=(key(row["ky"]) if lang=="en" else row["ky"],
                            row["part_of_speech"],key(row["original_gloss"]),row["entry_type"],row["lemma"])
                if normalized in unique:
                    base=unique[normalized]
                    alternate={k:row[k] for k in ("id","ky","sense_id","attribution_url","labels","original_gloss")}
                    base.setdefault("_alternates",[]).append(alternate)
                    merges.append({"kept_id":base["id"],"merged":alternate})
                    continue
                unique[normalized]=row
            for row in unique.values():
                if "_alternates" in row:row["alternate_senses"]=json.dumps(row.pop("_alternates"),ensure_ascii=False,separators=(",",":"))
                w.writerow(row);words.add(key(row["ky"]));counts[row["entry_type"]]+=1
            sets[lang]=words
            report[lang]={**source_record(path),"sense_rows":len(unique),"source_senses":original_count,
                          "entry_types":dict(counts),"normalized_headwords":len(words),
                          "license":KAIKKI_LICENSE,"status":"bundled_lexical_entries_unreviewed"}
    report["combined"]={"sense_rows":sum(report[l]["sense_rows"] for l in sets),
                        "source_senses":sum(report[l]["source_senses"] for l in sets),
                        "distinct_normalized_headwords":len(set.union(*sets.values())),
                        "headwords_in_both_editions":len(set.intersection(*sets.values())),
                        "aligned_translations_created":0,"merged_display_duplicates":len(merges)}
    report["merged_senses"]=merges
    return report

def ud_rows(z, name, split):
    """Keep original text, sentence IDs and split; do not re-partition."""
    pending={};seen=set()
    with z.open(name) as f:
        for raw in f:
            line=raw.decode("utf8").rstrip("\r\n")
            if line.startswith("# sent_id ="):pending["sent_id"]=line.split("=",1)[1].removeprefix(" ")
            elif line.startswith("# text ="):pending["text"]=line.split("=",1)[1].removeprefix(" ")
            elif not line and pending:
                if not pending.get("sent_id") or not pending.get("text"):raise ValueError("UD sentence without ID/text")
                if pending["sent_id"] in seen:raise ValueError("Duplicate sentence ID in UD split")
                seen.add(pending["sent_id"])
                yield {**pending,"id":"ud-ky-"+split+"-"+pending["sent_id"],"language":"ky","split":split,
                       "source":UD_URL+"/blob/master/"+Path(name).name,
                       "license":UD_LICENSE,"attribution":"İbrahim Benli / UD Kyrgyz-KTMU contributors"}
                pending={}
        if pending:raise ValueError("UD file missing terminating empty line")

def import_ud(path,out):
    texts={};stats={}
    with ZipFile(path) as z:
        license_name=next(n for n in z.namelist() if n.endswith("/LICENSE.txt"))
        if "Attribution-ShareAlike 4.0" not in z.read(license_name).decode("utf8"):raise ValueError("UD license mismatch")
        for split in ("train","test"):
            name=next(n for n in z.namelist() if n.endswith("-"+split+".conllu"))
            texts[split]=set();n=0
            with (out/(split+".jsonl")).open("w",encoding="utf8") as f:
                for r in ud_rows(z,name,split):
                    n+=1;texts[split].add(key(r["text"]));write_jsonl(f,r)
            stats[split]={"rows":n,"unique_normalized_texts":len(texts[split]),"duplicate_text_rows":n-len(texts[split])}
    from build_ud_candidates import build
    candidate=build(out)
    return {**source_record(path),"license":UD_LICENSE,"status":"bundled_source_splits_and_deduplicated_candidates_not_training_ready",
            **stats,"cross_split_exact_keys":len(texts["train"]&texts["test"]),**candidate}

def import_pairs(path,lang,out=None):
    seen=set();kyids=set();keys=set();count=0;bad=0
    fp=out.open("w",encoding="utf8") if out else None
    try:
        with path.open(encoding="utf-8-sig",newline="") as f:
            for row in csv.reader(f,delimiter="\t",quoting=csv.QUOTE_NONE):
                if len(row)!=4 or not row[0].isdigit() or not row[2].isdigit() or not row[1].strip() or not row[3].strip():
                    bad+=1;continue
                kid,text,tid,translation=row;count+=1;kyids.add(kid);seen.add((kid,tid));keys.add((key(text),key(translation)))
                if fp:write_jsonl(fp,{"id":f"tatoeba-{kid}-{tid}","text":text,lang:translation,
                    "ky_id":kid,"translation_id":tid,"source":"https://tatoeba.org/en/sentences/show/"+kid,
                    "translation_source":"https://tatoeba.org/en/sentences/show/"+tid,
                    "license":"unverified_per_sentence","attribution_status":"missing_author_names",
                    "verification_status":"upstream_unreviewed","usage":"local_review_only"})
    finally:
        if fp:fp.close()
    return {**source_record(path),"valid_rows":count,"invalid_rows":bad,"distinct_id_pairs":len(seen),
            "distinct_text_pairs":len(keys),"distinct_ky_ids":len(kyids),"status":"local_only_pending_author_attribution",
            "license_note":"Tatoeba default CC BY 2.0 France; individual license and author not in supplied TSV"}

def import_manas(path,out=None):
    # Match official checksum before applying the known non-commercial license.
    if hash_file(path,"md5")!=MANAS_MD5:raise ValueError("Unexpected Manas archive checksum")
    count=0;words=0;docs=0;document=None;genres=collections.Counter()
    fp=out.open("w",encoding="utf8") if out else None
    try:
        with ZipFile(path) as z:
            if len(z.namelist())!=1:raise ValueError("Unexpected VRT archive")
            with z.open(z.namelist()[0]) as f:
                for lineno,raw in enumerate(f,1):
                    line=raw.decode("utf8").rstrip("\r\n")
                    if line.startswith("<text "):
                        # Some attribute values may contain bare &, preserve text as metadata.
                        document=dict(re.findall(r'([\w_]+)="([^"]*)"',line));docs+=1
                        genres[document.get("genre","unknown")]+=1
                    elif line.startswith("</text"):document=None
                    elif line.strip() and not line.startswith("<"):
                        if document is None:raise ValueError(f"VRT line outside document: {lineno}")
                        count+=1;words+=len(line.split())
                        if fp:write_jsonl(fp,{"id":f"manas-{document.get('id')}-{lineno}","text":line,
                            "document":document,"source":MANAS_URL,"license":"CC-BY-NC-SA-4.0",
                            "usage":"noncommercial_only","source_line":lineno})
    finally:
        if fp:fp.close()
    return {**source_record(path),"md5":MANAS_MD5,"documents":docs,"nonempty_text_lines":count,
            "whitespace_words":words,"genres":dict(genres),"license":"CC-BY-NC-SA-4.0",
            "status":"local_only_noncommercial"}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input-dir",required=True,type=Path)
    p.add_argument("--output-dir",required=True,type=Path,help="New directory for prepared public data")
    p.add_argument("--local-review-dir",type=Path,help="Optional separate directory for restricted local review, not a public dataset")
    a=p.parse_args()
    a.output_dir.mkdir(parents=True,exist_ok=True)
    if a.local_review_dir:
        if a.local_review_dir.resolve()==a.output_dir.resolve() or a.output_dir.resolve() in a.local_review_dir.resolve().parents:
            p.error("Local directory must be outside public output")
        a.local_review_dir.mkdir(parents=True,exist_ok=True)
        (a.local_review_dir/"README.txt").write_text("LOCAL ONLY: Tatoeba requires authors/licenses per sentence; Manas-UdS is noncommercial CC BY-NC-SA 4.0. Do not publish with the MIT project.\n",encoding="utf8")
    d=a.input_dir;o=a.output_dir
    ud=o/"ud";ud.mkdir(exist_ok=True)
    report={"schema_version":1,"kaikki":import_lexicons([("en",d/"kaikki.org-dictionary-Kyrgyz.jsonl"),("ru",d/"kaikki.org-dictionary-Киргизский.jsonl")],o/"dictionary_kaikki.csv"),
            "ud":import_ud(d/"UD_Kyrgyz-KTMU-master.zip",ud),
            "tatoeba":{}}
    for lang,pattern in (("en","*английский*.tsv"),("ru","*русский*.tsv")):
        paths=list(d.glob(pattern))
        if len(paths)!=1:raise ValueError(f"Expected exactly one {lang} TSV")
        report["tatoeba"][lang]=import_pairs(paths[0],lang,a.local_review_dir/f"tatoeba-ky-{lang}.jsonl" if a.local_review_dir else None)
    report["manas"]=import_manas(d/"kyrgyz_2019_08_12.zip",a.local_review_dir/"manas-noncommercial.jsonl" if a.local_review_dir else None)
    (o/"source_manifest.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
