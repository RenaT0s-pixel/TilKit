import unittest
import json
import csv
import io
import tempfile
import subprocess
import sys
from pathlib import Path
from tilkit import (normalize_text,audit_text,parse_dataset,process_dataset,export_dataset,report_bytes,
                    Options,DatasetError,lookup,load_dictionary,dictionary_info)
from tilkit.dataset import MAX_BYTES, MAX_RECORDS

class NormalizationTests(unittest.TestCase):
    def test_kyrgyz_letters(self):
        x="Ң ң Ө ө Ү ү Ё ё! 😀"
        self.assertEqual(normalize_text(x),x)
    def test_spaces(self):
        self.assertEqual(normalize_text("  Мен\t  кыргыз\u00a0тилин.  "),"Мен кыргыз тилин.")
    def test_nfc(self):
        self.assertEqual(normalize_text("и\u0306"),"й")
    def test_disable_nfc(self):
        self.assertEqual(normalize_text("и\u0306",normalize_nfc=False),"и\u0306")
    def test_disable_spaces(self):
        self.assertEqual(normalize_text("  сөз   ",collapse_spaces=False),"  сөз   ")
    def test_newlines(self):
        self.assertEqual(normalize_text("Алма\r\n\r\nӨрүк"),"Алма\n\nӨрүк")
    def test_idempotence(self):
        x="\t  Үй\u00a0\u00a0китеп\r\n  Аа "
        self.assertEqual(normalize_text(normalize_text(x)),normalize_text(x))
    def test_empty(self):
        self.assertEqual(normalize_text("   \t "),"")
    def test_no_autocorrection(self):
        self.assertEqual(normalize_text("Kыргызстан, Кыргызстан?"),"Kыргызстан, Кыргызстан?")

class AuditTests(unittest.TestCase):
    def test_mixed(self):
        self.assertIn({"kind":"mixed_script","start":2,"end":12,"severity":"warning"},audit_text("🙂 Kыргызстан"))
    def test_separate_scripts(self):
        self.assertEqual(audit_text("Кыргызстан and Python"),[])
    def test_replacement(self):
        self.assertEqual(audit_text("а\ufffd")[0]["kind"],"replacement_character")
    def test_hidden(self):
        self.assertEqual(audit_text("a\u200bb")[0]["codepoint"],"U+200B")
    def test_control(self):
        self.assertEqual(audit_text("а\x00б")[0]["start"],1)
    def test_ordinary_controls(self):
        self.assertEqual(audit_text("а\n\tб\r"),[])

