"""Regression coverage for independent beta 3 acceptance findings."""
import csv
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from tilkit import Options, audit_text, export_dataset, parse_dataset, process_dataset, load_dictionary, lookup, dictionary_info
from tilkit import __version__
from tilkit.dataset import DatasetError, DEFAULT_EXPORT_MODE
from tilkit.dictionary import search_dictionary
from tilkit.studio import Handler

def run_cli(*args):
    return subprocess.run([sys.executable,"-m","tilkit",*map(str,args)],capture_output=True,text=True,encoding="utf-8")

class DedupTests(unittest.TestCase):
    def test_unique_identifiers(self):
        r=process_dataset([{"id":i,"text":"Бишкек — борбор шаар."} for i in range(5)],options=Options(drop_duplicates=True))
        self.assertEqual((r.report["output_rows"],r.report["protected_duplicates"]),(1,0))
        self.assertEqual(r.report["ignored_identifier_fields"],["id"])
        self.assertEqual(r.report["compare_fields_used"],[])
    def test_source_protected_even_if_unique(self):
        r=process_dataset([{"id":1,"text":"Салам","source":"a"},{"id":2,"text":"Салам","source":"b"}],options=Options(drop_duplicates=True))
        self.assertEqual(r.report["output_rows"],2)
        self.assertEqual(r.report["compare_fields_used"],["source"])
    def test_explicit_fields_and_none(self):
        rows=[{"id":i,"text":"Салам","source":str(i)} for i in range(3)]
        for fields,count in [(("id",),3),((),1),(("source",),3)]:
            with self.subTest(fields=fields):
                r=process_dataset(rows,options=Options(drop_duplicates=True,compare_fields=fields))
                self.assertEqual(r.report["output_rows"],count)
    def test_unique_arbitrary_field_and_repeated_field(self):
        rows=[{"key":i,"text":"Салам","tag":str(i%2)} for i in range(100)]
        r=process_dataset(rows,options=Options(drop_duplicates=True,infer_identifier_fields=True))
        self.assertEqual(r.report["ignored_identifier_fields"],["key"])
        self.assertEqual(r.report["output_rows"],2)
    def test_missing_field_is_not_identifier(self):
        r=process_dataset([{"text":"A","tag":1},{"text":"A"}],options=Options(drop_duplicates=True))
        self.assertEqual(r.report["ignored_identifier_fields"],[])
        self.assertEqual(r.report["output_rows"],2)

class KyrgyzTests(unittest.TestCase):
    def test_examples(self):
        examples=[("кѳл","ky_homoglyph","ө"),("таӊ","ky_homoglyph","ң"),("кɵл","ky_homoglyph","ө"),
                  ("ұй","ky_foreign_letter",None),("кοл","ky_homoglyph","о"),("Yй-бүлө","ky_homoglyph","Ү"),
                  ("Мен кыргыз тилин уйроном","ky_missing_special_letters",None)]
        for s,kind,suggestion in examples:
            with self.subTest(s=s):
                flag=next(f for f in audit_text(s) if f["kind"]==kind)
                self.assertEqual(flag.get("suggestion"),suggestion)
                self.assertEqual(flag["severity"],"warning")
    def test_language(self):
        for s,lang in [("Я изучаю киргизский язык","ru"),("I learn Kyrgyz","en"),("Мен кыргыз тилин уйроном","ky"),("Қазақ тілі","kk"),("123 !","other")]:
            with self.subTest(s=s):
                m=process_dataset([{"text":s}]).rows[0]["_tilkit"]
                self.assertEqual(m["language"],lang);self.assertTrue(0<=m["ky_score"]<=1)
    def test_opt_in_repair_and_exact_change(self):
        row={"text":"кѳл таӊ кɵл кοл Yй-бүлө ұй"}
        default=process_dataset([row]).rows[0]["_tilkit"]
        self.assertEqual(default["normalized"],row["text"])
        m=process_dataset([row],options=Options(fix_homoglyphs=True)).rows[0]["_tilkit"]
        self.assertEqual(m["normalized"],"көл таң көл кол Үй-бүлө ұй")
        changes=[c for c in m["changes"] if c["kind"]=="ky_homoglyph"]
        self.assertEqual(len(changes),5)
        self.assertEqual(changes[0],{"start":1,"end":2,"before":"ѳ","after":"ө","kind":"ky_homoglyph"})
    def test_no_missing_letters_auto_fix(self):
        s="Мен кыргыз тилин уйроном"
        self.assertEqual(process_dataset([{"text":s}],options=Options(fix_homoglyphs=True)).rows[0]["_tilkit"]["normalized"],s)
    def test_language_filter(self):
        r=process_dataset([{"text":"Мен кыргыз тилин үйрөнөм"},{"text":"I learn Kyrgyz"}],options=Options(language_filter="ky"))
        self.assertEqual(r.report["output_rows"],1)
        self.assertEqual(r.removed[0]["reason"],"language")
    def test_joiners_and_info(self):
        self.assertEqual(audit_text("👨‍👩‍👧‍👦"),[])
        self.assertEqual(audit_text("می‌خواهم"),[])
        self.assertTrue(any(f["kind"]=="control_or_invisible" for f in audit_text("a\u200db")))
        for s in ("iPhoneдун","Googleда"):
            self.assertEqual(audit_text(s)[0]["severity"],"info")
        self.assertTrue(all(f["severity"]=="warning" for f in audit_text("мaмлекет")))
        self.assertEqual(process_dataset([{"text":"iPhoneдун"}],options=Options(fix_homoglyphs=True)).rows[0]["_tilkit"]["normalized"],"iPhoneдун")

