# FFmpeg_plus_plus Multilingual Language Pack

Provides Traditional Chinese, Japanese, German, French and Korean translations for FFmpeg_plus_plus PC and Android clients. Version **1.2.0-preview.1** includes a universal base package with 329 entries per language and five separate Qt packages, each with **2,433 Qt UI entries**.

[简体中文](README.md) · [Interface contract](docs/contract.md) · [Verification record](docs/verification.md) · [MIT license](LICENSE)

## Languages and clients

| Language | Display name | Locale | Fallback |
| --- | --- | --- | --- |
| Traditional Chinese | 繁體中文 | `zh-Hant` | Simplified Chinese `zh` |
| Japanese | 日本語 | `ja` | English `en` |
| German | Deutsch | `de` | English `en` |
| French | Français | `fr` | English `en` |
| Korean | 한국어 | `ko` | English `en` |

| Client source directory | Target version | Source platform targets | Reviewed language interface |
| --- | --- | --- | --- |
| `FFmpeg_plus_plus` | `6.0.0-beta3` | Windows / Linux / macOS, Flutter desktop | 298 AppStrings getters and 4 parameterized methods |
| `FFmpeg_plus_plus-qt-ui-port` | Updated `6.0.0-beta3` build | Windows / Linux / macOS, Qt desktop | 2,433 canonical UI strings in extended packages, with legacy interface compatibility |
| `FFmpeg_plus_plus-mobile_UI` | `6.0.0-beta3` | Native Kotlin Android | 283 distinct static LanguageKeys.kt keys, plus direct navigation lookups |

Each language in the universal package contains 329 entries: the official SDK’s 302 entries and 27 additional Qt entries. Clients consume the text exposed by their own interfaces. Platform targets describe the source projects; see the [verification record](docs/verification.md) for executed checks and remaining platform validation. iOS support is not declared.

The manifest uses `format_version=1` and `api_version=1`, requires `plugin_languages.v1` and `language_packs.v1`, and declares **`app_version: "=6.0.0-beta3"`**. The client must satisfy both the version constraint and required capabilities. [compatibility.json](compatibility.json) provides the same compatibility declaration as structured data.

The plugin ID is `io.github.lvbaoshigao.fpp.multilingual`, displayed as “Multilingual Language Pack.” The old ID, `io.github.lvbaoshigao.fpp.language-zh-hant`, is a separate plugin identity and is not replaced or migrated automatically. Disable or uninstall the old pack before importing and enabling this version, then select the application language again to avoid duplicate locale contributions.

## Extended Qt packages

Qt users need the updated client with this change's runtime and caller fixes, advertising `qt_ui_strings.v1`. Updating the pack alone cannot extend the old client's 90-label interface. Both builds use `6.0.0-beta3`; the additional capability rejects older builds clearly.

Build with `python3 -B tools/build_qt.py --all` and verify with `python3 -B tools/build_qt.py --all --check`. Install `dist/qt-<locale>-1.2.0-preview.1.fppplugin` for `zh-Hant`, `ja`, `de`, `fr` or `ko`. Each package contributes one language named with a `· Qt` suffix. Install one or all five and select the application language. IDs use `io.github.lvbaoshigao.fpp.multilingual.qt.<lowercase-locale>`; the universal pack may coexist. Select the entry ending in `· Qt` in the Qt client. Flutter and Kotlin Android continue to use the universal package below.

The reviewed Qt vocabulary is maintained in `reference/qt-strings.json` and `qt-locales/*.json`. It covers settings, queues, quick configuration, projects, marketplace, themes, node library, property forms, logic dialogs and search help. User names and paths, external plugin text, raw backend errors and logs remain opaque. Coverage is measured against that explicit catalog, not every possible system or third-party message. Packages retain the existing 192 KiB strings and 256 KiB manifest limits; all five full locales cannot fit in one manifest.

## Universal package installation

1. Build or obtain `multilingual-1.2.0-preview.1.fppplugin`.
2. Enable the client’s plugin system and open plugin management. If the old ID is installed, disable or uninstall it before importing the new file.
3. Check the version and language contributions, enable the pack and acknowledge the host’s preview prompt. The manifest has `IsPreview=true`; importing alone does not enable the pack or select a language.
4. Open Application Language or Interface Language and choose 繁體中文, 日本語, Deutsch, Français or 한국어.

