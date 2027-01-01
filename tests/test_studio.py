import unittest
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from threading import Thread
import json
import base64
from tilkit.studio import Server,Handler

class StudioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=Server(("127.0.0.1",0),Handler)
        cls.thread=Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
        cls.url=f"http://127.0.0.1:{cls.server.server_address[1]}"
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.server.server_close();cls.thread.join()
    def post(self,path,payload,headers=None):
        return urlopen(Request(self.url+path,data=json.dumps(payload).encode(),headers={"Content-Type":"application/json",**(headers or {})}),timeout=5)
    def test_index(self):
        self.assertIn(b"TilKit Studio",urlopen(self.url,timeout=5).read())
    def test_info(self):
        self.assertGreaterEqual(json.load(urlopen(self.url+"/api/info",timeout=5))["dictionary"]["count"],200)
    def test_inspect(self):
        data=json.load(self.post("/api/inspect",{"format":"csv","base64":base64.b64encode(b"id,body\n1,hello").decode()}))
        self.assertEqual(data["fields"],["id","body"])
    def test_process(self):
        data=json.load(self.post("/api/process",{"text":" hello \nhello","options":{"drop_duplicates":True}}))
        self.assertEqual(data["report"]["output_rows"],1)
        self.assertEqual(data["preview"][1]["duplicate_of"],1)
    def test_export(self):
        r=self.post("/api/export",{"text":" hello ","export_format":"txt"})
        self.assertEqual(r.read(),b"hello\n")
    def test_dict(self):
        r=json.load(self.post("/api/dictionary",{"query":"Kyrgyzstan","language":"en"}))
        self.assertEqual(r["entries"][0]["id"],"region-KG")
    def test_bad_input(self):
        with self.assertRaises(HTTPError) as ctx:self.post("/api/process",{"format":"jsonl","text":"{bad"})
        self.assertEqual(ctx.exception.code,400)
    def test_reject_external_origin(self):
        with self.assertRaises(HTTPError) as ctx:self.post("/api/process",{"text":"a"},{"Origin":"https://example.com"})
        self.assertEqual(ctx.exception.code,403)
    def test_dictionary_paging(self):
        first=json.load(self.post("/api/dictionary",{"category":"annotation","offset":0}))
        second=json.load(self.post("/api/dictionary",{"category":"annotation","offset":20}))
        self.assertEqual(first["total"],1590)
        self.assertEqual(len(first["entries"]),20)
        self.assertFalse({r["id"] for r in first["entries"]}&{r["id"] for r in second["entries"]})
    def test_protected_duplicates(self):
        r=json.load(self.post("/api/process",{"format":"jsonl","text":'{"id":1,"text":"hi","source":"a"}\n{"id":2,"text":"hi","source":"b"}',"options":{"drop_duplicates":True}}))
        self.assertEqual(r["report"]["output_rows"],2)
        self.assertEqual(r["report"]["protected_duplicates"],1)
    def test_beta3_export_and_info(self):
        from tilkit import __version__
        info=json.load(urlopen(self.url+"/api/info",timeout=5))
        self.assertEqual(info["version"],__version__)
        self.assertEqual(info["export_mode"],"annotated")
        r=self.post("/api/export",{"text":" a ","export_format":"csv"})
        self.assertTrue(r.read().startswith(b"\xef\xbb\xbf"))
        r=self.post("/api/export",{"text":" a ","export_format":"jsonl","export_mode":"clean"})
        self.assertEqual(json.loads(r.read()),{"text":"a"})
    def test_beta3_flags_and_unknown_options(self):
        with self.assertRaises(HTTPError) as ctx:self.post("/api/process",{"text":"a","options":{"foo":True}})
        self.assertIn("Неизвестная настройка: foo",json.load(ctx.exception)["error"])
        result=json.load(self.post("/api/process",{"text":"кѳл\nСалам\nсалам.","options":{"fix_homoglyphs":True,"near_duplicates":True}}))
        self.assertEqual(result["preview"][0]["normalized"],"көл")
        self.assertIn("language",result["preview"][0])
        self.assertEqual(result["near_groups"][0]["rows"],[2,3])
    def test_beta3_skip_invalid_and_compare(self):
        result=json.load(self.post("/api/process",{"format":"jsonl","text":'{"id":1,"text":"hi"}\n{bad\n{"id":2,"text":"hi"}',"options":{"skip_invalid":True,"drop_duplicates":True}}))
        self.assertEqual(result["report"]["output_rows"],1)
        self.assertEqual(result["report"]["invalid_rows"],1)
        self.assertEqual(result["report"]["ignored_identifier_fields"],["id"])
    def test_beta4_studio_uncertain_and_parallel(self):
        data={"format":"jsonl","text":'{"text":"Салам","ru":"Привет"}\n{"text":"Салам","ru":"Здравствуйте"}\n{"text":"Россия."}',"options":{"language_filter":"ky","drop_duplicates":True}}
        r=json.load(self.post("/api/process",data))
        self.assertEqual(r["report"]["output_rows"],3)
        self.assertEqual(r["report"]["protected_duplicates"],1)
        data["options"]["language_filter_strict"]=True
        r=json.load(self.post("/api/process",data))
        self.assertEqual(r["report"]["output_rows"],2)

    def test_beta5_dictionary_and_identifier_suggestions(self):
        info=json.load(urlopen(self.url+"/api/info",timeout=5))
        self.assertEqual(info["dictionary"]["definition_count"],6349)
        d=json.load(self.post("/api/dictionary",{"query":"китеп","language":"ky"}))
        self.assertTrue(any(e.get("entry_type")=="definition" for e in d["entries"]))
        r=json.load(self.post("/api/process",{"format":"jsonl","text":'{"text":"Салам","difficulty":1}\n{"text":"Салам","difficulty":2}',"options":{"drop_duplicates":True}}))
        self.assertEqual(r["report"]["output_rows"],2)
        self.assertNotIn("difficulty",r["report"]["identifier_candidates"])