class DictionaryBeta3(unittest.TestCase):
    def test_sources_and_symbols(self):
        i=dictionary_info()
        self.assertEqual((i["cldr_count"],i["draft_count"],i["human_verified"],i["categories"]["symbol"]),(2489,300,0,376))
        self.assertEqual(search_dictionary()["total"],11106)
        self.assertEqual(search_dictionary(category="symbol")["total"],376)
        self.assertEqual(search_dictionary("→")["total"],0)
        self.assertEqual(search_dictionary("→",category="symbol")["entries"][0]["symbol"],"→")
    def test_overrides_and_alias(self):
        e=lookup("Киргизия","ru")[0]
        self.assertEqual(e["ru"],"Кыргызстан")
        self.assertEqual(e["local_overrides"][0]["original"],"Киргизия")
        self.assertEqual(lookup("киргизский","ru")[0]["ru"],"кыргызский")
    def test_drafts(self):
        d=[r for r in load_dictionary() if r["verification_status"]=="draft_unreviewed"]
        self.assertEqual(len(d),300)
        self.assertTrue(all(r["source"]=="TilKit draft, AI-assisted, unreviewed" and r["license"]=="CC-BY-4.0" for r in d))
        self.assertTrue({"суу","билим","китеп","алма","компьютер","интернет","маалымат","жасалма интеллект","программа"}<={r["ky"] for r in d})
    def test_ambiguity(self):
        for q in ("тил","бала","мугалим"):
            entries=search_dictionary(q,"ky",category="annotation",limit=100)["entries"]
            self.assertTrue(entries and all(e["meaning_warning"] for e in entries))
    def test_currency_and_yo_short_query(self):
        self.assertEqual(lookup("KGS")[0]["code"],"KGS")
        self.assertEqual(lookup("USD")[0]["code"],"USD")
        custom=load_dictionary("id,ky,ru,en,source,license\n1,a,ёлка,tree,own,CC0\n2,b,белка,squirrel,own,CC0".encode())
        self.assertEqual(lookup("елка","ru",entries=custom)[0]["id"],"1")
        self.assertEqual([e["id"] for e in lookup("е","ru",entries=custom)],["1"])

