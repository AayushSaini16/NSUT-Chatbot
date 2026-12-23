import unittest
from prepare import clean, split, chunks
from retriever import fuse, BM25Search
from rag_chat import prepare, finish_answer


class Pipeline(unittest.TestCase):
    def test_clean(self):
        doc = dict(
            source_type="html", source_url="one", title="Course", text="read more\nCSE"
        )
        unique = clean([doc, dict(doc, source_url="two", text="cse")])
        self.assertEqual(unique[0]["alternative_urls"], ["two"])
        self.assertEqual(len(unique), 1)
        self.assertIn("Title: Course", next(chunks(unique))["embedding_text"])

    def test_chunks(self):
        self.assertEqual(len(list(split("x" * 1000))), 1)
        parts = list(split("x" * 2000))
        self.assertEqual([len(x) for x in parts], [1000, 1000, 400])

    def test_fusion(self):
        rows = list(
            chunks(
                clean(
                    [
                        dict(
                            source_type="html",
                            source_url="one",
                            text="Scholarships at NSUT",
                            title="Aid",
                        )
                    ]
                )
            )
        )
        hits = BM25Search(rows).search("scholarship")
        self.assertEqual(len(fuse(hits, hits)), 1)
        self.assertAlmostEqual(fuse(hits, hits)[0]["score"], 2 / 61)

    def test_fallback(self):
        reply, hits = prepare("Unrelated", [{"rerank_score": -5}])
        self.assertTrue(reply)
        self.assertEqual(hits, [])

    def test_sources(self):
        self.assertEqual(
            finish_answer("Where?", [{"url": "one"}, {"url": "one"}], "Delhi"),
            ("Delhi", ["one"]),
        )
