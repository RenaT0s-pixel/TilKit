"""Independent regression tests for beta 4 data preservation."""
import collections
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
import uuid
from pathlib import Path

from tilkit import Options, audit_text, process_dataset, export_dataset, lookup
from tilkit.ky_quality import language_quality, KY_WORDS, AMBIGUOUS
from tilkit.processing import MemorySession, Session
from tilkit.streaming import stream_session
from tilkit.transforms import mask_pii
from tilkit.dictionary import load_dictionary

ROOT=Path(__file__).resolve().parent
def run_cli(*args,**kw):
    return subprocess.run([sys.executable,"-m","tilkit",*map(str,args)],capture_output=True,text=True,encoding="utf-8",**kw)
def process(rows,**opts):
    return process_dataset(rows,options=Options(**opts))

class LanguageBeta4(unittest.TestCase):
    def test_language_eval(self):
        rows=[json.loads(line) for line in (ROOT/"data/lang_eval.jsonl").read_text(encoding="utf8").splitlines()]
        self.assertEqual(collections.Counter(r["language"] for r in rows),{"ky":100,"ru":50,"kk":30,"en":20})
        self.assertEqual(sum("blob_sha" in r for r in rows),194)
        matrix=collections.defaultdict(collections.Counter)
        for r in rows:matrix[r["language"]][language_quality(r["text"])[0]]+=1
        self.assertGreaterEqual(matrix["ky"]["ky"],90)
        self.assertLessEqual(matrix["ky"]["ru"],3)
        self.assertGreaterEqual(matrix["ky"]["ky"]/sum(m["ky"] for m in matrix.values()),.9)
        result=process(rows,language_filter="ky")
        self.assertGreaterEqual(sum(r["language"]=="ky" for r in result.output_rows),97)
    def test_authored_daily_speech_regression(self):
        rows=[json.loads(l) for l in (ROOT/"data/lang_smoke_authored.jsonl").read_text(encoding="utf8").splitlines()]
        ky=[r["text"] for r in rows if r["language"]=="ky"]
        self.assertEqual(len(ky),100)
        self.assertGreaterEqual(sum(language_quality(x)[0]=="ky" for x in ky),90)
        self.assertLessEqual(sum(language_quality(x)[0]=="ru" for x in ky),3)
    def test_six_required_examples(self):
        for text in ("Бишкекте кечээ жаан жаады","Балдар мектепке барышты","Кыш катуу болду","Эжем университетте окуйт","Атам машина айдайт","Апам нан бышырды"):
            self.assertEqual(language_quality(text)[0],"ky",text)
    def test_ky_cues_and_uncertain(self):
        self.assertGreaterEqual(len(KY_WORDS),300)
        self.assertEqual(language_quality("ы э")[0],"uncertain")
        self.assertEqual(language_quality("Россия.")[0],"uncertain")
        self.assertEqual(language_quality("123 !")[0],"other")
    def test_non_strict_retains_uncertain(self):
        data=[{"text":"Кыш катуу болду"},{"text":"Россия."},{"text":"Я изучаю русский язык."}]
        r=process(data,language_filter="ky")
        self.assertEqual([x["text"] for x in r.output_rows],["Кыш катуу болду","Россия."])
        self.assertEqual(r.report["uncertain_language_preserved"],1)
        self.assertEqual(r.report["language_filter_status"],"experimental")
        strict=process(data,language_filter="ky",language_filter_strict=True)
        self.assertEqual([x["text"] for x in strict.output_rows],["Кыш катуу болду"])
    def test_cli_strict_experimental(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);src=p/"in.txt";src.write_text("Кыш катуу болду\nРоссия.\n",encoding="utf8")
            for strict,n in ((False,2),(True,1)):
                out=p/f"{strict}.txt"
                args=["clean",src,"--output",out,"--language-filter","ky"]
                if strict:args.append("--language-filter-strict")
                r=run_cli(*args);self.assertEqual(r.returncode,0,r.stderr)
                self.assertIn("experimental",r.stderr)
                self.assertEqual(len(out.read_text(encoding="utf8").splitlines()),n)
    def test_language_cache(self):
        from tilkit.ky_quality import _cached_language
        _cached_language.cache_clear()
        language_quality("Мен китеп окуйм.")
        language_quality("Мен китеп окуйм.")
        self.assertGreaterEqual(_cached_language.cache_info().hits,1)

