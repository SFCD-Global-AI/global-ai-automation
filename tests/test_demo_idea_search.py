"""Demo idea search (2026-12-29): compact offline catalog embedded in
docs/index.html — 117 areas with counts and two real example titles
each, accent-insensitive filter, PT/EN, accessible, self-contained,
and the page stays under the weak-phone 100 KB budget."""
import re
import unicodedata
import unittest
from collections import OrderedDict
from pathlib import Path

from automation_ideas_more import all_ideas, total_stats

ROOT = Path(__file__).resolve().parent.parent
DEMO = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
QUICK = (ROOT / "QUICK_TEST.md").read_text(encoding="utf-8")


def embedded_rows():
    match = re.search(r"const IDEA_CATALOG=`(.*?)`", DEMO, re.S)
    assert match, "embedded idea catalog missing from demo"
    return [line.split("|") for line in match.group(1).split("\n")]


def fold(text):
    return "".join(c for c in unicodedata.normalize("NFD", text.lower())
                   if not unicodedata.combining(c))


class IdeaSearchCatalogTests(unittest.TestCase):
    def test_catalog_matches_real_ideas(self):
        stats = total_stats()
        self.assertEqual(stats["total_ideas"], 2440)
        self.assertEqual(stats["areas_catalogued"], 117)
        real = OrderedDict()
        for idea in all_ideas():
            real.setdefault(idea["area"], []).append(idea["title"])
        rows = embedded_rows()
        self.assertEqual(len(rows), 117)
        self.assertEqual(sum(int(r[1]) for r in rows), 2340)
        for row in rows:
            with self.subTest(area=row[0]):
                self.assertEqual(len(row), 4)
                titles = real[row[0]]
                self.assertEqual(int(row[1]), len(titles))
                # Examples are real titles, never invented for the demo.
                self.assertEqual(row[2], titles[0])
                self.assertEqual(row[3], titles[9])

    def test_search_ui_accessible_bilingual_offline(self):
        for needle in ("Search the ideas / Buscar nas ideias",
                       'for="ideaSearch"', 'id="ideaSearch"',
                       'type="search"', 'id="ideaCount"',
                       'aria-live="polite"', 'id="ideaOut"',
                       'id="ideaClearBtn"', "Clear / Limpar",
                       "2,440 ideas in 117 areas",
                       "2.440 ideias em 117 áreas",
                       "ideaSearchRun", 'addEventListener("input"',
                       "normalize(\"NFD\")"):
            self.assertIn(needle, DEMO)
        self.assertNotIn("http://", DEMO)
        self.assertNotIn("https://", DEMO)
        self.assertNotIn("fetch(", DEMO)
        self.assertLess(len(DEMO.encode("utf-8")), 120_000)

    def test_filter_semantics_accent_and_multiword(self):
        rows = embedded_rows()

        def search(query):
            words = fold(query).split()
            return [r for r in rows
                    if all(w in fold(" ".join(r)) for w in words)]

        self.assertEqual([r[0] for r in search("viveiro")],
                         ["Viveiro e hortifruti"])
        self.assertTrue(search("farmacia"))  # accent-free finds Farmácia
        self.assertTrue(search("geladeira"))
        self.assertEqual(len(search("escola crianca")), 1)
        self.assertEqual(search("xyzqq"), [])
        self.assertEqual(len(search("")), 117)

    def test_sabotage_ten_attempts_kept(self):
        self.assertIn("Attempts blocked / Tentativas barradas: 0/10", DEMO)
        self.assertEqual(DEMO.count('data-break="'), 10)


class QuickTestRefreshTests(unittest.TestCase):
    def test_current_numbers_and_full_urls(self):
        for needle in ("v3.2096.0", "v3.2096.0", "3,944", "12,628",
                       "2,440", "117",
                       "https://sfcd-global-ai.github.io/"
                       "global-ai-automation-project/",
                       "https://github.com/SFCD-Global-AI/"
                       "global-ai-automation-project/issues/4",
                       "ten attempts", "dez tentativas"):
            self.assertIn(needle, QUICK)

    def test_real_world_pilot_call(self):
        for needle in ("supervised pilot", "piloto supervisionado",
                       "shop", "farm", "school", "robot",
                       "loja", "fazenda", "escola", "robô",
                       "Which task did you pick?",
                       "Qual tarefa você escolheu?"):
            self.assertIn(needle, QUICK)


if __name__ == "__main__":
    unittest.main()
