# t4 Assembly verification / 語言包整合驗證

Date / 日期: 2026-12-09. This record verifies the actual maintained translation source and final data package, following the completed t1 contract, t2 translation, and t3 tooling tasks.

## Final package / 最終成品

- [traditional-chinese-1.0.0-preview.1.fppplugin](traditional-chinese-1.0.0-preview.1.fppplugin), **5,952 bytes**.
- SHA-256: **9a8b2b4d50f20db217c0e0b0162fa13349f49887bd5a5d377e096ad58a511075**.
- Candidate ID: io.github.lvbaoshigao.fpp.language-zh-hant; Version: 1.0.0-preview.1; target host constraint: =6.0.0-beta3+2.
- Official builder used the actual plugin root for --example. The root [manifest](../manifest.json) already contains all inline language strings, so no generated staging directory was needed for the direct SDK build.
- The existing versioned filename was retained as requested by the captain; no duplicate package was created just to match an illustrative filename.

## Commands and results / 命令與結果

From /data/home/git/plugin_FPP/Traditional_Chinese:

~~~sh
PYTHONDONTWRITEBYTECODE=1 python3 -B /data/home/git/FFmpeg_plus_plus/plugin_sdk/tools/build_plugin.py --example /data/home/git/plugin_FPP/Traditional_Chinese --output /data/home/git/plugin_FPP/Traditional_Chinese/dist/traditional-chinese-1.0.0-preview.1.fppplugin --self-test
FPP_SDK_ROOT=/data/home/git/FFmpeg_plus_plus/plugin_sdk python3 -B -m unittest discover -s tests -v
python3 -B tools/build.py --sdk-root /data/home/git/FFmpeg_plus_plus/plugin_sdk --check --output dist/traditional-chinese-1.0.0-preview.1.fppplugin
~~~

All commands exited **0**. The official SDK generated the package directly from the root manifest. Full local regression: **18 tests passed, 0 skipped** (1.200 seconds). Read-only package check performed two fresh real SDK builds and compared their complete bytes to the final package; they were identical.

三條命令全部 exit 0。官方 SDK 直接使用根清單生成成品；本地全量回歸 **18 項通過、0 項跳過**。唯讀自檢另外以真實 SDK 重新建置兩次，與最終成品完整位元組相同。

## Data and byte budgets / 資料及預算

| Measurement | Actual | Limit |
| --- | ---: | ---: |
| Maintained/inline translation keys | 302 | Exactly 302 |
| Root formatted manifest UTF-8 bytes | 16,403 | 262,144 |
| ZIP compact manifest UTF-8 bytes, including LF | 13,060 | 262,144 |
| Compact strings JSON UTF-8 bytes | 12,032 | 196,608 |
| Longest translation UTF-16 code units | 55 | 8,192 |
| Compressed package bytes | 5,952 | 16,777,216 |
| ZIP entries | 1 | This pack requires exactly root manifest.json |

The maintained [translation source](../locales/zh-Hant.json), generated root manifest strings, and decoded ZIP manifest were equal. There are no missing, unknown, duplicate, or empty keys; all four {n}/{q} templates pass. The package has only a regular root manifest.json; there is no WASM, executable module, additional resource, or file/network permission.

- Translation source SHA-256: ed8974e095f734cfe46282081ec55ba95727bec671330f25f7ecda6e68eb6871.
- Root manifest SHA-256: f6bc7b49c605348e120cde586f30a46f11ee5f748bab35393aa0fbf8162f0037.

The previous [build-info](traditional-chinese-1.0.0-preview.1.build-info.json) package fingerprint still matches the direct official rebuild. No translation or host source was edited. Full official SDK regressions and host import/language/lifecycle acceptance belong to t5 independent verification; this assembly task does not mark those checks as passed.