class IdentifiersBeta4(unittest.TestCase):
    def test_parallel_corpus(self):
        rows=[{"text":"Салам","ru":"Привет"},{"text":"Салам","ru":"Здравствуйте"}]
        result=process(rows,drop_duplicates=True)
        self.assertEqual(result.report["output_rows"],2)
        self.assertEqual(result.report["protected_duplicates"],1)
        self.assertEqual(result.report["compare_fields_used"],["ru"])
        self.assertEqual(result.report["ignored_identifier_fields"],[])
    def test_classification_labels(self):
        for values in (("pos","neg"),(1,2)):
            rows=[{"text":"same","label":v} for v in values]
            r=process(rows,drop_duplicates=True)
            self.assertEqual(r.report["output_rows"],2)
            self.assertEqual(r.report["protected_duplicates"],1)
    def test_colliding_id(self):
        r=process([{"id":i,"text":"Салам"} for i in (0,1,1,2,3)],drop_duplicates=True)
        self.assertEqual(r.report["output_rows"],1)
        self.assertEqual(r.report["ignored_identifier_fields"],["id"])
        self.assertEqual(r.report["identifier_warnings"],[{"kind":"identifier_collision","field":"id","duplicate_occurrences":1,"non_null_values":5,"unique_values":4}])
    def test_named_identifiers_even_string_collisions(self):
        for field in ("ID","_id","UUID","guid","Index","row","row_id","USER_ID","userId"):
            r=process([{"text":"x",field:"duplicate"},{"text":"x",field:"duplicate"}],drop_duplicates=True,infer_identifier_fields=True)
            self.assertEqual(r.report["output_rows"],1,field)
            self.assertEqual(r.report["identifier_warnings"][0]["field"],field)
    def test_90_percent_monotonic_inference(self):
        rows=[{"text":"x","sequence":i} for i in range(99)]+[{"text":"x","sequence":1}]
        self.assertEqual(process(rows,drop_duplicates=True,infer_identifier_fields=True).report["output_rows"],1)
        for row in rows[-12:]:row["sequence"]=1
        r=process(rows,drop_duplicates=True,infer_identifier_fields=True)
        self.assertNotIn("sequence",r.report["ignored_identifier_fields"])
        self.assertEqual(r.report["output_rows"],88)
    def test_uuid_inference(self):
        data=[{"text":"same","opaque":str(uuid.UUID(int=i+1))} for i in range(100)]
        r=process(data,drop_duplicates=True,infer_identifier_fields=True)
        self.assertEqual(r.report["ignored_identifier_fields"],["opaque"])
        self.assertEqual(r.report["output_rows"],1)
    def test_text_and_provenance_not_inferred(self):
        for field in ("en","translation","category","paragraph","source_id","sourceId","score","label_id"):
            rows=[{"text":"same",field:v} for v in ["a","b"]]
            self.assertEqual(process(rows,drop_duplicates=True).report["output_rows"],2,field)
    def test_explicit_compare_can_protect_id(self):
        r=process([{"text":"same","id":1},{"text":"same","id":2}],drop_duplicates=True,compare_fields=("id",))
        self.assertEqual(r.report["output_rows"],2)

