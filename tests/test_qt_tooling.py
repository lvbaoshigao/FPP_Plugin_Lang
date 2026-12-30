"""Complete Qt packages must never silently fall back to another language."""
import copy
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build
import plugin_data as data
import qt_data as qt


class CompleteQtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reference = qt.load_qt_reference()
        cls.manifests = {locale: qt.assemble_qt(locale) for locale in data.LOCALES}

    def test_all_five_complete_packs_fit_unmodified_host_limits(self):
        self.assertGreater(len(self.reference["strings"]), 1700)
        base = data.assemble()
        for locale, manifest in self.manifests.items():
            with self.subTest(locale=locale):
                self.assertEqual(manifest["id"], base["id"] + ".qt." + locale.lower())
                self.assertEqual(manifest["languages"], [locale])
                self.assertEqual(manifest["required_capabilities"], data.CAPABILITIES + [qt.QT_CAPABILITY])
                self.assertEqual(manifest["permissions"], base["permissions"])
                self.assertEqual(len(manifest["language_packs"]), 1)
                pack = manifest["language_packs"][0]
                self.assertEqual(set(pack["strings"]), set(self.reference["strings"]))
                qt.validate_qt_strings({key: pack["strings"][key] for key in self.reference["strings"]}, self.reference)
                self.assertLessEqual(len(data.compact(pack["strings"]).encode()), data.STRINGS_BUDGET)
                self.assertLessEqual(len(data.pretty_bytes(manifest)), data.MANIFEST_BUDGET)

    def test_missing_or_foreign_translation_keys_are_rejected(self):
        reference = self.reference
        strings = data.read_json(data.ROOT / "qt-locales/de.json")
        missing = dict(strings)
        del missing[next(iter(strings))]
        foreign = dict(strings, qt0000000000000000="unexpected")
        for invalid in (missing, foreign):
            with self.assertRaisesRegex(ValueError, "complete UI catalog"):
                qt.validate_qt_strings(invalid, reference)

    def test_placeholder_multiplicity_and_localized_number_markers_are_preserved(self):
        reference = {"strings": {"sample": {"zh": "%1 %1 %L2", "placeholders": ["%1", "%1", "%L2"]}}}
        qt.validate_qt_strings({"sample": "%L2, %1, %1"}, reference)
        for value in ("%1 %L2", "%1 %1 %2", "%1 %1 %L2 %3"):
            with self.assertRaisesRegex(ValueError, "placeholders differ"):
                qt.validate_qt_strings({"sample": value}, reference)
        reference = {"strings": {"sample": {"zh": "{i} {i0} {n} {i:03}", "placeholders": []}}}
        with self.assertRaisesRegex(ValueError, "variable syntax"):
            qt.validate_qt_strings({"sample": "{i} {i0} {n}"}, reference)

    def test_full_qt_package_uses_real_sdk_envelope(self):
        manifest = self.manifests["de"]
        package = build.sdk_rebuild(build.resolve_sdk(), manifest)
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "complete.fppplugin"
            output.write_bytes(package)
            self.assertEqual(data.verify_package(output, manifest), data.sha256(package))
            changed = copy.deepcopy(manifest)
            key = next(iter(self.reference["strings"]))
            changed["language_packs"][0]["strings"][key] += "changed"
            with self.assertRaisesRegex(ValueError, "differs"):
                data.verify_package(output, changed)
