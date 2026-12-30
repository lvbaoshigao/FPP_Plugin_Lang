"""Standard-library regression suite for the actual plugin sources and SDK output."""
import copy
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build as builder
import plugin_data as data


class LanguageDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reference = data.load_reference()
        cls.manifest = data.assemble()
        cls.strings = cls.manifest["language_packs"][0]["strings"]

    def test_all_five_sources_have_329_nonempty_keys_and_four_templates(self):
        self.assertEqual(len(self.reference["getters"]), 325)
        self.assertEqual(self.reference["methods"], data.METHODS)
        for pack in self.manifest["language_packs"]:
            with self.subTest(locale=pack["locale"]):
                self.assertEqual(len(pack["strings"]), 329)
                data.validate_strings(pack["strings"], self.reference)
                source = data.read_json(data.ROOT / "locales" / (pack["locale"] + ".json"))
                self.assertEqual(pack["strings"], source)

    def test_missing_and_unknown_keys_are_rejected(self):
        missing = dict(self.strings)
        del missing["navProjects"]
        with self.assertRaisesRegex(ValueError, "missing=navProjects"):
            data.validate_strings(missing, self.reference)
        unknown = dict(self.strings, nonexistentKey="錯誤")
        with self.assertRaisesRegex(ValueError, "unknown=nonexistentKey"):
            data.validate_strings(unknown, self.reference)

    def test_missing_or_wrong_method_parameter_is_rejected(self):
        for key, parameters in data.METHODS.items():
            for text in ("缺少參數", "錯誤 {unknown}", "錯誤 {" + parameters[0] + "} {extra}"):
                with self.subTest(key=key, text=text):
                    strings = dict(self.strings)
                    strings[key] = text
                    with self.assertRaisesRegex(ValueError, "invalid placeholders"):
                        data.validate_strings(strings, self.reference)

    def test_getter_parameters_and_malformed_braces_are_rejected(self):
        for text in ("{n}", "{q}", "{{n}}", "{n", "n}"):
            with self.subTest(text=text):
                strings = dict(self.strings, navProjects=text)
                with self.assertRaisesRegex(ValueError, "invalid placeholders"):
                    data.validate_strings(strings, self.reference)

    def test_parameter_values_stay_literal_in_single_replacement(self):
        # Exercise the maintained templates; host replacement integration is separate.
        for key, parameters in data.METHODS.items():
            parameter = parameters[0]
            token = "{" + parameter + "}"
            values = (0, 1, 27) if parameter == "n" else ('繁體中文', '換行\n"引號"', '{n}/{q}')
            template = self.strings[key]
            prefix, suffix = template.split(token, 1)
            self.assertEqual(template.count(token), 1)
            for value in values:
                with self.subTest(key=key, value=value):
                    self.assertEqual(template.replace(token, str(value)), prefix + str(value) + suffix)

    def test_empty_nul_nonstring_and_utf16_overflow_are_rejected(self):
        for text in ("", "  ", "\0", 42, "😀" * 4097):
            with self.subTest(text_type=type(text).__name__):
                strings = dict(self.strings, navProjects=text)
                with self.assertRaises(ValueError):
                    data.validate_strings(strings, self.reference)
        data.validate_strings(dict(self.strings, navProjects="😀" * 4096), self.reference)

    def test_strings_utf8_budget_is_enforced(self):
        strings = {key: "繁" * 300 for key in self.strings}
        for key, parameters in data.METHODS.items():
            strings[key] += "{" + parameters[0] + "}"
        with self.assertRaisesRegex(ValueError, "192 KiB"):
            data.validate_strings(strings, self.reference)

    def test_full_manifest_utf8_budget_is_enforced(self):
        manifest = copy.deepcopy(self.manifest)
        localized = manifest["Basic_info"]["localizations"]
        for letter in "abcdefghijklmnopqrstuvwxy":
            localized["a" + letter] = {"Name": "測試", "Summary": "繁" * 4096}
        with self.assertRaisesRegex(ValueError, "manifest exceeds 256 KiB"):
            data.validate_manifest(manifest, self.reference)

    def test_exact_manifest_serialization_budget_includes_final_lf(self):
        manifest = copy.deepcopy(self.manifest)
        localized = manifest["Basic_info"]["localizations"]
        for letter in "abcdefghijklmnopqrstuvwxy":
            localized["a" + letter] = {"Name": "x", "Summary": "繁" * 4096}
        for texts in list(localized.values()):
            if len(data.pretty_bytes(manifest)) <= data.MANIFEST_BUDGET:
                break
            texts["Summary"] = "x"
        slack = data.MANIFEST_BUDGET - len(data.pretty_bytes(manifest))
        for target in [texts for texts in localized.values() if texts["Summary"] == "x"]:
            addition = min(slack, 4095)
            target["Summary"] += "x" * addition
            slack -= addition
            if slack == 0:
                break
        self.assertEqual(len(data.pretty_bytes(manifest)), data.MANIFEST_BUDGET)
        data.validate_manifest(manifest, self.reference)
        next(texts for texts in localized.values() if len(texts["Summary"]) < 4096)["Summary"] += "x"
        with self.assertRaisesRegex(ValueError, "manifest exceeds 256 KiB"):
            data.validate_manifest(manifest, self.reference)

    def test_data_only_permissions_and_capabilities_cannot_expand(self):
        for field, value in (("module", "plugin.wasm"), ("Node_info", []), ("themes", [])):
            manifest = dict(self.manifest, **{field: value})
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "data only"):
                data.validate_manifest(manifest, self.reference)
        for permission in ("read", "write"):
            manifest = copy.deepcopy(self.manifest)
            manifest["permissions"]["files"][permission] = True
            with self.subTest(permission=permission), self.assertRaisesRegex(ValueError, "permissions"):
                data.validate_manifest(manifest, self.reference)
        manifest = copy.deepcopy(self.manifest)
        manifest["permissions"]["network"] = ["example.invalid"]
        with self.assertRaisesRegex(ValueError, "permissions"):
            data.validate_manifest(manifest, self.reference)
        manifest = copy.deepcopy(self.manifest)
        manifest["required_capabilities"].remove("language_packs.v1")
        with self.assertRaisesRegex(ValueError, "capabilities"):
            data.validate_manifest(manifest, self.reference)

    def test_five_interface_packs_and_all_localized_display_metadata(self):
        self.assertEqual(self.manifest["languages"], list(data.LOCALES))
        self.assertEqual(len(self.manifest["language_packs"]), 5)
        self.assertEqual(self.manifest["app_version"], "=6.0.0-beta3")
        self.assertTrue({"zh", "en", *data.LOCALES} <= set(self.manifest["Basic_info"]["localizations"]))
        manifest = copy.deepcopy(self.manifest)
        del manifest["Basic_info"]["localizations"]["en"]
        with self.assertRaisesRegex(ValueError, "display metadata"):
            data.validate_manifest(manifest, self.reference)

    def test_each_locale_is_required_and_cannot_be_duplicated_or_reordered(self):
        for index in range(5):
            for mutation in ("missing", "duplicate", "fallback", "unknown"):
                manifest = copy.deepcopy(self.manifest)
                if mutation == "missing":
                    manifest["language_packs"].pop(index)
                elif mutation == "duplicate":
                    manifest["language_packs"][index] = copy.deepcopy(manifest["language_packs"][(index + 1) % 5])
                elif mutation == "fallback":
                    manifest["language_packs"][index]["fallback"] = "fr"
                else:
                    manifest["language_packs"][index]["locale"] = "xx"
                with self.subTest(index=index, mutation=mutation), self.assertRaises(ValueError):
                    data.validate_manifest(manifest, self.reference)

    def test_missing_translation_in_any_locale_is_rejected(self):
        for index in range(5):
            manifest = copy.deepcopy(self.manifest)
            del manifest["language_packs"][index]["strings"]["navProjects"]
            with self.subTest(index=index), self.assertRaisesRegex(ValueError, "missing=navProjects"):
                data.validate_manifest(manifest, self.reference)

    def test_compatibility_declaration_matches_the_delivered_manifest(self):
        declaration = data.read_json(data.ROOT / "compatibility.json")
        self.assertEqual(declaration["plugin_version"], self.manifest["Basic_info"]["Version"])
        for key in ("app_version", "required_capabilities", "locales"):
            self.assertEqual(declaration[key], self.manifest["languages" if key == "locales" else key])
        self.assertEqual(declaration["keys_per_locale"], len(self.strings))
        self.assertEqual({client["id"] for client in declaration["clients"]},
                         {"flutter-desktop", "qt-desktop", "android-native"})

    def test_duplicate_keys_and_nonfinite_json_are_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "invalid.json"
            for source, expected in (('{"a":1,"a":2}', "duplicate JSON key"), ('{"a":NaN}', "invalid JSON constant")):
                path.write_text(source, encoding="utf-8")
                with self.subTest(source=source), self.assertRaisesRegex(ValueError, expected):
                    data.read_json(path)

    def test_assembly_rejects_stale_compatibility_and_nonempty_template_packs(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for relative in ("manifest.template.json", "sdk.lock.json", "compatibility.json", "reference", "locales"):
                source, destination = data.ROOT / relative, root / relative
                if source.is_dir():
                    shutil.copytree(source, destination)
                else:
                    shutil.copyfile(source, destination)
            declaration = data.read_json(root / "compatibility.json")
            declaration["plugin_version"] = "0.0.1"
            (root / "compatibility.json").write_bytes(data.pretty_bytes(declaration))
            with self.assertRaisesRegex(ValueError, "compatibility declaration"):
                data.assemble(root)
            shutil.copyfile(data.ROOT / "compatibility.json", root / "compatibility.json")
            template = data.read_json(root / "manifest.template.json")
            template["language_packs"][-1]["strings"] = {"navSettings": "stale"}
            (root / "manifest.template.json").write_bytes(data.pretty_bytes(template))
            with self.assertRaisesRegex(ValueError, "five empty packs"):
                data.assemble(root)

    def test_generated_root_manifest_matches_source_exactly(self):
        data.check_generated_manifest(data.ROOT / "manifest.json", self.manifest)
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "manifest.json"
            stale = copy.deepcopy(self.manifest)
            stale["language_packs"][0]["strings"]["navProjects"] = "舊資料"
            path.write_bytes(data.pretty_bytes(stale))
            with self.assertRaisesRegex(ValueError, "stale"):
                data.check_generated_manifest(path, self.manifest)


class SDKBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = data.assemble()
        cls.sdk = builder.resolve_sdk()
        cls.package = builder.sdk_rebuild(cls.sdk, cls.manifest)

    def test_real_sdk_build_is_reproducible_and_contains_only_inline_manifest(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "actual.fppplugin"
            path.write_bytes(self.package)
            self.assertEqual(data.verify_package(path, self.manifest), data.sha256(self.package))
            with zipfile.ZipFile(path) as archive:
                self.assertEqual(archive.namelist(), ["manifest.json"])
                self.assertEqual(archive.getinfo("manifest.json").date_time, (2026, 1, 1, 0, 0, 0))

    def test_tampered_package_translation_is_rejected(self):
        manifest = copy.deepcopy(self.manifest)
        manifest["language_packs"][0]["strings"]["navProjects"] = "被更改"
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "tampered.fppplugin"
            with zipfile.ZipFile(path, "w") as archive:
                entry = zipfile.ZipInfo("manifest.json")
                entry.external_attr = 0o100644 << 16
                archive.writestr(entry, data.package_manifest_bytes(manifest))
            with self.assertRaisesRegex(ValueError, "differs from maintained locale"):
                data.verify_package(path, self.manifest)

    def test_extra_files_or_duplicate_archive_entries_are_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "extra.fppplugin"
            path.write_bytes(self.package)
            with zipfile.ZipFile(path, "a") as archive:
                archive.writestr("plugin.wasm", b"unexpected")
            with self.assertRaisesRegex(ValueError, "only root manifest"):
                data.verify_package(path, self.manifest)

    def test_same_sdk_in_another_directory_works_and_changed_builder_is_rejected(self):
        lock = data.read_json(data.ROOT / "sdk.lock.json")
        with tempfile.TemporaryDirectory() as temporary:
            sdk_copy = Path(temporary) / "portable-sdk"
            for relative in lock["files"]:
                path = sdk_copy / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(self.sdk / relative, path)
            self.assertEqual(builder.resolve_sdk(sdk_copy), sdk_copy.resolve())
            self.assertEqual(builder.sdk_rebuild(sdk_copy, self.manifest), self.package)
            with (sdk_copy / "tools" / "build_plugin.py").open("a", encoding="utf-8") as stream:
                stream.write("\n# changed\n")
            with self.assertRaisesRegex(ValueError, "SDK fingerprint changed"):
                builder.resolve_sdk(sdk_copy)

    def test_build_and_check_cli_run_from_unrelated_directory(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "plugin"
            root.mkdir()
            for relative in ("manifest.template.json", "sdk.lock.json", "compatibility.json", "reference", "locales", "tools"):
                source, destination = data.ROOT / relative, root / relative
                if source.is_dir():
                    shutil.copytree(source, destination)
                else:
                    shutil.copyfile(source, destination)
            package = root / "dist" / "actual.fppplugin"
            command = [sys.executable, "-B", str(root / "tools" / "build.py"),
                       "--sdk-root", str(self.sdk), "--output", str(package)]
            for arguments in ([], ["--check"]):
                result = builder.subprocess.run(command + arguments, cwd=temporary, capture_output=True, text=True, timeout=60)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn("Passed: 5 locales × 329 keys", result.stdout)
            self.assertEqual(package.read_bytes(), self.package)
            info = data.read_json(package.with_suffix(".build-info.json"))
            self.assertTrue(info["repeated_sdk_builds_identical"])
            self.assertEqual(info["package_sha256"], data.sha256(self.package))
            self.assertEqual(info["locales"], list(data.LOCALES))
            self.assertEqual(info["keys_per_locale"], 329)
            self.assertTrue(all("locales/" + locale + ".json" in info["source_sha256"] for locale in data.LOCALES))


if __name__ == "__main__":
    unittest.main()
