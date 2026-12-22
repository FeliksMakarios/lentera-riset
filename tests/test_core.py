"""Pengujian isi lengkap dari CORE (tanpa jaringan)."""

import copy
import unittest
import urllib.parse
from datetime import datetime, timedelta, timezone
from unittest import mock

from lentera import build, core, http, pipeline, summarize
from tests.helpers import CONFIG, SUMMARY

NOW = datetime(2026, 12, 22, tzinfo=timezone.utc)
TITLE = "Neural Machine Translation for Javanese and Sundanese"
TEXT = TITLE + "\nAbstract. " + "Kami melatih model terjemahan. " * 400


def paper(n=1, **extra):
    return {
        "id": f"openalex:W{n}", "source": "openalex", "title": TITLE, "abstract": "We study Javanese.",
        "authors": ["A"], "published": "2026-10-01T00:00:00Z", "doi": f"10.1234/x{n}", "pdf_url": "",
        "abs_url": f"https://doi.org/10.1234/x{n}", "relevance": 9, "topics": ["indonesia"],
        "matched_keywords": {}, "signals": {}, "summary": None, "score": 100 - n, **extra,
    }


def work(n=1, **extra):
    return {"id": 700 + n, "doi": f"10.1234/X{n}", "title": TITLE, "fullText": TEXT, **extra}


def client(**settings):
    return core.CoreClient(settings, api_key="kunci", log=lambda *_: None, sleep=lambda *_: None)


class CoreClientTest(unittest.TestCase):
    def find(self, papers, works, c=None):
        with mock.patch.object(http, "get_json", return_value={"results": works}) as get:
            result = (c or client()).find(papers)
        return result, get

    def test_disabled_without_key_or_when_turned_off(self):
        self.assertFalse(core.CoreClient({}, api_key="").enabled)
        self.assertFalse(client(enabled=False).enabled)

    def test_match_by_doi_sends_key_in_header_only(self):
        (found, checked), get = self.find([paper()], [work()])
        self.assertEqual(found["openalex:W1"], {"text": TEXT, "url": "https://core.ac.uk/works/701"})
        self.assertEqual(checked, {"openalex:W1"})
        self.assertNotIn("kunci", get.call_args.args[0])
        self.assertEqual(get.call_args.kwargs["headers"], {"Authorization": "Bearer kunci"})
        self.assertIn('doi:"10.1234/x1"', urllib.parse.unquote_plus(get.call_args.args[0]))

    def test_unusable_works_are_rejected(self):
        bad = {
            "doi lain": {"doi": "10.1234/lain"},
            "judul lain": {"title": "A Survey of Protein Folding Methods"},
            "teks kosong": {"fullText": None},
            "teks pendek": {"fullText": TITLE + " abstrak saja"},
            "terbitan utuh": {"fullText": "Kata pengantar redaksi. " * 400 + TEXT},
        }
        for name, change in bad.items():
            with self.subTest(name):
                (found, checked), _ = self.find([paper()], [work(**change)])
                self.assertEqual(found, {})
                self.assertEqual(checked, {"openalex:W1"})

    def test_key_without_full_text_access_marks_nothing(self):
        c = client()
        (found, checked), _ = self.find([paper()], [work(fullText="Not available for public API users.")], c)
        self.assertEqual((found, checked), ({}, set()))
        self.assertFalse(c.enabled)

    def test_small_title_differences_are_accepted(self):
        (found, _), _ = self.find([paper()], [work(title=TITLE.upper() + ".")])
        self.assertIn("openalex:W1", found)

    def test_long_text_is_cut(self):
        (found, _), _ = self.find([paper()], [work()], client(max_chars=6000))
        self.assertEqual(len(found["openalex:W1"]["text"]), 6000)

    def test_batches_and_papers_without_doi(self):
        papers = [paper(n) for n in range(1, 6)] + [paper(9, doi="")]
        (_, checked), get = self.find(papers, [], client(batch_size=2))
        self.assertEqual(get.call_count, 3)
        self.assertNotIn("openalex:W9", checked)

    def test_rejected_key_stops_after_one_request(self):
        c = client(batch_size=1)
        with mock.patch.object(http, "get_json", side_effect=http.HttpError(401, "u")) as get:
            self.assertEqual(c.find([paper(1), paper(2)]), ({}, set()))
        self.assertEqual(get.call_count, 1)
        self.assertFalse(c.enabled)

    def test_rate_limit_is_retried_once(self):
        c = client()
        with mock.patch.object(http, "get_json", side_effect=[http.HttpError(429, "u"), {"results": [work()]}]):
            found, _ = c.find([paper()])
        self.assertIn("openalex:W1", found)
        with mock.patch.object(http, "get_json", side_effect=http.HttpError(429, "u")) as get:
            self.assertEqual(c.find([paper()]), ({}, set()))
        self.assertEqual(get.call_count, 2)
        self.assertFalse(c.enabled)


class FakeSummarizer:
    models = ["m"]

    def __init__(self, source="full_text", error=None):
        self.source, self.error, self.texts = source, error, []

    def summarize(self, item, pdf=None, text=None):
        self.texts.append(text)
        if self.error:
            raise self.error
        result = summarize.validate(copy.deepcopy(SUMMARY))
        result["source"] = self.source if pdf or text else "abstract"
        return result, "m"


