"""Tests for the 275 translated languages and the honest registry
toward the 7,170 living languages of Ethnologue 2026."""
import unittest

import automation_toolkit as tk
from automation_i18n import translation_coverage_report, translation_quality_check
from automation_languages import essential_phrase_pack
from automation_language_registry import (
    ETHNOLOGUE_2026_LIVING_LANGUAGES,
    REGISTERED_LANGUAGES,
    SIGN_LANGUAGES,
    language_registry_report,
    language_status,
    parse_iso6393_table,
)

NEW_CODES = [
    "ak", "an", "as", "ast", "ba", "bi", "bm", "ceb", "ckb", "co",
    "ee", "ff", "fj", "fo", "fy", "gn", "gsw", "ia", "ie", "ilo",
    "io", "lg", "ln", "nan", "nb", "nn", "ny", "oc", "om", "or",
    "pap", "qu", "rm", "rn", "sa", "sc", "ti", "tk", "tn", "to",
    "tpi", "tt", "ty", "wa", "wo", "yue",
]


class TestNewLanguages185(unittest.TestCase):
    def test_new_phrase_packs_complete(self):
        self.assertEqual(len(NEW_CODES), 46)
        for code in NEW_CODES:
            pack = essential_phrase_pack(code)
            self.assertTrue(pack["ok"], code)
            self.assertEqual(len(pack["phrases"]), 10, code)
            self.assertTrue(all(pack["phrases"].values()), code)
            self.assertIn("native_speaker_review", pack["review_status"])

    def test_new_core_catalogs_complete(self):
        for code in NEW_CODES:
            check = translation_quality_check(code)
            self.assertTrue(check["complete_core_catalog"], code)
            self.assertEqual(check["missing_keys"], [], code)

    def test_names_and_rtl(self):
        self.assertEqual(essential_phrase_pack("Guarani")["code"], "gn")
        self.assertEqual(essential_phrase_pack("Quechua")["code"], "qu")
        self.assertEqual(essential_phrase_pack("ckb")["direction"], "rtl")


class TestLanguageRegistry(unittest.TestCase):
    def test_registry_toward_ethnologue_target(self):
        report = translation_coverage_report()
        self.assertEqual(report["language_count"], 275)
        registry = report["registry"]
        self.assertEqual(registry["target_living_languages"], 7170)
        self.assertEqual(ETHNOLOGUE_2026_LIVING_LANGUAGES, 7170)
        self.assertEqual(registry["translated_languages"], 275)
        self.assertEqual(
            registry["registered_languages"],
            len(REGISTERED_LANGUAGES) + len(SIGN_LANGUAGES),
        )
        self.assertEqual(
            registry["pending_native_translation"],
            len(REGISTERED_LANGUAGES) - 275,
        )
        self.assertLess(registry["translated_percent_of_target"], 100)
        # Every living language in the public ISO 639-3 table is
        # registered by code and name; none is left out.
        self.assertEqual(registry["iso_living_individual_languages"], 7016)
        self.assertEqual(registry["iso_living_macrolanguages"], 62)
        self.assertEqual(registry["sign_languages_registered"], 155)
        self.assertEqual(registry["registered_languages"], 7095)
        self.assertEqual(registry["not_yet_registered_estimate"], 75)

    def test_pending_and_sign_language_never_faked(self):
        translated = translation_coverage_report()["registry"]["translated_codes"]
        # Chuvash and Tibetan were not translated: pending, not invented.
        self.assertEqual(language_status("cv", translated),
                         "pending_native_translation")
        self.assertEqual(language_status("bo", translated),
                         "pending_native_translation")
        self.assertFalse(essential_phrase_pack("cv")["ok"])
        # Libras: interpreter required, signs never invented.
        self.assertEqual(language_status("bzs", translated),
                         "sign_language_interpreter_required")
        self.assertEqual(language_status("gn", translated),
                         "translated_native_review_pending")
        self.assertEqual(language_status("zzz", translated),
                         "not_registered_yet")

    def test_parse_iso6393_table_living_only(self):
        table = (
            "Id\tPart1\tScope\tLanguage_Type\tRef_Name\n"
            "por\tpt\tI\tL\tPortuguese\n"
            "bzs\t\tI\tL\tBrazilian Sign Language\n"
            "lat\tla\tI\tH\tLatin\n"
            "bad-row\n"
        )
        parsed = parse_iso6393_table(table)
        self.assertTrue(parsed["ok"])
        self.assertEqual(parsed["languages"], {"por": "Portuguese"})
        self.assertEqual(parsed["sign_languages"],
                         {"bzs": "Brazilian Sign Language"})
        self.assertEqual(parsed["living_count"], 2)
        self.assertFalse(parse_iso6393_table("")["ok"])
        # Exported through the toolkit too.
        self.assertTrue(tk.parse_iso6393_table(table)["ok"])
        self.assertEqual(
            tk.language_registry_report(["pt"])["target_living_languages"],
            7170,
        )


