"""Thirteen reconstructed beta6 audit regressions (not the auditor's original code)."""
import csv
import io
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import threading
import unittest
import uuid
import zipfile
from urllib.request import Request,urlopen
from urllib.error import HTTPError

from tilkit import (Options,process_dataset,parse_dataset,export_dataset,report_bytes,
                    audit_text,split_dataset,dictionary_info,load_dictionary)
from tilkit.dictionary import search_dictionary
from tilkit.ky_quality import language_quality
from tilkit.studio import Server,Handler
from tilkit.streaming import stream_session
from tilkit.transforms import near_key
from tilkit.dataset import DatasetError,write_export

ROOT=pathlib.Path(__file__).resolve().parents[1]
PHONE="+996 555 123 456"
EMAIL="test@example.com"
TEXT=f"  Салам {PHONE} {EMAIL}  "
def fixture():
    return {"id":1,"text":TEXT,"contact":{"email":EMAIL,"phone":PHONE},EMAIL:PHONE}
def process(rows,**kwargs):
    return process_dataset(rows,options=Options(**kwargs))
def load_jsonl(path):
    return [json.loads(s) for s in path.read_text(encoding="utf8").splitlines()]
class AuditRegressions(unittest.TestCase):
    def assert_no_pii(self,body):
        if isinstance(body,bytes):body=body.decode("utf-8-sig")
        self.assertNotIn(PHONE,body);self.assertNotIn(EMAIL,body)
        self.assertNotRegex(body,r"\+996[\d -]{9,}|[\w.-]+@[\w.-]+\.com")
    def test_01_pii_api_and_changes(self):
        r=process([fixture()],mask_pii=True)
        for fmt in ("csv","jsonl","txt"):self.assert_no_pii(export_dataset(r,fmt))
        self.assert_no_pii(report_bytes(r))
        self.assertIn("<PHONE>",json.loads(export_dataset(r))["text"])
        with self.assertRaises(DatasetError):export_dataset(r,export_mode="annotated")
        annotated=json.loads(export_dataset(r,export_mode="annotated",keep_original_pii=True))
        changes=annotated["_tilkit"]["changes"]
        self.assertEqual({c["type"] for c in changes if c["kind"]=="mask_pii"},{"EMAIL","PHONE"})
        self.assertTrue(all("before" not in c and "after" not in c for c in changes))
    def test_02_pii_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=pathlib.Path(tmp);src=p/"input.jsonl";src.write_text(json.dumps(fixture(),ensure_ascii=False)+"\n",encoding="utf8")
            for fmt in ("jsonl","csv"):
                out=p/f"out.{fmt}";report=p/"report.json"
                args=[sys.executable,"-m","tilkit","clean",str(src),"--output",str(out),"--report",str(report),"--mask-pii","--overwrite"]
                run=subprocess.run(args,capture_output=True,text=True,encoding="utf8")
                self.assertEqual(run.returncode,0,run.stderr);self.assert_no_pii(out.read_bytes());self.assert_no_pii(report.read_bytes());self.assert_no_pii(run.stdout)
                denied=subprocess.run(args+["--export-mode","annotated"],capture_output=True)
                self.assertEqual(denied.returncode,2)
                allowed=subprocess.run(args+["--export-mode","annotated","--keep-original-pii"],capture_output=True,text=True,encoding="utf8")
                self.assertEqual(allowed.returncode,0);self.assertIn("WARNING",allowed.stderr)
    def post(self,path,payload):
        with urlopen(Request(self.url+path,data=json.dumps(payload).encode(),headers={"Content-Type":"application/json"}),timeout=10) as r:return r.read()
    @classmethod
    def setUpClass(cls):
        cls.server=Server(("127.0.0.1",0),Handler);cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
        cls.url=f"http://127.0.0.1:{cls.server.server_address[1]}"
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.server.server_close();cls.thread.join()
    def test_03_pii_studio(self):
        payload={"format":"jsonl","text":json.dumps(fixture(),ensure_ascii=False),"options":{"mask_pii":True}}
        self.assert_no_pii(self.post("/api/process",payload))
        for fmt in ("jsonl","csv","report"):
            self.assert_no_pii(self.post("/api/export",{**payload,"export_format":fmt}))
        with self.assertRaises(HTTPError) as ctx:self.post("/api/export",{**payload,"export_format":"jsonl","export_mode":"annotated"})
        self.assertEqual(ctx.exception.code,400)
        with urlopen(self.url+"/favicon.ico",timeout=5) as response:self.assertEqual(response.status,204)
    def test_04_atomic_homoglyphs_and_brands(self):
        cases={"TikTokто":"TikTokто","Claudeду":"Claudeду","Zoomдо":"Zoomдо","Wordко":"Wordко","OKка":"OKка","СOVID":"СOVID","Kыргызстан":"Кыргызстан","кѳл":"көл","TEСТ":"ТЕСТ","КOмпьютер":"КОмпьютер"}
        r=process([{"text":s} for s in cases],fix_homoglyphs=True)
        self.assertEqual([x["_tilkit"]["normalized"] for x in r.rows],list(cases.values()))
        for x in r.rows[:6]:self.assertFalse(x["_tilkit"]["changes"])
    def test_05_ud_cross_split(self):
        p=ROOT/"datasets/ud";pairs=load_jsonl(p/"cross-split-excluded-pairs.jsonl")
        excluded={(x["train_id"],x["test_id"]) for x in pairs}
        self.assertIn(("ud-ky-train-1584","ud-ky-test-1391"),excluded)
        self.assertIn(("ud-ky-train-1836","ud-ky-test-596"),excluded)
        def features(row):
            text=re.sub(r"\d+(?:[.,]\d+)*","<NUM>",row["text"].casefold())
            ts=re.findall(r"<NUM>|[^\W\d_]+",text)
            return set(ts)," ".join(ts),near_key(text)
        train=[features(x) for x in load_jsonl(p/"train-candidate.jsonl")]
        test=[features(x) for x in load_jsonl(p/"test-candidate.jsonl")]
        for a,b,c in train:
            for x,y,z in test:
                n=len(a&x);den=len(a)+len(x)-n
                if den and 10*n>=7*den or min(len(b),len(y))>=25 and (b in y or y in b) or min(len(c),len(z))>=25 and (c in z or z in c):
                    self.fail("Cross-split overlap")
    def test_06_nested_paths_and_protection(self):
        records=[{"text":"Салам","meta":{"id":i,"label":label}} for i,label in [(1,"a"),(2,"a"),(3,"b")]]
        r=process(records,drop_duplicates=True,infer_identifier_fields=True)
        self.assertIn("meta.id",r.report["ignored_identifier_fields"])
        self.assertEqual(r.report["output_rows"],2)
        self.assertEqual(r.rows[-1]["_tilkit"]["differing_fields"],["meta.label"])
        self.assertEqual(r.report["protected_by_field"],{"meta.label":1})
        self.assertEqual(process(records,drop_duplicates=True).report["output_rows"],3)
    def test_07_value_inference(self):
        r=process([{"text":"x","seq":i,"opaque":str(uuid.UUID(int=i+1)),"difficulty":i%3} for i in range(100)],infer_identifier_fields=True,drop_duplicates=True)
        self.assertEqual(set(r.report["ignored_identifier_fields"]),{"seq","opaque"})
        self.assertEqual(r.report["output_rows"],3)
        r=process([{"text":"x","difficulty":i} for i in range(3)],infer_identifier_fields=True,drop_duplicates=True)
        self.assertEqual(r.report["output_rows"],3)
    def test_08_uzbek_not_ky(self):
        phrases=["Мен ўзбек тилини ўрганяпман","Бугун мактабга бораман","Салом, аҳволингиз қандай?","Мен китоб ўқийман","У ишга борди","Ҳозир уйдаман","Бу жуда яхши","Менинг дўстим келди","Болалар овқат еяпти","Men o'zbek tilini o'rganyapman","Bugun maktabga boraman","Men kitob o'qiyman","Hozir uyda ishlayman","Yangi shahar juda katta","Rahmat, yaxshi"]
        self.assertEqual(len(phrases),15)
        self.assertFalse([t for t in phrases if language_quality(t)[0]=="ky"])
    def test_09_kaikki_types_and_attribution(self):
        entries=load_dictionary();forms=[e for e in entries if e["entry_type"]=="form_of"]
        self.assertEqual(len(forms),1250)
        self.assertTrue(all(e["lemma"] and e["lemma_url"] for e in forms))
        self.assertEqual(dictionary_info()["loanword_gloss_count"],1094)
        self.assertEqual(sum(bool(e.get("alternate_senses")) for e in entries),11)
        self.assertTrue(any(e.get("labels") for e in forms))
        self.assertEqual(dictionary_info()["human_verified"],0)
        self.assertEqual(sum(e["script"]!="Cyrillic" for e in entries if e["entry_type"] in ("definition","form_of","loanword_gloss")),43)
    def test_10_accent_empty_uncertain(self):
        self.assertEqual(search_dictionary("кни́га","ru")["total"],search_dictionary("книга","ru")["total"])
        r=process([{"text":"\u200b"},{"text":"Россия."}],drop_empty=True)
        self.assertTrue(r.rows[0]["_tilkit"]["excluded"])
        self.assertIsNone(r.rows[1]["_tilkit"]["ky_score"])
    def test_11_physical_lines(self):
        d=parse_dataset('id,text\n1,"a\nb"\n2,b\n',"csv")
        r=process_dataset(d)
        self.assertEqual([(x["_tilkit"]["row"],x["_tilkit"]["physical_line"]) for x in r.rows],[(1,2),(2,4)])
    def test_12_split_api_and_studio(self):
        payload={"text":"Салам\nсалам.\nСал\u200bам\nКитеп"}
        r=process_dataset(parse_dataset(payload["text"],"txt"))
        split=split_dataset(r)
        self.assertEqual(sum(len(split[k]) for k in ("train","val","test")),4)
        self.assertEqual(sum(any("салам"==near_key(x["_tilkit"]["normalized"]) for x in split[k]) for k in ("train","val","test")),1)
        with zipfile.ZipFile(io.BytesIO(self.post("/api/split",payload))) as z:
            for k in ("train","val","test"):self.assertEqual([json.loads(x) for x in z.read(k+".jsonl").splitlines()],split[k])
    def test_13_backend_parity(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=pathlib.Path(tmp)/"input.jsonl"
            p.write_text('\n'.join(json.dumps({"text":"Салам","meta":{"id":i,"label":i%2}},ensure_ascii=False) for i in range(5)),encoding="utf8")
            output=[]
            for backend in ("memory","sqlite"):
                with stream_session(p,"jsonl","text",Options(drop_duplicates=True,infer_identifier_fields=True),max_bytes=10000,max_records=100,backend=backend) as s:
                    output.append((list(s.rows()),{k:v for k,v in s.report.items() if k!="processing_backend"},list(s.groups("exact"))))
            self.assertEqual(output[0],output[1])
            exports=[]
            for retain in (True,False):
                with stream_session(p,"jsonl","text",Options(drop_duplicates=True,infer_identifier_fields=True),max_bytes=10000,max_records=100,backend="memory",retain_metadata=retain) as s:
                    f=io.StringIO();write_export(f,s.rows(),s.report,list(s.fields),"jsonl",export_mode="clean")
                    exports.append((f.getvalue(),s.report,list(s.details("flags")),list(s.groups("exact"))))
            self.assertEqual(exports[0],exports[1])
        self.assertIn('license = "MIT AND Unicode-3.0 AND CC-BY-SA-4.0 AND CC-BY-4.0"',(ROOT/"pyproject.toml").read_text())
if __name__=="__main__":unittest.main()
