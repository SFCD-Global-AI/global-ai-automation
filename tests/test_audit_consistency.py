"""Audit consistency (2026-12-29): public numbers, links, demo, packaging.

These tests lock the numbers shown to the public to the code itself, so a
stale scoreboard (or a typo like 1160 robot families) fails the suite
instead of reaching readers. Historical, dated numbers in CHANGELOG.md
and in the Kaggle tables of TESTING.md are intentionally not checked.
"""
import ast
import subprocess
import sys
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


def _read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def _suite_count():
    loader = unittest.TestLoader()
    suite = loader.discover(str(ROOT / "tests"))
    return suite.countTestCases()


class PublicNumbersTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import automation_robot_control as robots
        import automation_toolkit as toolkit
        cls.recipes = len(toolkit.list_recipes())
        cls.families = len(robots.ROBOT_CATALOG)
        cls.tests = _suite_count()
        cls.tests_fmt = f"{cls.tests:,}"

    def test_no_inflated_or_stale_family_counts(self):
        for name in ("README.md", "README.pt-BR.md", "llms.txt",
                     "TESTING.md", "WHAT_IT_DOES_NOT_DO.md",
                     "docs/index.html"):
            text = _read(name)
            self.assertNotIn("1160", text, name)
            self.assertIsNone(re.search(r"(?<!\d)60 robot families", text),
                              name)
            self.assertIsNone(re.search(r"(?<!\d)60 famílias", text), name)
            self.assertNotIn("(60 families)", text, name)

    def test_scoreboards_match_code(self):
        for name in ("README.md", "TESTING.md", "docs/index.html"):
            text = _read(name)
            self.assertIn(self.tests_fmt, text, name)
            self.assertIn(f"{self.recipes:,}", text, name)
            self.assertIn(str(self.families), text, name)
            self.assertIn("275", text, name)

    def test_status_lines_match_code(self):
        for name in ("README.md", "llms.txt", "WHAT_IT_DOES_NOT_DO.md"):
            text = _read(name)
            self.assertTrue(
                self.tests_fmt in text or str(self.tests) in text, name)

    def test_translated_readmes_language_count(self):
        self.assertIn("275", _read("README.pt-BR.md"))
        self.assertIn("275", _read("README.es.md"))
        self.assertNotIn("em 100", _read("README.pt-BR.md"))
        self.assertNotIn("en 100", _read("README.es.md"))


class DocsWorkTest(unittest.TestCase):
    def test_readme_python_snippets_run(self):
        blocks = re.findall(r"```python\n(.*?)```", _read("README.md"),
                            re.S)
        self.assertGreaterEqual(len(blocks), 3)
        # Subprocess: snippets register recipes; keep this process clean.
        for index, block in enumerate(blocks):
            result = subprocess.run(
                [sys.executable, "-c", block], cwd=ROOT,
                capture_output=True, text=True, timeout=60)
            self.assertEqual(result.returncode, 0,
                             f"snippet {index}: {result.stderr[-500:]}")

    def test_internal_links_exist(self):
        broken = []
        for path in list(ROOT.glob("*.md")) + [ROOT / "docs/index.html"]:
            text = path.read_text(encoding="utf-8", errors="ignore")
            links = (re.findall(r"\]\(([^)]+)\)", text)
                     + re.findall(r'href="([^"]+)"', text))
            for link in links:
                link = link.strip().strip("<>")
                if link.startswith(("http://", "https://", "#",
                                    "mailto:")) or not link:
                    continue
                target = link.split("#")[0].split("?")[0]
                if target and not (path.parent / target).exists():
                    broken.append((path.name, link))
        self.assertEqual(broken, [])

    def test_creator_stays_anonymous_in_public_docs(self):
        for path in list(ROOT.glob("*.md")) + [ROOT / "llms.txt",
                                               ROOT / "docs/index.html"]:
            text = path.read_text(encoding="utf-8", errors="ignore")
            self.assertIsNone(re.search(r"\bSan\b", text), path.name)


class DemoTest(unittest.TestCase):
    def test_demo_self_contained_and_wired(self):
        html = _read("docs/index.html")
        self.assertNotIn("https://", html)
        self.assertNotIn("fetch(", html)
        ids = re.findall(r'id="([^"]+)"', html)
        self.assertEqual(len(ids), len(set(ids)), "duplicate ids")
        refs = set(re.findall(r"\$\(['\"]#?([A-Za-z0-9_-]+)['\"]\)", html))
        self.assertEqual(sorted(r for r in refs if r not in ids), [])


class PackagingTest(unittest.TestCase):
    def test_pyproject_lists_every_module(self):
        listed = set(re.findall(r'"(automation_[a-z0-9_]+)"',
                                _read("pyproject.toml")))
        on_disk = {p.stem for p in ROOT.glob("automation_*.py")}
        self.assertEqual(on_disk - listed, set())

    def test_no_dead_imports_in_modules(self):
        offenders = []
        for path in sorted(ROOT.glob("automation_*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            imported = {}
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        imported[(alias.asname
                                  or alias.name).split(".")[0]] = node.lineno
                elif isinstance(node, ast.ImportFrom):
                    for alias in node.names:
                        if alias.name != "*":
                            imported[alias.asname or alias.name] = node.lineno
            used = {n.id for n in ast.walk(tree)
                    if isinstance(n, ast.Name)}
            text = path.read_text(encoding="utf-8")
            for name, line in imported.items():
                if name == "annotations":
                    continue
                if name not in used and text.count(name) <= 1:
                    offenders.append(f"{path.name}:{line}:{name}")
        self.assertEqual(offenders, [])


if __name__ == "__main__":
    unittest.main()