class PreparationTests(unittest.TestCase):
    def test_skip_invalid(self):
        text='{"text":"a"}\n{bad\n{"x":"b"}\n{"text":4}\n{"text":"b"}\n'
        opt=Options(skip_invalid=True)
        r=process_dataset(parse_dataset(text,"jsonl",skip_invalid=True),options=opt)
        self.assertEqual((r.report["input_rows"],r.report["processed_rows"],r.report["invalid_rows"]),(5,2,3))
        self.assertEqual(sorted(e["row"] for e in r.invalid),[2,3,4])
    def test_html_opt_in(self):
        s="<p>Салам&nbsp;&amp; дос</p>"
        self.assertEqual(process_dataset([{"text":s}]).rows[0]["_tilkit"]["normalized"],s)
        m=process_dataset([{"text":s}],options=Options(strip_html=True)).rows[0]["_tilkit"]
        self.assertIn("Салам & дос",m["normalized"])
        self.assertEqual(m["changes"][0]["kind"],"strip_html")
        self.assertEqual(export_dataset(process_dataset([{"text":"<p>Салам</p>"}],options=Options(strip_html=True)),"txt").decode(),"Салам\n")
    def test_mask_pii(self):
        s="test@example.com https://example.com +996 555 123 456 0555123456 0777 12 34 56"
        m=process_dataset([{"text":s}],options=Options(mask_pii=True)).rows[0]["_tilkit"]
        self.assertEqual(m["normalized"],"<EMAIL> <URL> <PHONE> <PHONE> <PHONE>")
        self.assertTrue(m["changes"])
    def test_length_filters(self):
        for opt,reason in [(Options(min_chars=4),"min_chars"),(Options(max_chars=2),"max_chars"),(Options(min_words=2),"min_words")]:
            r=process_dataset([{"text":"abc"}],options=opt)
            self.assertEqual(r.removed[0]["reason"],reason)
    def test_near_duplicates(self):
        r=process_dataset([{"text":s} for s in ["Салам","салам","Салам.","Сал\u200bам","САЛАМ"]],options=Options(near_duplicates=True,drop_duplicates=True))
        self.assertEqual(r.near_groups[0]["rows"],[1,2,3,4,5])
        self.assertEqual(r.report["output_rows"],5)
    def test_export_modes(self):
        r=process_dataset([{"text":"  a ","_tilkit":{"user":1}}])
        self.assertEqual(DEFAULT_EXPORT_MODE,"annotated")
        self.assertIn("_tilkit_2",json.loads(export_dataset(r)))
        self.assertEqual(json.loads(export_dataset(r,export_mode="clean")),{"text":"a","_tilkit":{"user":1}})
    def test_metadata_csv_bom(self):
        r=process_dataset([{"text":"кѳл","_tilkit.normalized":"original"}])
        data=export_dataset(r,"csv",bom=True)
        self.assertTrue(data.startswith(b"\xef\xbb\xbf"))
        row=next(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))
        self.assertEqual(row["_tilkit.normalized"],"original")
        self.assertEqual(row["_tilkit_2.normalized"],"кѳл")
        self.assertIn("ky_homoglyph",row["_tilkit_2.flags"])
        self.assertIn("_tilkit_2.language",row)
    def test_encoding_delimiter_and_error_columns(self):
        d=parse_dataset("id;text\n1;Привет".encode("cp1251"),"csv",encoding="cp1251")
        self.assertEqual(d.records[0]["text"],"Привет")
        with self.assertRaisesRegex(DatasetError,"cp1251"):parse_dataset("Привет".encode("cp1251"),"txt")
        with self.assertRaisesRegex(DatasetError,"Found columns: id, body"):
            process_dataset(parse_dataset("id,body\n1,a","csv"))
    def test_spreadsheet_numbers_and_formulas(self):
        rows=[{"text":s} for s in ("-123","+996 555 123 456","=1+1","@abc","-SUM(A1)")]
        values=[r["text"] for r in csv.DictReader(io.StringIO(export_dataset(process_dataset(rows),"csv",spreadsheet_safe=True).decode()))]
        self.assertEqual(values,["-123","+996 555 123 456","'=1+1","'@abc","'-SUM(A1)"])
    def test_options_and_version(self):
        with self.assertRaisesRegex(ValueError,"Неизвестная настройка: foo"):Options.from_mapping({"foo":True})
        self.assertEqual(process_dataset([]).report["tilkit_version"],__version__)
        self.assertEqual(Handler.timeout,30)
    def test_explicit_normalize_options(self):
        s="  кѳл\r\n"
        opt=Options(normalize_nfc=False,collapse_spaces=False,normalize_newlines=False)
        self.assertEqual(process_dataset([{"text":s}],options=opt).rows[0]["_tilkit"]["normalized"],s)

