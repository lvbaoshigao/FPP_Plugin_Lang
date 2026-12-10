# 繁體中文語言包實作契約

此文件供翻譯、打包、驗證及審查成員引用。契約依本機宿主與市場工作區的實際文件及程式碼建立；證據行號為 2026-12-09 核對時的位置。它定義目前可擴充的 AppStrings 介面，不代表所有硬編碼介面文字均能翻譯，也不代表已完成實際語言包的宿主驗收。

## 1. 基線、授權與本地身分

- 插件工作目錄為 /data/home/git/plugin_FPP，插件子目錄固定為 Traditional_Chinese。專案要求編譯及全量測試通過、支援中文和英語、確保相容性；只可讀宿主原始碼，不能修改。依據：[專案規則](/data/home/git/plugin_FPP/README.MD#L3)。本契約的寫入範圍只有本文件。
- 宿主實際路徑為 /data/home/git/FFmpeg_plus_plus，版本為 **6.0.0-beta3+2**，Dart 要求 ^3.13.0、Flutter 要求 >=3.47.0。依據：[宿主版本與環境](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/pubspec.yaml#L4)。不可用路徑大小寫或文件中的歷史示例推斷別的發行版已具備語言包能力。
- 市場實際路徑為 /data/home/git/FPP_plugin。此市場登記可供 HTTPS Git 克隆的固定提交原始碼；用戶從原始碼自行建置後再匯入 .fppplugin。依據：[市場工作方式](/data/home/git/FPP_plugin/README.md#L3)、[原始碼交付](/data/home/git/FPP_plugin/README.md#L61)。
- 負責人已指定本地開發候選 ID **io.github.lvbaoshigao.fpp.language-zh-hant**；它符合宿主格式，但命名空間歸屬尚未由使用者確認。這是候選身分，不能宣稱已證實作者控制該命名空間。作者顯示名稱暫用 **FPP Language Pack Contributors**。
- 負責人已指定本地成果採 **MIT**，使用或改寫 SDK 建置器、參考資料時保留其 MIT 版權及授權文字。SDK 原始授權為 Copyright (c) 2026 lvbaoshigao，明定複本或實質部分須保留通知。依據：[SDK 授權](/data/home/git/FFmpeg_plus_plus/plugin_sdk/LICENSE#L1)。市場登記不改變作者的授權：[市場授權說明](/data/home/git/FPP_plugin/README.md#L91)。
- 本次實測 git rev-parse --show-toplevel --is-inside-work-tree 在插件工作目錄以 exit 128 回報非 Git 倉庫。因此沒有本插件可核實的 origin、HEAD 或已推送提交；不能用宿主或市場的遠端冒充本插件來源。這不阻擋本地翻譯、建置與測試，會阻擋正式市場登記。

## 2. 純資料清單與相容邊界

清單保留 format_version=1、api_version=1；純語言包省略 module 和 Node_info，沒有 WASM、節點、檔案或網路行為，不需要 clang、Node.js 或 WASM 後端在線。依據：[資料包指南](/data/home/git/FFmpeg_plus_plus/docs/development/plugin-data-packs.md#L7)、[清單節點與模組檢查](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_manifest.dart#L1038)、[無模組的 SDK 行為](/data/home/git/FFmpeg_plus_plus/plugin_sdk/tools/build_plugin.py#L663)。

本地實作清單須滿足以下項目：

| 項目 | 本地契約 | 證據 |
| --- | --- | --- |
| id | 使用上節候選 ID；最終更名須同步清單、封裝、自測及所有交付路徑 | [ID 格式及 128 上限](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_manifest.dart#L1384) |
| Basic_info | Name、Version、IsPreview、Summary；作者顯示名稱可用 Author | [必需欄位與限制](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_manifest.dart#L115) |
| Basic_info.localizations | 提供 zh、en 的 Name/Summary，可加 zh-Hant；保留必需的預設字串。中英支援亦包含說明文件及工具訊息，不要求另建 en/zh 介面包 | [顯示文字本地化](/data/home/git/FFmpeg_plus_plus/plugin_sdk/README.md#L84) |
| languages | 至少宣告 zh-Hant；若加 zh/en，表示插件顯示內容支援這些語言，不能視為已提供其介面 strings | [宣告與實際語言包的區別](/data/home/git/FFmpeg_plus_plus/docs/development/plugin-data-packs.md#L60) |
| required_capabilities | 同時包含 plugin_languages.v1、language_packs.v1 | [SDK 必需能力檢查](/data/home/git/FFmpeg_plus_plus/plugin_sdk/tools/build_plugin.py#L157) |
| language_packs | 一個 locale=zh-Hant、name=繁體中文、fallback=zh、direction=ltr 的完整包，302 個鍵置於同一 strings 物件 | [官方繁體示例](/data/home/git/FFmpeg_plus_plus/plugin_sdk/examples/language-zh-hant/manifest.json#L27) |
| permissions / dependencies | 檔案 read/write 均 false、network 為空、dependencies 為空；不引入無關能力 | [官方純語言示例](/data/home/git/FFmpeg_plus_plus/plugin_sdk/examples/language-zh-hant/manifest.json#L12) |
| app_version | 以實際驗證的目標建置決定；保守的本地候選為 =6.0.0-beta3+2，最終由驗證結果確認，不直接複製範例的 >=6.0.0-beta2 <7.0.0 | [相容聲明責任](/data/home/git/FFmpeg_plus_plus/docs/development/plugin-data-packs.md#L51)、[版本比較器](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_manifest.dart#L1272) |

宿主版本比較器使用空白分隔的 AND 比較式，支援 >=、<=、>、<、= 及單獨 *，不是一般 npm 的 ^ 或 || 表達式。SemVer 比較忽略 build metadata；=6.0.0-beta3+2 不能區別同一 beta3 下另一個 +build，所以測試記錄仍須載明實際宿主版本與建置識別。依據：[版本優先序比較](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_manifest.dart#L1236)。

能力支援與 app_version 都須通過，不能只由版本號推斷支援。宿主目前明列兩個語言能力，未知 required capability 會拒絕啟用，舊宿主可能連新增欄位也不接受。依據：[能力集合](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_manifest.dart#L892)、[相容性檢查](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_manifest.dart#L1113)、[管理器能力拒絕](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_manager.dart#L1390)、[舊宿主限制](/data/home/git/FFmpeg_plus_plus/plugin_sdk/README.md#L130)。

license、source 或市場 schema_version 不是宿主頂層清單欄位；不要為登記而把這些欄位塞入清單。授權放在原始碼授權文件並於市場登記聲明；原始碼資訊放入真實市場登記。依據：[宿主頂層欄位白名單](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_manifest.dart#L996)。

## 3. locale、缺譯回退與生命週期

normalizePluginLocale 先把底線轉連字號，主語言小寫，四字母 script 首字母大寫，兩字母 region 大寫，其他 subtag 小寫。例如 ZH_hAnt_tw → zh-Hant-TW，ZH_hant → zh-Hant。主語言限 2–8 個 ASCII 字母，後續 subtag 為 1–8 個 ASCII 字母數字，總長最多 63；不接收編碼後綴、斜線、空白或尾換行。依據：[實際歸一化程式](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_manifest.dart#L6)。languages 中歸一化重複會拒絕；同一插件的 language_packs 也不得出現重複 locale：[宣告去重](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_manifest.dart#L1160)、[語言包去重](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_manager.dart#L887)。

只有 zh-Hant 包啟用、fallback=zh 時：

| 請求 locale | 實際選用 | 缺少鍵時 | 包停用／卸載後 |
| --- | --- | --- | --- |
| zh-Hant | zh-Hant | 內置 zh | zh |
| ZH_hAnt_tw / zh-Hant-TW | zh-Hant-TW → zh-Hant | 內置 zh | zh |
| zh-Hant-HK | zh-Hant-HK → zh-Hant | 內置 zh | zh |
| zh-TW / zh-HK | zh；不會自行插入 Hant | 內置 zh | zh |
| 無效 locale / 未支援主語言 | en | 內置 en | en |

父鏈是刪除最末 subtag，不含地區到 script 的推斷，因此不必為 TW/HK 複製相同的 302 個鍵；也不能承諾 zh-TW 自動變繁體。effectiveLocale 選擇可用完整或父標籤；逐鍵 resolve 在同一父鏈中尋找，再使用 AppStrings 的內置 fallback。參見：[選擇與逐鍵回退](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_language_pack.dart#L139)、[父標籤實作](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_language_pack.dart#L188)、[AppStrings 建立與 fallback](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/theme/app_strings.dart#L14)。

fallback 只可為 en 或 zh，省略為 en。這是內置字串的選擇，不是插件 ID、任意 locale 或第二個包的名稱。空字串是有效內容並立即命中，若想保留內置內容須省略該鍵；本次完整包則要求 302 個鍵全部具有經審查的非空翻譯。依據：[en/zh 限制](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_language_pack.dart#L33)、[空字串命中行為](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_language_pack.dart#L172)。

安裝不會選中或套用語言。先在設定開啟實驗性插件，再匯入並啟用，之後在介面語言選擇繁體中文；若 IsPreview=true，啟用時須確認預覽穩定性提示。只有 featureEnabled、enabled、已驗證且相依有效的插件才能進入語言註冊表。停用、卸載或關閉插件系統會移除貢獻；儲存的 config.language 可仍保留原標籤，但 effectiveLocale 即時回到可用內置語言，重新啟用可能恢復原先選擇。因此不要宣稱停用必然改寫已儲存的語言偏好。依據：[啟用判斷](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_manager.dart#L109)、[啟停流程](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_manager.dart#L423)、[卸載流程](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_manager.dart#L538)、[註冊表重建](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/providers/app_state.dart#L73)、[語言選單寫入](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/pages/settings_page.dart#L3990)。

多個啟用插件提供同一規範化 locale 時，依 pluginId 排序，第一個包勝出；同 locale 的後續包不會補齊前包的缺譯。不同 locale 的父鏈仍可逐鍵回退。依據：[按 ID 排序](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/providers/app_state.dart#L73)、[首包保留](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_language_pack.dart#L126)。

「介面語言」與「插件語言」是兩個設定。後者預設跟隨介面，也可獨立指定；僅設定插件語言並不會切換應用介面。Basic_info 顯示欄位的回退為完整 locale → 父標籤 → en → 原始字串，與上述介面 strings 的 en/zh fallback 不同。依據：[兩個語言設定](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/pages/settings_page.dart#L4002)、[插件 locale](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/providers/app_state.dart#L66)、[顯示欄位回退](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_manifest.dart#L67)。Flutter 標準控制項優先使用框架已支援的 locale，不支援才採包的內置 fallback；LTR 本包應顯式宣告：[框架 locale 與方向](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/theme/app_locale.dart#L8)。

## 4. 302 鍵與參數模板

完整覆蓋集合等於 **298 個 String getter + 4 個參數方法 = 302 個唯一鍵**。本次比對 SDK getter 集與宿主 String getter 集完全一致；302 個 _tr 呼叫的鍵也與此集合完全一致，無遺漏、額外項或重複。bool getter isZh、lang/_locale 欄位、私有 _tr 方法及硬編碼 UI 不屬於翻譯鍵。

來源：[SDK 298 getter 清單](/data/home/git/FFmpeg_plus_plus/plugin_sdk/reference/language-strings.json#L4)、[SDK 四方法](/data/home/git/FFmpeg_plus_plus/plugin_sdk/reference/language-strings.json#L304)、[宿主首個 getter](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/theme/app_strings.dart#L24)、[宿主最後一個 getter](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/theme/app_strings.dart#L787)。完整逐鍵集合見本文件附錄。

| 方法鍵 | 參數型別 | 必須保留 | 宿主替換證據 |
| --- | --- | --- | --- |
| aiModelCount | int n | {n} | [模型數量](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/theme/app_strings.dart#L653) |
| aiSearchResultsCount | int n | {n} | [搜尋結果數量](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/theme/app_strings.dart#L624) |
| aiSearchingHint | String q | {q} | [搜尋中](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/theme/app_strings.dart#L630) |
| aiNoSearchResultsHint | String q | {q} | [無搜尋結果](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/theme/app_strings.dart#L638) |

四方法均先讀取模板，再 replaceAll 對應字面占位符；不支援 ICU、printf、其他參數名稱或 plural 語法。完整包的模板檢查須保留正確參數且不得引入未知占位符；getter 文字不應出現參數模板。n=0/1/多值及 q 含中文、換行、引號、{n}/{q} 等字面符號應直接替換一次，不能二次格式化或執行查詢內容。宿主解析器只做通用字串與大小檢查，不會保證鍵名存在或模板語義正確；本地自測須額外檢查集合和參數。

這 302 鍵定義「目前可擴充字串完整覆蓋」。宿主有大量以 lang/isZh 直接選擇的硬編碼 UI，純資料包無法改寫。交付及 README 不得聲稱全應用已完成繁體化。依據：[覆蓋範圍說明](/data/home/git/FFmpeg_plus_plus/docs/development/plugin-data-packs.md#L77)。

## 5. 欄位與字節預算

| 層級 | 精確限制 | 證據 |
| --- | --- | --- |
| envelope | 只接受 kind、schema_version、locale、name、fallback、direction、strings；kind=ffmpegpp.language，schema_version 必須為整數 1 | [envelope 白名單](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_language_pack.dart#L15) |
| 語言名稱 | 非空白、最多 120 UTF-16 code unit，不含 NUL | [文字驗證](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_language_pack.dart#L99) |
| strings | 1–4096 項；本包額外要求恰好 302 個目前支援的鍵 | [項目數](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_language_pack.dart#L53) |
| key | ^[A-Za-z][A-Za-z0-9_]{0,127}$，最多 128 ASCII 字元 | [鍵驗證](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_language_pack.dart#L60) |
| value | 必須為字串，空字串在協議中有效，最多 8192 UTF-16 code unit，不含 NUL | [值驗證](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_language_pack.dart#L62) |
| strings JSON | compact JSON 的 UTF-8 位元組 <=196608（192 KiB），包含鍵、引號與物件結構 | [宿主總額檢查](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_language_pack.dart#L71) |
| 清單 | 匯入清單實際 UTF-8 檔案 <=262144（256 KiB）；builder 寫入的最後 LF 也計入 | [builder 清單與 LF](/data/home/git/FFmpeg_plus_plus/plugin_sdk/tools/build_plugin.py#L500) |
| 語言宣告／包數 | languages 最多 32、language_packs 最多 64，歸一化後不得重複 | [語言宣告](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_manifest.dart#L1160)、[貢獻數量](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_manifest.dart#L1402) |
| required_capabilities | 最多 32 項、單項最多 128 字元，不得重複，格式 ^[a-z][a-z0-9_]*\.v[1-9][0-9]*$ | [能力語法](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_manifest.dart#L1061) |
| Basic_info | Name 120、Summary 4096、Author 120、Version 256；localizations 最多 32 個 locale，文字沿用各欄位上限 | [metadata 限制](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_manifest.dart#L125)、[本地化限制](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_manifest.dart#L35) |
| .fppplugin | ZIP <=16777216（16 MiB）、展開總額 <=33554432（32 MiB）、單檔 <=8388608（8 MiB）、最多 256 項 | [宿主常數](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_storage.dart#L12)、[SDK 實際封裝限制](/data/home/git/FFmpeg_plus_plus/plugin_sdk/tools/build_plugin.py#L518) |

UTF-16 code unit 與 UTF-8 byte 不同：多數漢字計 1 code unit、3 bytes，非 BMP 字元通常計 2 code unit。Python 檢查使用 len(text.encode('utf-16-le')) // 2，不可用 len(text) 冒充 Dart String.length；JSON UTF-8 預算使用 ensure_ascii=False、separators=(',', ':')、allow_nan=False 的序列化。依據：[SDK 精確文字檢查](/data/home/git/FFmpeg_plus_plus/plugin_sdk/tools/build_plugin.py#L38)、[compact 定義](/data/home/git/FFmpeg_plus_plus/plugin_sdk/tools/build_plugin.py#L22)。Schema 的 maxLength 不能替代宿主 UTF-16 和 UTF-8 語義驗證。

ZIP 路徑須為可移植 ASCII 相對路徑，禁止反斜線、絕對路徑、磁碟代號、空或點段、..、保留裝置名稱、符號連結、特殊檔案及大小寫衝突。純語言成品只需根層清單；建置器不會自動將 README 或授權正文加入 ZIP，它們應隨原始碼交付。依據：[宿主路徑檢查](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_storage.dart#L23)、[SDK 包內容選擇](/data/home/git/FFmpeg_plus_plus/plugin_sdk/tools/build_plugin.py#L500)、[SDK 封裝摘要](/data/home/git/FFmpeg_plus_plus/plugin_sdk/README.md#L191)。

## 6. 可執行驗證入口與驗收責任

### 已在本次契約研究中執行

工作目錄 /data/home/git/FFmpeg_plus_plus/plugin_sdk/tests：

~~~sh
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest -v \
  test_data_packs.DataPackTest.test_locale_normalization_and_duplicate_rejection \
  test_data_packs.DataPackTest.test_new_capability_is_required_but_old_manifest_stays_valid \
  test_data_packs.DataPackTest.test_language_empty_translation_is_valid_and_text_is_bounded \
  test_data_packs.DataPackTest.test_language_utf8_json_budget \
  test_data_packs.DataPackTest.test_reference_matches_current_appstrings
~~~

結果：**5 tests、全部通過、exit 0**。涵蓋 locale 歸一化及重複拒絕、能力宣告、空字串／8192 限制、192 KiB 邊界及參考 getter 一致性。測試入口證據：[語言邊界測試](/data/home/git/FFmpeg_plus_plus/plugin_sdk/tests/test_data_packs.py#L46)、[參考一致性測試](/data/home/git/FFmpeg_plus_plus/plugin_sdk/tests/test_data_packs.py#L190)。另外以唯讀程式比對完整宿主的 298 getter、4 個公開參數方法及 302 個唯一 _tr 鍵，差集為空。

工具探測確認本機有 /usr/bin/python3（3.13.5）、/opt/flutter/bin/flutter、/opt/flutter/bin/dart；此探測沒有證明 Flutter 版本、相依解析或測試可執行性。以上 SDK 回歸使用官方範例／參考，不是尚未實作的本插件成品驗證。

### 後續實作完成後執行

先用實際本地成品輸入建置器；不得把範例包通過冒充本插件通過。以下命令在任意目錄可用，前提是本插件清單已建立：

~~~sh
PYTHONDONTWRITEBYTECODE=1 python3 -B /data/home/git/FFmpeg_plus_plus/plugin_sdk/tools/build_plugin.py \
  --example /data/home/git/plugin_FPP/Traditional_Chinese \
  --output /tmp/traditional-chinese.fppplugin --self-test
~~~

data-only 的 --self-test 驗證宣告和資源，沒有 WASM 測試，也不能使用 --emit-wasm、--fixtures 或 --test-cases。依據：[參數限制](/data/home/git/FFmpeg_plus_plus/plugin_sdk/tools/build_plugin.py#L663)、[self-test 定義](/data/home/git/FFmpeg_plus_plus/plugin_sdk/tools/build_plugin.py#L757)。

SDK 全量回歸工作目錄 /data/home/git/FFmpeg_plus_plus/plugin_sdk：

~~~sh
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -v
~~~

完整 SDK 回歸含圖示 fixture，缺少 fixture 時應在可寫的 SDK 複本執行示例生成腳本，不修改只讀宿主；完整 Schema 回歸需要 jsonschema 與 referencing，缺少時會明確跳過，報告不得把 skipped 計為已驗證。依據：[完整回歸說明](/data/home/git/FFmpeg_plus_plus/docs/development/plugin-data-packs.md#L149)、[可選 Schema 測試](/data/home/git/FFmpeg_plus_plus/plugin_sdk/tests/test_schemas.py#L9)。

宿主既有 Flutter 回歸工作目錄 /data/home/git/FFmpeg_plus_plus/ffmpegpp_gui（或具相同建置內容的隔離複本），安裝好相依後執行：

~~~sh
flutter test --no-pub test/plugin_language_pack_test.dart test/plugin_language_settings_test.dart
~~~

這些既有案例涵蓋父標籤、逐鍵回退、框架 locale、RTL、設定選項、獨立插件語言、放大字級及分離視窗同步；多使用日語範例與直接註冊，不能代替本繁體成品的 ZIP 匯入、啟用與卸載整合測試。證據：[語言註冊回歸](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/test/plugin_language_pack_test.dart#L97)、[設定回歸](/data/home/git/FFmpeg_plus_plus/ffmpegpp_gui/test/plugin_language_settings_test.dart#L53)。本次 t1 未執行 Flutter 回歸，未宣稱宿主成品驗收。

驗證成員須對**最終生成的實際包**另行提供證據：安全解壓與清單；恰好 302 個非空鍵及無未知占位符；四模板替換；載入實際字串後檢查 zh-Hant、zh-Hant-TW、zh-Hant-HK；缺鍵回到內置 zh、空字串不回退；啟用後設定可選、選擇後至少主要導航顯示繁體；停用／卸載／插件總開關關閉後移除選項及生效字串；同 locale 衝突按 ID 決勝；必要時分離視窗同步。紀錄使用的是實際插件資料、哪個宿主建置、命令及結果。測試來源若在宿主以外暫存，應在報告保留可重現內容，不改宿主原始碼。

## 7. 市場交付與未決輸入

市場登記的唯一編輯入口是 catalog/<id>.json，由 build 生成 modules.json，兩者一併提交；modules/<id> 是可選 Git submodule，不是可任意複製原始碼的普通目錄。沒有真實來源時，不建立會進入有效列表的占位登記。依據：[市場目錄約定](/data/home/git/FPP_plugin/README.md#L65)、[市場三類 JSON](/data/home/git/FPP_plugin/docs/protocol.md#L3)。本地成果可先在 Traditional_Chinese 保持可審查、可重建，待來源與發佈授權到位後再做正式登記。

| 市場要求 | 契約及目前狀態 | 證據 |
| --- | --- | --- |
| 穩定身分 | 3–128 字元的小寫反向域名，登記檔名等於 ID；本地候選 ID 語法可用，歸屬仍待確認 | [ID 規則](/data/home/git/FPP_plugin/docs/protocol.md#L16)、[歸屬證明要求](/data/home/git/FPP_plugin/CONTRIBUTING.md#L5) |
| 授權 | 市場 license 非空，推薦 SPDX；本地已決定 MIT，實際授權正文及 SDK 歸屬須由打包任務落地 | [license](/data/home/git/FPP_plugin/docs/protocol.md#L20) |
| source.repo | 真實、可讀、無內嵌憑據的完整 HTTPS .git URL；禁止非標準埠、query 或穿越；**尚未提供** | [來源 URL](/data/home/git/FPP_plugin/docs/protocol.md#L24)、[URL 安全限制](/data/home/git/FPP_plugin/docs/protocol.md#L50) |
| source.commit | 已推送可讀的 40 或 64 位完整小寫十六進位 hash；禁止 branch、tag、短 hash；**尚不存在可核實提交** | [提交格式](/data/home/git/FPP_plugin/docs/protocol.md#L25)、[必須已推送](/data/home/git/FPP_plugin/CONTRIBUTING.md#L14) |
| source.path | 插件根在來源根則為 .，若採多插件倉庫可為 Traditional_Chinese；實際值取決於已發佈的真實結構 | [來源路徑](/data/home/git/FPP_plugin/docs/protocol.md#L26) |
| 清單一致性 | ID、Version、api_version、app_version 必須與固定提交中的清單相同，format_version=1 | [克隆後清單驗證](/data/home/git/FPP_plugin/docs/protocol.md#L48) |
| submodule（可選） | 必須 modules/<id>，.gitmodules 僅 path/url，source.repo 相同且 staged gitlink 等於 source.commit | [子模組契約](/data/home/git/FPP_plugin/CONTRIBUTING.md#L46) |
| 顯示內容 | name <=120、summary <=500、author.name 必需、tags 最多 10 且不重複、version 為 SemVer | [登記欄位](/data/home/git/FPP_plugin/docs/protocol.md#L13) |

登記資料不得加入未定義欄位，禁止重複 JSON key、重複 ID 或錯誤型別；UTF-8、兩空格縮排、LF 及結尾換行，modules 按 ID 排序。依據：[嚴格欄位](/data/home/git/FPP_plugin/docs/protocol.md#L9)、[索引格式](/data/home/git/FPP_plugin/docs/protocol.md#L54)。市場 CI 只校驗中央資料與 gitlink，不抓取、不建置、不運行作者插件；CI 成功不能充當真實來源可達、授權或宿主使用驗證。依據：[CI 邊界](/data/home/git/FPP_plugin/docs/protocol.md#L52)。

真實登記完成後，從市場工作目錄執行：

~~~sh
python3 tools/marketplace.py build
python3 tools/marketplace.py validate
python3 tools/marketplace.py build --check
python3 -m unittest discover -s tests -v
~~~

命令依據：[市場本地檢查](/data/home/git/FPP_plugin/README.md#L80)。本次未執行市場變更或發佈；不得以測試用假 URL、示例 ID 或虛構提交填入正式 catalog。

正式上架前仍須確認：命名空間及作者／來源控制權；真實 HTTPS 原始碼倉庫與可讀性／所需使用者憑據；已推送的完整提交及對應 source.path；本地 MIT 文件和必要歸屬已存在；最終成品測試結果與 app_version；向遠端推送／PR 的明確授權。私有市場需要使用者本人的讀取權限，令牌不得進入 URL、清單或原始碼。依據：[私有市場讀取](/data/home/git/FPP_plugin/README.md#L17)、[正式 PR 證據](/data/home/git/FPP_plugin/CONTRIBUTING.md#L26)。這些是上架前待處理事項，不阻擋已授權的本地工程。

## 附錄：完整可擴充鍵集合

下列 JSON 的 getters 298 項與 methods 4 項聯集為此版本全部 302 個鍵，保持 SDK 參考順序。翻譯資料須把 methods 的模板也合併到 strings；此 JSON 本身是契約參考，不是宿主清單。

<!-- BEGIN LANGUAGE KEY CONTRACT -->
~~~json
{
  "getters": [
    "extensionImports",
    "iconPacks",
    "pluginLanguage",
    "followAppLanguage",
    "manageExtensions",
    "languagePackHint",
    "navProjects",
    "navQueue",
    "navSettings",
    "navPlugins",
    "experimentalFeatures",
    "pluginsEnabledLabel",
    "pluginsEnabledHint",
    "backendConnected",
    "navCollapse",
    "navExpand",
    "addVideo",
    "noVideos",
    "clickAdd",
    "probing",
    "edit",
    "addToQueue",
    "remove",
    "dropToAdd",
    "dragDropHint",
    "noMatch",
    "searchVideos",
    "probingVideo",
    "probingHint",
    "search",
    "close",
    "selectAll",
    "deselectAll",
    "deleteSelected",
    "startProcessing",
    "cancelAll",
    "clearCompleted",
    "clearAll",
    "emptyQueue",
    "emptyQueueHint",
    "pending",
    "processing",
    "completed",
    "failed",
    "cancelled",
    "remaining",
    "cancel",
    "qInput",
    "qOutput",
    "qLogs",
    "qError",
    "qWeight",
    "qOpenFolder",
    "qOpenFile",
    "qErrorDetails",
    "qPipeline",
    "qFileInfo",
    "qTechStats",
    "qAdvanced",
    "qCommand",
    "qLegendPending",
    "qLegendProcessing",
    "qLegendCompleted",
    "qProgress",
    "qFps",
    "qBitrate",
    "qSize",
    "qNone",
    "qElapsed",
    "qDuration",
    "qFrames",
    "qSteps",
    "qCopy",
    "qCopied",
    "qNoLogs",
    "qNoCommand",
    "qLines",
    "dDebug",
    "dDebugMode",
    "dSaveLogs",
    "dLogPath",
    "bgOpacity",
    "cardOpacity",
    "bgCurrent",
    "bgChoose",
    "bgReplace",
    "bgEmptyHint",
    "bgAnimationTooLarge",
    "canvasBgLabel",
    "glassBlur",
    "themeMode",
    "themeDynamicColor",
    "themeDynamicColorHint",
    "themeDynamicOn",
    "cardStyleScope",
    "surfaceStyleTheme",
    "surfaceStyleLiquid",
    "surfaceStyleGray",
    "pillStyleLabel",
    "navPlacementLabel",
    "navPlacementAuto",
    "navPlacementBottom",
    "navPlacementLeft",
    "navPlacementRight",
    "navPlacementScope",
    "bottomActionSideLabel",
    "bottomActionSideScope",
    "bottomActionSideLeft",
    "bottomActionSideRight",
    "displayLabel",
    "highRefreshRateLabel",
    "highRefreshRateHint",
    "nodeEditorStyleLabel",
    "gateStdLabel",
    "canvasFollowGlobal",
    "canvasGray",
    "canvasBlack",
    "canvasWhite",
    "cardStyleLabel",
    "cardMaterialLiquidGlass",
    "cardMaterialTransparentLiquidGlass",
    "cardMaterialFrosted",
    "cardMaterialSolid",
    "cardMaterialIndependentHint",
    "cardMaterialSaveFailed",
    "predictiveBack",
    "predictiveBackHint",
    "settingsTitle",
    "language",
    "font",
    "ffmpegSettings",
    "output",
    "darkMode",
    "accentColor",
    "fontFamily",
    "fontSize",
    "languageInterface",
    "ffmpegFound",
    "ffmpegNotFound",
    "recheck",
    "ffmpegPath",
    "ffprobePath",
    "outputDir",
    "save",
    "aboutTitle",
    "aboutVersion",
    "aboutBuildDate",
    "aboutBlog",
    "aboutGithub",
    "aboutSponsor",
    "aboutSponsorBtn",
    "aboutBlogLink",
    "aboutThanks",
    "aboutWxTitle",
    "aboutZfbTitle",
    "aboutClose",
    "aboutZoomHint",
    "aboutSponsorDescription",
    "aboutPaymentLoading",
    "aboutPaymentModelUnavailable",
    "aboutPaymentImageHint",
    "aboutPaymentModelHint",
    "aboutPaymentZoomOut",
    "aboutPaymentResetView",
    "aboutPaymentZoomIn",
    "aboutPaymentBackToModel",
    "aboutPaymentViewOriginal",
    "aboutPaymentKeyboardHint",
    "aboutPaymentImageUnavailable",
    "aboutReferences",
    "aboutReferencesTitle",
    "aboutReferencesIntro",
    "checkUpdate",
    "checking",
    "updateAvailable",
    "alreadyLatest",
    "updateFailed",
    "goDownload",
    "intermediateDir",
    "intermediateHint",
    "container",
    "containerFromFolder",
    "containerFromFiles",
    "containerEnter",
    "containerFiles",
    "containerSortName",
    "containerSortSize",
    "containerSortDuration",
    "containerAddFiles",
    "containerQueueAll",
    "mcpTitle",
    "mcpPort",
    "aiApiKey",
    "aiApiUrl",
    "aiModel",
    "aiProvider",
    "aiPing",
    "aiListModels",
    "aiChatTitle",
    "aiChatHint",
    "aiNotConfigured",
    "aiReadAccess",
    "aiReadAccessDesc",
    "aiWriteAccess",
    "aiWriteAccessDesc",
    "aiAutoExecute",
    "aiAutoExecuteDesc",
    "aiAllowAsk",
    "aiAllowAskDesc",
    "aiShowThinking",
    "aiShowThinkingDesc",
    "aiAutoTitleLabel",
    "aiAutoTitleDesc",
    "aiTitlePromptLabel",
    "aiGraphModeLabel",
    "aiGraphModeRedo",
    "aiGraphModeModify",
    "aiCustomPrompt",
    "aiCustomPromptHint",
    "aiPermissions",
    "aiAdvanced",
    "aiApproveModeLabel",
    "aiApproveModeAuto",
    "aiApproveModeAsk",
    "aiApproveModeDesc",
    "aiAskSkipLabel",
    "aiProviders",
    "aiNewProvider",
    "aiProviderCurrent",
    "aiProviderDetail",
    "aiProviderUse",
    "aiProviderSaved",
    "aiProviderNeedName",
    "aiProviderDeleted",
    "aiDeleteProviderConfirm",
    "aiPreset",
    "aiContextWindow",
    "aiMaxTokens",
    "aiTemperature",
    "aiNoProviders",
    "aiProvidersSubtitle",
    "aiProvidersSearchHint",
    "aiSearching",
    "aiNoSearchResults",
    "aiClearSearch",
    "aiEnabledOnly",
    "aiFilter",
    "aiEnabledStatus",
    "aiDisabledStatus",
    "aiShowAll",
    "aiNoModels",
    "aiNoProvidersHint",
    "aiNoEnabledProviders",
    "aiNoEnabledProvidersHint",
    "aiAiDisabledHint",
    "aiBasic",
    "aiModelsTab",
    "aiBasicInfo",
    "aiConnection",
    "aiManagement",
    "aiProviderName",
    "aiProviderEnabled",
    "aiProviderEnabledDesc",
    "aiProviderFormat",
    "aiResponseApiDesc",
    "aiActivePath",
    "aiEffectiveRequest",
    "mcpService",
    "mcpRunning",
    "mcpStopped",
    "mcpApply",
    "mcpBindHost",
    "mcpLanToken",
    "mcpAllowWrite",
    "mcpAllowWriteDesc",
    "mcpAllowFs",
    "mcpAllowFsDesc",
    "mcpEnableDesc",
    "mcpApplyHint",
    "setSearchHint",
    "setNoMatch",
    "setNoMatchHint",
    "setClearSearch",
    "secGeneral",
    "secAppearance",
    "secProcessing",
    "secEditor",
    "secAi",
    "secAdvanced",
    "secAbout",
    "cardTheme",
    "cardEditorMode",
    "cardShortcuts",
    "cardAutosave",
    "cardTasks",
    "cardUpdate",
    "cardCache",
    "importConfig"
  ],
  "methods": {
    "aiModelCount": [
      "n"
    ],
    "aiSearchResultsCount": [
      "n"
    ],
    "aiSearchingHint": [
      "q"
    ],
    "aiNoSearchResultsHint": [
      "q"
    ]
  }
}
~~~
<!-- END LANGUAGE KEY CONTRACT -->
