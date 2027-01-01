"""Regression tests for source-sensitive import and conservative deduplication."""
import csv
import json
from pathlib import Path
import unittest
from tilkit import Options,process_dataset,load_dictionary,dictionary_info,lookup
from tilkit.dictionary import search_dictionary
from tilkit.transforms import near_key

ROOT=Path(__file__).resolve().parents[1]
def rows(path):
    return [json.loads(l) for l in path.read_text(encoding="utf8").splitlines()]
class Beta5Data(unittest.TestCase):
    def test_sense_counts(self):
        i=dictionary_info()
        self.assertEqual((i["count"],i["definition_count"],i["definition_en_count"],i["definition_ru_count"]),(11482,6349,4603,4090))
        self.assertEqual(i["human_verified"],0)
    def test_definition_provenance(self):
        entries=[r for r in load_dictionary() if r["entry_type"]=="definition"]
        self.assertEqual(len({r["id"] for r in entries}),len(entries))
        for r in entries:
            self.assertEqual(r["license"],"CC-BY-SA-4.0")
            self.assertTrue(r["attribution_url"].startswith(("https://en.wiktionary.org/wiki/","https://ru.wiktionary.org/wiki/")))
            self.assertTrue(r["sense_id"])
            self.assertEqual(r["ru"]+r["en"],"")
            self.assertNotEqual(bool(r["definition_ru"]),bool(r["definition_en"]))
    def test_reimport_definition_csv(self):
        p=ROOT/"src/tilkit/resources/dictionary_kaikki.csv"
        self.assertEqual(len(load_dictionary(p.read_bytes())),8693)
    def test_definition_search(self):
        e=next(r for r in load_dictionary() if r["entry_type"]=="definition" and r["definition_en"] and len(r["definition_en"])>4)
        results=search_dictionary(e["definition_en"],"en",limit=1000)["entries"]
        self.assertIn(e["id"],{r["id"] for r in results})
    def test_ud_source_and_candidates(self):
        p=ROOT/"datasets/ud"
        source={k:rows(p/(k+".jsonl")) for k in ("train","test")}
        candidate={k:rows(p/(k+"-candidate.jsonl")) for k in source}
        self.assertEqual([len(source[k]) for k in source],[1308,1222])
        self.assertTrue(all(r["license"]=="CC-BY-SA-4.0" and r["split"]==k for k in source for r in source[k]))
        for k in source:
            self.assertTrue({r["id"] for r in candidate[k]} <= {r["id"] for r in source[k]})
            self.assertEqual(len({near_key(r["text"]) for r in candidate[k]}),len(candidate[k]))
        self.assertFalse({near_key(r["text"]) for r in candidate["train"]}&{near_key(r["text"]) for r in candidate["test"]})
        self.assertEqual(sum(map(len,source.values())),sum(map(len,candidate.values()))+len(rows(p/"candidate-exclusions.jsonl")))
    def test_manifest_and_license_separation(self):
        m=json.loads((ROOT/"docs/source-manifest-beta5.json").read_text(encoding="utf8"))
        self.assertEqual(m["manas"]["documents"],84)
        self.assertEqual(m["manas"]["status"],"local_only_noncommercial")
        self.assertEqual(m["tatoeba"]["en"]["valid_rows"],208)
        self.assertEqual(m["tatoeba"]["ru"]["valid_rows"],57)
        self.assertTrue(all(v["status"]=="local_only_pending_author_attribution" for v in m["tatoeba"].values()))
        self.assertFalse(list((ROOT/"datasets").rglob("*tatoeba*")))
        self.assertFalse(list((ROOT/"datasets").rglob("*manas*")))
    def test_conservative_metadata(self):
        for field,vs in (("grid",["a","b"]),("difficulty",[1,2]),("document_id",["doc1","doc2"]),("userId",["a","b"]),("USERID",["a","b"])):
            r=process_dataset([{"text":"Салам",field:v} for v in vs],options=Options(drop_duplicates=True))
            self.assertEqual(r.report["output_rows"],2,field)
            self.assertNotIn(field,r.report["ignored_identifier_fields"])
        r=process_dataset([{"text":"Салам","difficulty":i} for i in (1,2)],options=Options(drop_duplicates=True))
        self.assertNotIn("difficulty",r.report["identifier_candidates"])
        r=process_dataset([{"text":"Салам","difficulty":i} for i in (1,2)],options=Options(drop_duplicates=True,infer_identifier_fields=True))
        self.assertEqual(r.report["output_rows"],2)
    def test_id_compatibility(self):
        r=process_dataset([{"text":"Салам","id":i} for i in (1,2)],options=Options(drop_duplicates=True))
        self.assertEqual(r.report["output_rows"],1)
