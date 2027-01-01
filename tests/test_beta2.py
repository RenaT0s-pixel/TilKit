import unittest, json, io, csv
from tilkit import normalize_text, process_dataset, Options, export_dataset, load_dictionary, lookup
from tilkit.dictionary import search_dictionary, dictionary_info
from tilkit.dataset import DatasetError

class BetaTwoTests(unittest.TestCase):
    def test_keep_different_metadata(self):
        r=process_dataset([{"text":"a","source":"one"},{"text":"a","source":"two"}],options=Options(drop_duplicates=True))
        self.assertEqual(r.report["output_rows"],2)
        self.assertEqual(r.report["protected_duplicates"],1)
        self.assertTrue(r.rows[1]["_tilkit"]["protected"])
    def test_allow_conflict_explicitly(self):
        r=process_dataset([{"text":"a","source":"one"},{"text":"a","source":"two"}],options=Options(drop_duplicates=True,drop_conflicting_duplicates=True))
        self.assertEqual(r.report["output_rows"],1)
        self.assertEqual(r.report["protected_duplicates"],0)
    def test_per_record_conflict(self):
        r=process_dataset([{"text":"a","id":1},{"text":"a","id":2},{"text":"a","id":1}],options=Options(drop_duplicates=True,compare_fields=("id",)))
        self.assertEqual(r.report["output_rows"],2)
        self.assertEqual(r.report["protected_duplicates"],1)
        self.assertTrue(r.rows[2]["_tilkit"]["excluded"])
    def test_keep_outer_paragraphs(self):
        self.assertEqual(normalize_text("\n  a  \n\n"),"\na\n\n")
    def test_trimmed_duplicate_dictionary_id(self):
        with self.assertRaises(DatasetError):load_dictionary(b"id,ky,ru,en,source,license\n1,a,b,c,own,CC0\n 1 ,d,e,f,own,CC0")
    def test_count_and_source(self):
        self.assertEqual(dictionary_info()["count"],11482)
        self.assertEqual(dictionary_info()["categories"]["annotation"],1590)
        self.assertEqual(dictionary_info()["human_verified"],0)
    def test_symbol_lookup(self):
        row=lookup("🐕")[0]
        self.assertEqual((row["ky"],row["ru"],row["en"]),("ит","собака","dog"))
    def test_common_term(self):
        self.assertTrue(any(e["en"]=="red apple" for e in lookup("яблоко","ru")))
    def test_browse_and_paging(self):
        p=search_dictionary(category="annotation");q=search_dictionary(category="annotation",offset=20)
        self.assertEqual(p["total"],1590)
        self.assertEqual(len(p["entries"]),20)
        self.assertFalse({e["id"] for e in p["entries"]}&{e["id"] for e in q["entries"]})
    def test_invalid_page(self):
        with self.assertRaises(ValueError):search_dictionary(offset=-1)