class DatasetTests(unittest.TestCase):
    def test_txt_bom(self):
        d=parse_dataset(b"\xef\xbb\xbfhello\n\nworld\n","txt")
        self.assertEqual([r["text"] for r in d.records],["hello","","world"])
    def test_txt_empty(self):
        self.assertEqual(parse_dataset("","txt").records,[])
    def test_csv_quotes(self):
        d=parse_dataset('id,text\n1,"a,b\nс"\n',"csv")
        self.assertEqual(d.records,[{"id":"1","text":"a,b\nс"}])
    def test_csv_semicolon(self):
        self.assertEqual(parse_dataset("id;text\n1;Салам","csv",delimiter=";").records[0]["text"],"Салам")
    def test_csv_duplicate_header(self):
        with self.assertRaises(DatasetError):parse_dataset("text,text\na,b","csv")
    def test_csv_bad_row(self):
        with self.assertRaises(DatasetError):parse_dataset("id,text\n1","csv")
    def test_bad_utf8(self):
        with self.assertRaisesRegex(DatasetError,"UTF-8"):parse_dataset(b"\xff","txt")
    def test_jsonl_types(self):
        d=parse_dataset('{"id":1,"text":"a","tags":[1,true,null]}\n{"id":2,"text":"b","other":false}',"jsonl")
        self.assertEqual(d.fields,["id","text","tags","other"])
        self.assertEqual(d.records[0]["tags"],[1,True,None])
    def test_nonobject(self):
        with self.assertRaisesRegex(DatasetError,"line 1"):parse_dataset("[1,2]","jsonl")
    def test_invalid_jsonl(self):
        with self.assertRaisesRegex(DatasetError,"line 2"):parse_dataset('{"text":"ok"}\n{"text"', "jsonl")
    def test_duplicate_json_keys(self):
        with self.assertRaises(DatasetError):parse_dataset('{"text":"a","text":"b"}',"jsonl")
    def test_nan(self):
        for txt in ['{"text":"a","x":NaN}','{"text":"a","x":1e999}']:
            with self.subTest(txt=txt),self.assertRaises(DatasetError):parse_dataset(txt,"jsonl")
    def test_invalid_surrogate(self):
        with self.assertRaises(DatasetError):parse_dataset(r'{"text":"\ud800"}',"jsonl")
    def test_limit(self):
        with self.assertRaisesRegex(DatasetError,"10 MiB"):parse_dataset(b"x"*(MAX_BYTES+1),"txt")
    def test_record_limit(self):
        with self.assertRaisesRegex(DatasetError,"100,000"):parse_dataset("x\n"*(MAX_RECORDS+1),"txt")
    def test_missing_text(self):
        for r in [{"other":"a"},{"text":2},{"text":None}]:
            with self.subTest(r=r),self.assertRaisesRegex(DatasetError,"Record 1"):process_dataset([r])
    def test_user_field(self):
        self.assertEqual(process_dataset([{"value":"  a "}],"value").report["changed_rows"],1)
    def test_dedup_default(self):
        r=process_dataset([{"text":" a "},{"text":"a"},{"text":"A"},{"text":"a!"},{"text":""},{"text":" "}])
        self.assertEqual(r.report["duplicate_candidates"],1)
        self.assertEqual(r.report["output_rows"],6)
        self.assertEqual(r.report["empty_rows"],2)
    def test_drop_dupes_and_empty(self):
        r=process_dataset([{"text":" a "},{"text":"a"},{"text":""},{"text":" "}],options=Options(drop_empty=True,drop_duplicates=True))
        self.assertEqual(r.report["removed_rows"],3)
        self.assertEqual(r.report["output_rows"],1)
        self.assertEqual(r.output_rows[0]["text"]," a ")
    def test_conflicting_metadata(self):
        r=process_dataset([{"source":1,"text":"a"},{"source":2,"text":"a"}])
        self.assertTrue(r.groups[0]["different_metadata"])
        self.assertEqual(r.rows[1]["_tilkit"]["flags"][0]["kind"],"duplicate_metadata_differs")
    def test_metadata_collision(self):
        r=process_dataset([{"text":"a","_tilkit":{"preserve":True},"_tilkit_2":4}])
        self.assertEqual(r.report["metadata_field"],"_tilkit_3")
        self.assertEqual(r.rows[0]["_tilkit"],{"preserve":True})
    def test_no_mutation(self):
        d=[{"text":"  a ","meta":{"x":1}}]
        process_dataset(d)
        self.assertEqual(d,[{"text":"  a ","meta":{"x":1}}])
    def test_jsonl_export(self):
        d=[{"text":"  а ","tags":[1,True]}]
        r=process_dataset(d)
        out=json.loads(export_dataset(r,"jsonl"))
        self.assertEqual(out["text"],"  а ")
        self.assertEqual(out["_tilkit"]["normalized"],"а")
        self.assertEqual(out["tags"],[1,True])
    def test_jsonl_normalized(self):
        r=process_dataset([{"text":" а "}])
        out=json.loads(export_dataset(r,"jsonl",normalized_only=True))
        self.assertEqual(out["text"],"а")
        self.assertEqual(out["_tilkit"]["original"]," а ")
    def test_csv_export_safe(self):
        r=process_dataset([{"text":"=1+1","id":"1"}])
        orig=next(csv.DictReader(io.StringIO(export_dataset(r,"csv").decode())))
        safe=next(csv.DictReader(io.StringIO(export_dataset(r,"csv",spreadsheet_safe=True).decode())))
        self.assertEqual(orig["text"],"=1+1")
        self.assertEqual(safe["text"],"'=1+1")
    def test_txt_multiline(self):
        with self.assertRaises(DatasetError):export_dataset(process_dataset([{"text":"a\nb"}]),"txt")
    def test_txt_export(self):
        self.assertEqual(export_dataset(process_dataset([{"text":"  а "}]),"txt").decode(),"а\n")
    def test_report_no_full_text(self):
        r=process_dataset([{"text":"secret phrase"},{"text":"secret phrase"}])
        self.assertNotIn("secret phrase",report_bytes(r).decode())
    def test_empty_export(self):
        r=process_dataset([])
        self.assertEqual(r.report["output_rows"],0)
        self.assertEqual(export_dataset(r,"jsonl"),b"")
    def test_options_type(self):
        with self.assertRaises(ValueError):Options(drop_empty="yes")