if __name__ == "__main__":
    unittest.main()


class TestNewLanguages185Batch(unittest.TestCase):
    NEW185 = ["bho","bjn","crh","csb","fur","hil","hsb","jam","kok","kri",
              "lad","li","mai","mfe","min","mwl","nap","nd","nds","niu",
              "nso","pam","pcd","pcm","pdc","pis","prs","rar","scn","sco",
              "ss","szl","tet","tkl","tok","tw","vec","vls","war"]

    def test_batch_phrase_packs_and_catalogs(self):
        self.assertEqual(len(self.NEW185), 39)
        for code in self.NEW185:
            pack = essential_phrase_pack(code)
            self.assertTrue(pack["ok"], code)
            self.assertEqual(len(pack["phrases"]), 10, code)
            self.assertTrue(all(pack["phrases"].values()), code)
            check = translation_quality_check(code)
            self.assertTrue(check["complete_core_catalog"], code)

    def test_batch_alias_and_rtl(self):
        self.assertEqual(essential_phrase_pack("Dari")["code"], "prs")
        self.assertEqual(essential_phrase_pack("prs")["direction"], "rtl")
        self.assertEqual(essential_phrase_pack("Tetum")["code"], "tet")


class TestMizo186(unittest.TestCase):
    def test_mizo_pack_and_catalog(self):
        pack = essential_phrase_pack("Mizo")
        self.assertTrue(pack["ok"])
        self.assertEqual(pack["code"], "lus")
        self.assertEqual(len(pack["phrases"]), 10)
        self.assertTrue(translation_quality_check("lus")["complete_core_catalog"])


class TestAllLanguagesAtOnce275(unittest.TestCase):
    NEW275 = ['ace', 'aeb', 'afb', 'ajp', 'anp', 'apc', 'apd', 'arq', 'ary', 'arz', 'awa', 'ay', 'azb', 'bcl', 'bem', 'bgc', 'bjj', 'br', 'bra', 'bua', 'ch', 'dgo', 'doi', 'dsb', 'dty', 'dyu', 'egl', 'fkv', 'gbm', 'gcr', 'gv', 'hak', 'hif', 'hne', 'iba', 'kab', 'kea', 'ki', 'krc', 'krl', 'ksh', 'kum', 'ltg', 'mag', 'nah', 'nog', 'pag', 'pi', 'pms', 'qug', 'quh', 'quy', 'quz', 'raj', 'rcf', 'rgn', 'rom', 'rue', 'rup', 'sah', 'sas', 'sck', 'sdc', 'sdh', 'se', 'sgs', 'skr', 'sli', 'srn', 'stq', 'swb', 'swg', 'tiv', 'tly', 'tog', 'ts', 'tum', 'tvl', 'tyv', 'tzm', 'udm', 'uzn', 've', 'vep', 'vro', 'xal', 'xog', 'yua', 'za']

    def test_new_phrase_packs_complete(self):
        self.assertEqual(len(self.NEW275), 89)
        for code in self.NEW275:
            pack = essential_phrase_pack(code)
            self.assertTrue(pack["ok"], code)
            self.assertEqual(len(pack["phrases"]), 10, code)
            self.assertTrue(all(pack["phrases"].values()), code)

    def test_new_core_catalogs_complete(self):
        for code in self.NEW275:
            check = translation_quality_check(code)
            self.assertTrue(check["complete_core_catalog"], code)
            self.assertEqual(check["missing_keys"], [], code)

    def test_new_aliases_and_rtl(self):
        self.assertEqual(essential_phrase_pack("Breton")["code"], "br")
        self.assertEqual(essential_phrase_pack("Egyptian Arabic")["code"], "arz")
        self.assertEqual(essential_phrase_pack("arz")["direction"], "rtl")
        self.assertEqual(essential_phrase_pack("sdh")["direction"], "rtl")