class PiiBeta4(unittest.TestCase):
    def test_card_luhn(self):
        for valid in ("4111 1111 1111 1111","4111-1111-1111-1111","4111111111111111","4222222222222"):
            self.assertEqual(mask_pii(valid),"<CARD>",valid)
        for invalid in ("4111 1111 1111 1112","4111-1111-1111-1112","4111111111111112"):
            self.assertEqual(mask_pii(invalid),invalid)
    def test_pin_and_passport(self):
        self.assertEqual(mask_pii("12345678901234; 22345678901234; AN1234567; ID 7654321"),"<ID>; <ID>; <ID>; <ID>")
        self.assertEqual(mask_pii("AN12345678; ID123456; 32345678901234"),"AN12345678; ID123456; 32345678901234")
    def test_international_phones(self):
        for s in ("+7 (999) 123-45-67","+998 90 123 45 67","+992 93 123 45 67","+90 532 123 45 67","+441234567890","+12025550123"):
            self.assertEqual(mask_pii(s),"<PHONE>",s)
        self.assertEqual(mask_pii("+1234567890123456"),"+1234567890123456")
    def test_domains_without_scheme(self):
        for tld in ("kg","ru","com","org","net","kz","uz"):
            self.assertEqual(mask_pii("example."+tld+"/path?q=1."),"<URL>.")
        self.assertEqual(mask_pii("hello@example.com; sample.unknown"),"<EMAIL>; sample.unknown")
    def test_mask_opt_in_and_clean_export(self):
        rows=[{"text":"карта 4111 1111 1111 1111, сайт example.kg"}]
        base=process(rows)
        self.assertEqual(base.rows[0]["_tilkit"]["normalized"],rows[0]["text"])
        r=process(rows,mask_pii=True)
        self.assertEqual(json.loads(export_dataset(r,export_mode="clean"))["text"],"карта <CARD>, сайт <URL>")
        self.assertEqual(r.rows[0]["_tilkit"]["changes"][0]["kind"],"mask_pii")

class HomoglyphBeta4(unittest.TestCase):
    def test_y_suggestion_ambiguous(self):
        for s,suggestion in (("мyзыка","у"),("мYзыка","У"),("Yй-бүлө","Ү")):
            f=next(x for x in audit_text(s) if x["kind"]=="ky_homoglyph")
            self.assertEqual(f["suggestion"],suggestion)
        self.assertIn("Y",AMBIGUOUS);self.assertIn("y",AMBIGUOUS)
        self.assertEqual(process([{"text":"мyзыка"}],fix_homoglyphs=True).rows[0]["_tilkit"]["normalized"],"мyзыка")
    def test_mixed_prefix_not_brand(self):
        for s in ("TEСТ","КOмпьютер","ТEСТ"):
            self.assertTrue(any(f["kind"]=="ky_homoglyph" for f in audit_text(s)),s)
        for s in ("iPhoneдун","Googleда"):
            self.assertFalse(any(f["kind"]=="ky_homoglyph" for f in audit_text(s)),s)