class DictionaryTests(unittest.TestCase):
    def test_source_and_license(self):
        d=load_dictionary()
        self.assertGreaterEqual(len(d),200)
        self.assertEqual(len({e["id"] for e in d}),len(d))
        self.assertTrue(all(e["license"] in {"Unicode-3.0","CC-BY-4.0","CC-BY-SA-4.0"} and e["source"] for e in d))
        self.assertEqual(dictionary_info()["human_verified"],0)
    def test_three_languages(self):
        for q,l in [("Кыргызстан","ky"),("Киргизия","ru"),("Kyrgyzstan","en")]:
            self.assertEqual(lookup(q,l)[0]["id"],"region-KG")
    def test_case_insensitive(self):
        self.assertEqual(lookup("KYRGYZSTAN","en")[0]["id"],"region-KG")
    def test_not_found(self):
        self.assertEqual(lookup("zxy123notfound"),[])
    def test_import(self):
        data="id,ky,ru,en,source,license\n1,китеп,книга,book,own,CC0-1.0".encode()
        entries=load_dictionary(data)
        self.assertEqual(lookup("book","en",entries=entries)[0]["ky"],"китеп")
        self.assertEqual(entries[0]["verification_status"],"imported_unreviewed")
    def test_invalid_import(self):
        with self.assertRaises(DatasetError):load_dictionary(b"ky,ru,en\na,b,c")
    def test_duplicate_id(self):
        with self.assertRaises(DatasetError):load_dictionary(b"id,ky,ru,en,source,license\n1,a,b,c,own,CC0\n1,d,e,f,own,CC0")

class CLITests(unittest.TestCase):
    def test_cli_matches_api(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            src=p/"data.jsonl";out=p/"out.jsonl";report=p/"report.json"
            src.write_text('{"id":1,"text":"  a  "}\n{"id":2,"text":"a"}\n',encoding="utf-8")
            run=subprocess.run([sys.executable,"-m","tilkit","clean",str(src),"--output",str(out),"--report",str(report),"--drop-duplicates"],capture_output=True)
            self.assertEqual(run.returncode,0,run.stderr.decode())
            expected=process_dataset(parse_dataset(src.read_bytes(),"jsonl"),options=Options(drop_duplicates=True))
            self.assertEqual(out.read_bytes(),export_dataset(expected,"jsonl"))
            self.assertEqual(json.loads(report.read_bytes())["removed_rows"],1)
            self.assertEqual(json.loads(report.read_bytes())["protected_duplicates"],0)
    def test_cli_refuses_overwrite_input(self):
        with tempfile.TemporaryDirectory() as d:
            src=Path(d)/"data.txt";src.write_text("abc")
            run=subprocess.run([sys.executable,"-m","tilkit","clean",str(src),"--output",str(src),"--overwrite"],capture_output=True)
            self.assertEqual(run.returncode,2)
            self.assertEqual(src.read_text(),"abc")