class StreamingTests(unittest.TestCase):
    def test_999_and_comparison(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp); src=p/"in.jsonl"; out=p/"out.jsonl"; rep=p/"report.json"
            src.write_text("\n".join("{bad" if i==437 else json.dumps({"id":i,"text":"Салам"},ensure_ascii=False) for i in range(1000))+"\n",encoding="utf-8")
            run=run_cli("clean",src,"--output",out,"--report",rep,"--skip-invalid","--compare-fields","none","--export-mode","clean")
            self.assertEqual(run.returncode,0,run.stderr)
            r=json.loads(rep.read_text())
            self.assertEqual((r["input_rows"],r["processed_rows"],r["invalid_rows"]),(1000,999,1))
            self.assertEqual(r["invalid"][0]["row"],438)
            self.assertEqual(len(out.read_text().splitlines()),999)
            self.assertEqual(r["compare_fields_used"],[])
    def test_stream_matches_api_report(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp); src=p/"in.jsonl"; rep=p/"report.json";out=p/"out.jsonl"
            text='{"text":"Салам","id":1,"source":"a"}\n{"text":"Салам","id":2,"source":"b"}\n{"text":"салам.","id":3,"source":"a"}\n'
            src.write_text(text,encoding="utf-8")
            run=run_cli("clean",src,"--output",out,"--report",rep,"--near-duplicates","--drop-duplicates")
            self.assertEqual(run.returncode,0,run.stderr)
            r=process_dataset(parse_dataset(text,"jsonl"),options=Options(near_duplicates=True,drop_duplicates=True))
            self.assertEqual(out.read_bytes(),export_dataset(r))
            self.assertEqual(json.loads(rep.read_text())["near_groups"],r.near_groups)
    def test_limits_and_failed_output(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp);src=p/"in.txt";out=p/"out.txt";src.write_text("a\nb\n")
            self.assertEqual(run_cli("clean",src,"--output",out,"--max-records","1").returncode,2)
            self.assertFalse(out.exists())
            self.assertEqual(run_cli("clean",src,"--output",out,"--max-bytes","1").returncode,2)
    def test_split_reproducible_and_no_leak(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp);src=p/"in.jsonl"
            texts=["Салам","салам","Салам.","Сал\u200bам","САЛАМ"]+[str(i)+" текст" for i in range(100)]
            src.write_text("".join(json.dumps({"text":x},ensure_ascii=False)+"\n" for x in texts),encoding="utf-8")
            for name in ("first","second"):
                run=run_cli("split",src,"--output-dir",p/name,"--ratios","0.8,0.1,0.1","--seed","42","--export-mode","clean")
                self.assertEqual(run.returncode,0,run.stderr)
            locations=[]
            for name in ("train","val","test"):
                a=(p/"first"/(name+".jsonl")).read_bytes();b=(p/"second"/(name+".jsonl")).read_bytes()
                self.assertEqual(a,b)
                if any(json.loads(x)["text"] in texts[:5] for x in a.splitlines()):locations.append(name)
            self.assertEqual(len(locations),1)
    def test_cli_language_and_version(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp);src=p/"in.txt";out=p/"out.txt"
            src.write_text("I learn Kyrgyz\nМен кыргыз тилин үйрөнөм\n",encoding="utf-8")
            run=run_cli("clean",src,"--output",out,"--language-filter","ky")
            self.assertEqual(run.returncode,0,run.stderr)
            self.assertEqual(out.read_text(encoding="utf-8").strip(),"Мен кыргыз тилин үйрөнөм")
            self.assertIn(__version__,run_cli("--version").stdout)

class SourceIntegrityTests(unittest.TestCase):
    def test_cldr_unchanged(self):
        import hashlib
        from importlib.resources import files
        root=Path(__file__).resolve().parents[1]
        expected={}
        for line in (root/"docs"/"upstream-beta2.sha256").read_text().splitlines():
            checksum,path=line.split(None,1);expected[path.strip()]=checksum
        for path,checksum in expected.items():
            self.assertEqual(hashlib.sha256((root/path).read_bytes()).hexdigest(),checksum,path)
    def test_technical_examples_hidden(self):
        for q in ("→","×","➖","🔙","1⃣","◼"):
            self.assertFalse(any(e["symbol"]==q for e in search_dictionary(q)["entries"]),q)
        self.assertTrue(any(e["symbol"]=="➖" for e in search_dictionary("➖",category="symbol")["entries"]))

class FinalAcceptance(unittest.TestCase):
    def test_cli_explicit_compare_fields(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp);src=p/"in.jsonl";out=p/"out.jsonl"
            src.write_text('{"id":1,"text":"a","source":"x","category":"c"}\n{"id":2,"text":"a","source":"x","category":"d"}\n',encoding="utf-8")
            run=run_cli("clean",src,"--output",out,"--drop-duplicates","--compare-fields","source,category")
            self.assertEqual(run.returncode,0,run.stderr)
            report=json.loads(run.stdout)
            self.assertEqual(report["compare_fields_used"],["source","category"])
            self.assertEqual(report["output_rows"],2)
    def test_cli_cp1251_csv_and_bom(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp);src=p/"in.csv";out=p/"out.csv"
            src.write_bytes("id;text\n1;Привет\n".encode("cp1251"))
            run=run_cli("clean",src,"--output",out,"--encoding","cp1251","--bom","--export-mode","clean")
            self.assertEqual(run.returncode,0,run.stderr)
            self.assertTrue(out.read_bytes().startswith(b"\xef\xbb\xbf"))
            self.assertEqual(next(csv.DictReader(io.StringIO(out.read_text(encoding="utf-8-sig"))))["text"],"Привет")
    def test_blank_jsonl_counted_invalid(self):
        data='{"text":"a"}\n\n{"text":"b"}\n'
        r=process_dataset(parse_dataset(data,"jsonl",skip_invalid=True),options=Options(skip_invalid=True))
        self.assertEqual((r.report["input_rows"],r.report["invalid_rows"],r.report["processed_rows"]),(3,1,2))
    def test_compact_clean_size(self):
        text='{"id":1,"text":"Салам","source":"demo"}\n'
        r=process_dataset(parse_dataset(text,"jsonl"))
        self.assertEqual(export_dataset(r,export_mode="clean"),text.encode("utf-8"))