class BackendBeta4(unittest.TestCase):
    def test_backend_parity(self):
        data=[{"id":1,"text":"Салам","ru":"Привет"},{"id":1,"text":"Салам","ru":"Здравствуйте"},{"id":3,"text":" Салам ","ru":"Привет"},
              {"id":4,"text":"Россия."},{"id":5,"text":"Я читаю книгу."},{"id":6,"text":"кѳл"},{"id":7,"text":7}]
        opts=Options(drop_duplicates=True,skip_invalid=True,near_duplicates=True,language_filter="ky",fix_homoglyphs=True)
        with tempfile.TemporaryDirectory() as d:
            with MemorySession("text",opts) as memory,Session(str(Path(d)/"db.sqlite"),"text",opts) as disk:
                for i,row in enumerate(data,1):memory.add(i,row);disk.add(i,row)
                memory.process();disk.process()
                self.assertEqual(list(memory.rows()),list(disk.rows()))
                for kind in ("exact","near"):self.assertEqual(list(memory.groups(kind)),list(disk.groups(kind)))
                for kind in ("flags","removed","invalid"):self.assertEqual(list(memory.details(kind)),list(disk.details(kind)))
                self.assertEqual({k:v for k,v in memory.report.items() if k!="processing_backend"},{k:v for k,v in disk.report.items() if k!="processing_backend"})
    def test_stream_auto_memory_and_forced_disk(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"a.jsonl"
            p.write_text('{"id":1,"text":"same"}\n{"id":1,"text":"same"}\n',encoding="utf8")
            for force,backend in ((False,"memory"),(True,"sqlite")):
                with stream_session(p,"jsonl","text",Options(drop_duplicates=True),max_bytes=1000,max_records=10,force_disk=force) as s:
                    self.assertEqual(s.report["processing_backend"],backend)
                    self.assertEqual(s.report["output_rows"],1)
    def test_sqlite_batch_over_boundary(self):
        with tempfile.TemporaryDirectory() as d:
            with Session(str(Path(d)/"db.sqlite"),"text",Options(drop_duplicates=True)) as s:
                for i in range(1,4200):s.add(i,{"text":"same","id":i})
                s.process()
                self.assertEqual(s.report["input_rows"],4199)
                self.assertEqual(s.report["output_rows"],1)
                self.assertEqual(len(list(s.details("removed"))),4198)
                self.assertEqual(len(list(s.groups("exact"))[0]["rows"]),4199)
    def test_api_results_not_poisoned_by_cache(self):
        a=process([{"text":"кѳл","nested":{"a":1}}]);a.rows[0]["_tilkit"]["flags"][0]["kind"]="tampered";a.rows[0]["nested"]["a"]=2
        b=process([{"text":"кѳл","nested":{"a":1}}])
        self.assertEqual(b.rows[0]["_tilkit"]["flags"][0]["kind"],"ky_homoglyph")
        self.assertEqual(b.rows[0]["nested"]["a"],1)

class DictionaryBeta4(unittest.TestCase):
    def test_kgs_override_and_draft_provenance(self):
        r=lookup("KGS")[0]
        self.assertEqual(r["ru"],"кыргызский сом")
        self.assertTrue(any(o["field"]=="ru" for o in r["local_overrides"]))
        drafts=[r for r in load_dictionary() if r["verification_status"]=="draft_unreviewed"]
        self.assertEqual(len(drafts),300)
        self.assertTrue(all(r["source"]=="TilKit draft, AI-assisted, unreviewed" for r in drafts))
    def test_curated_before_annotation_same_rank(self):
        candidates=lookup("китеп","ky")
        self.assertEqual(candidates[0]["verification_status"],"draft_unreviewed")
        self.assertTrue(any(r["part_of_speech"]=="annotation" for r in candidates))

class P2Beta4(unittest.TestCase):
    def test_split_actual_ratios_and_warning(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);src=p/"input.txt";src.write_text("same\nsame\nsame\n",encoding="utf8")
            r=run_cli("split",src,"--output-dir",p/"parts","--ratios","0.8,0.1,0.1")
            self.assertEqual(r.returncode,0,r.stderr)
            split=json.loads(r.stdout)["split"]
            self.assertAlmostEqual(sum(split["actual_ratios"].values()),1)
            self.assertTrue(split["warnings"])
            self.assertIn("percentage points",r.stderr)
    @unittest.skipUnless(os.name=="posix","POSIX permissions")
    def test_output_permissions_umask(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);src=p/"in.txt";out=p/"out.txt"
            src.write_text("a\n")
            r=run_cli("clean",src,"--output",out,umask=0o022)
            self.assertEqual(r.returncode,0,r.stderr)
            self.assertEqual(stat.S_IMODE(out.stat().st_mode),0o644)
            out.chmod(0o640)
            r=run_cli("clean",src,"--output",out,"--overwrite",umask=0o022)
            self.assertEqual(r.returncode,0,r.stderr)
            self.assertEqual(stat.S_IMODE(out.stat().st_mode),0o640)