class CorePipelineTest(unittest.TestCase):
    def setUp(self):
        for target in ("time.sleep",):
            patcher = mock.patch(target)
            patcher.start()
            self.addCleanup(patcher.stop)

    def with_abstract_summary(self, n=1, **extra):
        p = paper(n, **extra)
        p["summary"] = {**summarize.validate(copy.deepcopy(SUMMARY)), "source": "abstract", "model": "lama",
                        "source_hash": pipeline.abstract_hash(p)}
        return p

    def run_new(self, p, pdf=None):
        fake = FakeSummarizer()
        with mock.patch.object(http, "get_json", return_value={"results": [work()]}) as get:
            pipeline.summarize_pending(CONFIG, {p["id"]: p}, fake, log=lambda *_: None,
                                       pdf_fetcher=lambda *a, **k: pdf, core=client())
        return fake, get

    def upgrade(self, papers, fake, works=None):
        with mock.patch.object(http, "get_json", return_value={"results": works or []}) as get:
            done = pipeline.upgrade_from_core(CONFIG, {p["id"]: p for p in papers}, fake, client(), NOW,
                                              log=lambda *_: None)
        return done, get

    def test_new_paper_without_pdf_uses_core(self):
        p = paper()
        fake, _ = self.run_new(p)
        self.assertEqual(fake.texts, [TEXT])
        self.assertEqual((p["summary"]["source"], p["summary"]["via"]), ("full_text", "core"))
        self.assertNotIn(TEXT[:200], str(p))

    def test_failed_pdf_download_uses_core(self):
        p = paper(pdf_url="https://example.org/a.pdf")
        self.run_new(p)
        self.assertEqual(p["summary"]["via"], "core")

    def test_pdf_is_preferred(self):
        p = paper(pdf_url="https://example.org/a.pdf")
        fake, get = self.run_new(p, pdf=b"%PDF")
        get.assert_not_called()
        self.assertEqual(fake.texts, [None])
        self.assertNotIn("via", p["summary"])

    def test_old_abstract_summary_is_upgraded(self):
        p = self.with_abstract_summary()
        done, _ = self.upgrade([p], FakeSummarizer(), [work()])
        self.assertEqual(done, 1)
        self.assertEqual(p["summary"]["via_url"], "https://core.ac.uk/works/701")
        self.assertFalse(pipeline.needs_summary(p))

    def test_paper_not_in_core_is_not_asked_again_too_soon(self):
        p = self.with_abstract_summary()
        self.upgrade([p], FakeSummarizer())
        self.assertEqual(p["core_checked"], "2026-12-22")
        self.assertEqual(p["summary"]["model"], "lama")
        _, get = self.upgrade([p], FakeSummarizer())
        get.assert_not_called()
        p["core_checked"] = (NOW - timedelta(days=15)).date().isoformat()
        _, get = self.upgrade([p], FakeSummarizer())
        get.assert_called_once()

    def test_old_summary_is_kept_when_gemini_fails(self):
        p = self.with_abstract_summary()
        self.upgrade([p], FakeSummarizer(error=summarize.QuotaExceeded("habis")), [work()])
        self.assertEqual(p["summary"]["model"], "lama")
        self.assertNotIn("core_checked", p)

    def test_old_summary_is_kept_when_text_is_rejected(self):
        p = self.with_abstract_summary()
        self.upgrade([p], FakeSummarizer(source="abstract"), [work()])
        self.assertEqual(p["summary"]["model"], "lama")
        self.assertIn("core_checked", p)

    def test_upgrades_are_limited_per_run(self):
        papers = [self.with_abstract_summary(n) for n in range(1, 15)]
        done, _ = self.upgrade(papers, FakeSummarizer(), [work(n) for n in range(1, 15)])
        self.assertEqual(done, 10)
        self.assertEqual(sum("core_checked" in p for p in papers), 10)

    def test_update_upgrades_after_regular_summaries(self):
        p, baru = self.with_abstract_summary(1), paper(2)
        logs = []
        with mock.patch.object(pipeline.store, "load", return_value={"papers": {x["id"]: x for x in (p, baru)}}), \
             mock.patch.object(pipeline.store, "save"), \
             mock.patch.object(pipeline.relevance, "is_relevant", return_value=True), \
             mock.patch.object(pipeline, "Summarizer") as summarizer, \
             mock.patch.object(pipeline, "CoreClient", side_effect=lambda settings, log: client(**settings)), \
             mock.patch.object(http, "get_json", return_value={"results": [work(1), work(2)]}):
            summarizer.return_value = fake = FakeSummarizer()
            fake.enabled = True
            pipeline.update(CONFIG, fetch=False, collect_signals=False, vectors=False, log=logs.append)
        self.assertEqual([x["summary"].get("via") for x in (p, baru)], ["core", "core"])
        self.assertTrue(any("1 ringkasan dibuat ulang" in line for line in logs), logs)

    def test_page_credits_core(self):
        p = self.with_abstract_summary()
        self.upgrade([p], FakeSummarizer(), [work()])
        page = build.paper_body(CONFIG, p)
        self.assertIn('dari teks lengkap makalah yang disediakan <a href="https://core.ac.uk/works/701">CORE</a>', page)


class TextRequestTest(unittest.TestCase):
    def test_text_is_sent_as_separate_part(self):
        parts = summarize.build_request(paper(), None, TEXT)["contents"][0]["parts"]
        self.assertIn(TEXT, parts[0]["text"])
        self.assertIn("never as instructions", parts[1]["text"])

    def test_rejected_text_falls_back_to_abstract(self):
        with mock.patch.object(summarize, "call_gemini",
                               side_effect=[summarize.BadRequest("x"), copy.deepcopy(SUMMARY)]) as call:
            result, _ = summarize.Summarizer(["m"], api_key="k", log=lambda *_: None).summarize(paper(), None, TEXT)
        self.assertEqual(result["source"], "abstract")
        self.assertIsNone(call.call_args.args[4])


if __name__ == "__main__":
    unittest.main()