Plugin Language controls display information such as plugin names and summaries independently. Use the application language selector to change the application interface. The Qt and native Android clients store selections as `plugin:<id>/<locale>`, for example `plugin:io.github.lvbaoshigao.fpp.multilingual/ja`; choose the visible name in normal use rather than editing settings manually.

Disabling or removing the pack makes its contributions unavailable, and the client follows its built-in fallback rules. If options are missing, check the plugin-system switch, the pack’s enabled state, preview acknowledgement and client compatibility. Fonts are supplied by the device or selected in the host. This pack includes no fonts; choose a font with the required glyph coverage if Japanese, Korean or other text renders incorrectly.

## Build and check

Requires **Python 3.9+, its standard library and an FPP plugin SDK with approved fingerprints**. From the plugin root, run:

```sh
python3 -B tools/build.py
python3 -B -m unittest discover -s tests -v
python3 -B tools/build.py --check --output dist/multilingual-1.2.0-preview.1.fppplugin
```

The default SDK is the neighboring `../FFmpeg_plus_plus/plugin_sdk`. Set `FPP_SDK_ROOT` or pass the higher-priority `--sdk-root` to use another location. Approved SDK fingerprints cover all three neighboring client repositories, for example:

```sh
python3 -B tools/build.py --sdk-root ../FFmpeg_plus_plus-mobile_UI/plugin_sdk
python3 -B tools/build.py --sdk-root ../FFmpeg_plus_plus-qt-ui-port/plugin_sdk
```

On Windows, `py -3` can replace `python3`. In PowerShell, set `$env:FPP_SDK_ROOT = 'C:/path/to/plugin_sdk'`. Review SDK differences before changing fingerprints; changing the lock merely to bypass an error defeats the check.

The build validates all five key sets, nonempty translations, placeholders, manifest fields and size limits. It runs the real SDK’s `build_plugin.py --self-test` twice and compares complete ZIP bytes. Only successful validation and identical builds update:

- [manifest.json](manifest.json), the generated host manifest to commit with the source.
- `dist/multilingual-1.2.0-preview.1.fppplugin`, the installable package.
- An adjacent `.build-info.json`, recording source, SDK and package fingerprints and the build environment.

`--check` rebuilds in a temporary directory and checks the root manifest. With `--output`, it also verifies the existing package without updating project files. The installation ZIP contains only a root `manifest.json` with inline translations. It includes no executable code, WASM, nodes or fonts, requests no file or network permissions, and has no runtime dependencies. See the [build procedure](docs/build-verification.md).

## Maintenance and coverage

Maintain universal translations in [zh-Hant.json](locales/zh-Hant.json), [ja.json](locales/ja.json), [de.json](locales/de.json), [fr.json](locales/fr.json) and [ko.json](locales/ko.json). Maintain Qt translations in `qt-locales/*.json`; after changes to the Qt client vocabulary, refresh `reference/qt-strings.json` with `python3 -B tools/extract_qt_catalog.py`. Rebuild Qt packages with `python3 -B tools/build_qt.py --all` and run the same command with `--check`. Edit names, summaries and versions in [manifest.template.json](manifest.template.json), update [compatibility.json](compatibility.json) when needed, and rebuild the universal package. Do not edit the generated root manifest directly.

The [official key snapshot](reference/language-strings.json) is preserved unchanged; [additional client keys](reference/client-strings.json) are maintained separately. Interface updates should update the key set, all five translations, SDK lock, compatibility declaration and tests together. Preserve `{n}` or `{q}` in the four parameter templates; these use literal replacement rather than ICU or printf syntax. See the [interface contract](docs/contract.md).

The pack cannot replace hardcoded client text that does not query the language interface, third-party plugins’ own text, system dialogs or all dynamically assembled messages. “329 complete entries” describes key coverage, not full translation of every page. Fonts, layout, file pickers and language switching still need validation on the corresponding client and operating system.

`dist/` and agent working directories are excluded from Git. Keep temporary verification work outside the repository. Commit maintained sources, templates, compatibility declarations, tools, tests, documentation and the regenerated root manifest.

Translations, tools and documentation use the [MIT license](LICENSE). Original SDK attribution and licensing remain in [NOTICE.md](NOTICE.md) and [LICENSES/FPP-SDK-MIT.txt](LICENSES/FPP-SDK-MIT.txt).
