# Traditional Chinese Language Pack

Adds **302 Traditional Chinese AppStrings translations** to FFmpeg Plus Plus: 298 getters and four parameter templates. It registers only the zh-Hant interface option, preserving the host's built-in English and Simplified Chinese. Plugin names and summaries have Chinese and English display metadata.

[繁體中文說明](README.md) · [Interface contract and source evidence (Chinese)](docs/contract.md) · [MIT license](LICENSE)

The local candidate is version **1.0.0-preview.1**, ID `io.github.lvbaoshigao.fpp.language-zh-hant`, with author display name FPP Language Pack Contributors. Namespace ownership, a real HTTPS source repository, and a pushed immutable commit must be confirmed before marketplace registration.

## Install and select the language

1. Build the source as described below to obtain the .fppplugin file. Check the host version and required capabilities first.
2. Enable the plugin system under Settings → Experimental Features, then open plugin management and import the package.
3. Review its name, version, language contribution, and permissions. Enable it and acknowledge the host's preview-stability prompt when shown.
4. Under Settings → Interface Language, select 繁體中文. Importing alone does not select the language.
5. Main navigation should read 專案, 處理佇列, 設定, and 外掛. Select built-in English or Simplified Chinese to change back.

Plugin Language independently controls plugin names, summaries, and similar display metadata. Selecting it does not switch the application interface. Disabling or uninstalling the pack, or turning off the plugin system, removes the contribution and selects an available built-in language. The host may keep the saved zh-Hant preference and restore it when the pack is enabled again.

If the option is missing, check the plugin-system switch, this pack's enabled state, host compatibility, and other enabled packs for the same locale. For a locale conflict, the first pack after sorting by pluginId wins; later packs do not fill its missing keys.

## Build and verify

Normal builds need **Python 3.9+, its standard library, and the matching FPP plugin SDK**. This package has no WASM or nodes and requires no clang, Node.js, network access, or running WASM backend. The tools download nothing and do not modify the host.

Run from this plugin directory:

~~~sh
python3 -B tools/build.py --sdk-root /data/home/git/FFmpeg_plus_plus/plugin_sdk
FPP_SDK_ROOT=/data/home/git/FFmpeg_plus_plus/plugin_sdk python3 -B -m unittest discover -s tests -v
python3 -B tools/build.py --sdk-root /data/home/git/FFmpeg_plus_plus/plugin_sdk --check --output dist/traditional-chinese-1.0.0-preview.1.fppplugin
~~~

Replace the example absolute SDK path with your own. In PowerShell, set `$env:FPP_SDK_ROOT = 'C:\path\to\plugin_sdk'` before running the Python commands; Windows users can use `py -3` in place of `python3`.

SDK resolution uses `--sdk-root` first, then `FPP_SDK_ROOT`, then the neighboring FFmpeg_plus_plus/plugin_sdk directory in the original workspace layout. The build entry point locates plugin inputs relative to itself and works from other current directories. Run test discovery from the plugin root. Fingerprints pin file contents, so moving an identical SDK checkout does not affect the build.

The build orders the [single maintained translation source](locales/zh-Hant.json) using the [SDK key reference](reference/language-strings.json), combines it with the [manifest template](manifest.template.json), and calls the **real SDK build_plugin.py --self-test twice**, comparing the complete ZIP bytes. Only successful validation and identical builds write the [generated root manifest](manifest.json) and dist output. Commit the root manifest with the source so marketplace tools can inspect it immediately after cloning. Regenerate it instead of editing it.

The default output is `dist/traditional-chinese-1.0.0-preview.1.fppplugin`. An adjacent `traditional-chinese-1.0.0-preview.1.build-info.json` records package, source, and SDK SHA-256 fingerprints plus Python and zlib versions. Installation ZIPs contain only root manifest.json with inline strings. The official SDK fixes ZIP timestamps and file permissions. Identical Python/zlib and locked SDK environments must reproduce the same bytes; compare compression output separately across zlib versions.

`--check` compares the committed root manifest and builds in a temporary directory without updating project files. Add `--output` to verify an existing package against a fresh SDK build as well. A missing or stale root manifest returns a nonzero exit status; run a normal build to regenerate it. A normal build also accepts `--output` for a custom .fppplugin destination.

The [local regression suite](tests/test_tooling.py) deliberately removes keys and parameters, adds unknown keys and placeholders, inserts empty strings and NUL, exceeds UTF-16/UTF-8 budgets, requests permissions, changes the SDK, and tampers with ZIP contents. It checks that those errors are rejected, verifies source/manifest/package consistency, and builds with an identical SDK in a different directory. These are data and build checks. Importing the final package, selecting it, fallback, and enable/disable behavior require separate host validation.

