# 本地建置驗證 / Local build verification

This record covers t3 build tooling and the maintained translation source available on 2026-12-09. / 此紀錄涵蓋 t3 建置工具及當時已交付的實際繁體譯文。

- Candidate / 本地候選: io.github.lvbaoshigao.fpp.language-zh-hant, version 1.0.0-preview.1.
- Target contract / 目標契約: FFmpeg Plus Plus 6.0.0-beta3+2, format_version=1, api_version=1.
- Environment / 環境: Python 3.13.5, Linux; exact zlib and source fingerprints are in the generated [build-info](../dist/traditional-chinese-1.0.0-preview.1.build-info.json).
- Package / [實際成品](../dist/traditional-chinese-1.0.0-preview.1.fppplugin): **5,952 bytes**.
- SHA-256: **9a8b2b4d50f20db217c0e0b0162fa13349f49887bd5a5d377e096ad58a511075**.
- Generated [root manifest](../manifest.json) embeds all 302 entries from [the maintained source](../locales/zh-Hant.json). The ZIP contains only compact root manifest.json, with a final LF, fixed SDK timestamp, and regular-file permissions.

Run from the plugin root / 從插件根目錄執行：

~~~sh
python3 -B tools/build.py --sdk-root /data/home/git/FFmpeg_plus_plus/plugin_sdk
FPP_SDK_ROOT=/data/home/git/FFmpeg_plus_plus/plugin_sdk python3 -B -m unittest discover -s tests -v
python3 -B tools/build.py --sdk-root /data/home/git/FFmpeg_plus_plus/plugin_sdk --check --output dist/traditional-chinese-1.0.0-preview.1.fppplugin
~~~

All three commands exited **0**. The build and check each invoked the real SDK CLI twice with --self-test and compared complete package bytes. The full local suite ran **18 tests, all passed, 0 skips**, including missing/unknown keys, all four parameter templates, UTF-16 and UTF-8 budgets, exact 256 KiB manifest boundary, extra permissions, stale root manifest, tampered ZIP, portable SDK relocation, and CLI execution from another directory. The relocation case built identical bytes with the same locked SDK files in a temporary location.

三條命令皆以 **0** 結束；建置及自檢各自以 --self-test 呼叫真實 SDK 兩次，完整 ZIP 位元組相同。本地 **18 項測試全部通過、0 項跳過**，涵蓋缺鍵／未知鍵、四個模板、UTF-16／UTF-8 預算、256 KiB 精確邊界、權限擴張、過期根清單、成品竄改、SDK 換路徑及不同工作目錄執行。SDK 移位後生成相同位元組。

Documentation links, bilingual six-topic structure, build --help, and Python 3.9 syntax compatibility were also checked. A preliminary synthetic fixture exercised 13 validator checks before translations arrived; it is superseded here by the actual-source suite and is not treated as plugin acceptance evidence.

雙語說明連結、六項文件提綱、建置 --help 及 Python 3.9 語法亦已檢查。譯文完成前曾以暫存合成資料驗證 13 項校驗器測試；本紀錄採用上述實際源檔的完整回歸結果。

These results validate package data and local build behavior. They do not establish final host import, language selection, fallback, enable/disable/uninstall behavior, Flutter regressions, or full SDK Schema acceptance; those belong to the downstream host verification. No host or marketplace source was modified, and no remote source URL, pushed commit, or publication is claimed.

此證據驗證資料與建置行為。最終宿主匯入、語言選擇、回退、啟停／卸載、Flutter 回歸與官方 SDK 全量 Schema 驗證由後續任務負責。本任務未修改宿主或市場，也未宣稱已有遠端來源、已推送提交或正式發佈。