Maintainer commands for the full SDK and Flutter suites are in [contract section 6](docs/contract.md#6-可執行驗證入口與驗收責任). Full SDK Schema tests additionally require jsonschema/referencing and skip when unavailable. This plugin's build and local suite need neither dependency. Record skips separately from passes. Generate any missing SDK fixtures in a writable isolated copy.

## Coverage and limitations

The pack covers the current 302 extensible AppStrings keys, including navigation, settings, queue controls, and parts of the AI interface. Some host screens still choose hardcoded English or Simplified Chinese text, so those areas may retain their original language.

| Requested locale | With this pack enabled |
| --- | --- |
| zh-Hant | This Traditional Chinese pack |
| zh-Hant-TW, zh-Hant-HK | Parent lookup resolves to zh-Hant |
| ZH_hAnt_tw | Normalizes to zh-Hant-TW and uses this pack |
| zh-TW, zh-HK | Built-in zh; the host does not infer the Hant script |
| en, zh | Existing built-in English and Simplified Chinese |

The pack declares fallback=zh and direction=ltr. The protocol falls back to built-in Simplified Chinese for an omitted key, while an empty string displays as empty. This project's complete-pack checks reject missing keys and empty translations to catch maintenance mistakes.

aiModelCount and aiSearchResultsCount retain {n}; aiSearchingHint and aiNoSearchResultsHint retain {q}. The host uses literal replacement, with no ICU, plural, or printf syntax. Preserve translation line breaks, paths, proper names, and placeholders.

## Compatible versions

| Item | Local candidate declaration |
| --- | --- |
| Plugin version | 1.0.0-preview.1, IsPreview=true |
| Target host | 6.0.0-beta3+2; app_version =6.0.0-beta3+2 |
| Manifest/API | format_version=1, api_version=1 |
| Required capabilities | plugin_languages.v1, language_packs.v1 |
| Interface contribution | One zh-Hant pack, 302 keys |
| Permissions | File read=false, write=false; network=[] |

The conservative constraint targets the development contract's host version; it makes no claim about earlier or later releases. The host ignores +build metadata when comparing versions. Other beta3 builds may satisfy the equality constraint, so host validation must also record the actual build identity. Both language capabilities are required even when the version matches.

[The SDK lock](sdk.lock.json) pins the builder and language-key reference by content. If a fingerprint differs, first check that you selected the intended SDK. Do not automatically replace the lock merely to silence the error.

## Update

1. Edit the [translation source](locales/zh-Hant.json) for wording changes. Edit the [template](manifest.template.json) for display metadata, version, or compatibility declarations.
2. Run the build, full local suite, and `--check --output`. Commit the source, template, and regenerated [root manifest](manifest.json). dist is ignored by default; users rebuild from source.
3. For an SDK update, review builder, key-reference, capability, and host-interface differences. Run the official SDK suite in an isolated copy and validate the final package in the host. Then update the [reference snapshot](reference/language-strings.json), [SDK lock](sdk.lock.json), key/parameter checks, and compatibility declaration together. Print new fingerprints with the standard library, then enter reviewed values in the lock:

~~~sh
python3 -B -c 'import hashlib,pathlib,sys; p=pathlib.Path(sys.argv[1]); print(hashlib.sha256(p.read_bytes()).hexdigest())' /path/to/plugin_sdk/tools/build_plugin.py
python3 -B -c 'import hashlib,pathlib,sys; p=pathlib.Path(sys.argv[1]); print(hashlib.sha256(p.read_bytes()).hexdigest())' /path/to/plugin_sdk/reference/language-strings.json
~~~

4. Increase Version, rebuild, and reimport the new package. Confirm the host's replacement prompt and available language before enabling it. Keep a previous package if you need to roll back.
5. Marketplace registration must point to a real, readable HTTPS Git repository and a pushed full immutable commit, with source.path locating the plugin root. Confirm namespace ownership and manifest/version consistency before generating the market index. Remote pushes or PRs require explicit authorization. This source intentionally supplies no invented repository URL or commit.

## License

Translations, local tools, and documentation use the [MIT license](LICENSE). SDK reference materials are Copyright (c) 2026 lvbaoshigao; the original [MIT text](LICENSES/FPP-SDK-MIT.txt) and [attribution notice](NOTICE.md) are retained in the source. The installation ZIP contains the host manifest; licenses and instructions accompany the source distribution.
