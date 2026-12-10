# 實際成品獨立驗證 / Actual package verification

驗證日期：2026-12-09 UTC。執行者：AgentTeams verifier，任務 t5。結論：本地適用的自動檢查全部通過；實際成品經宿主驗證與設定頁互動測試，沒有未解決的外掛缺陷。實體裝置與原生桌面 GUI 驗收未執行，限制見文末。

## 成品與環境

- 實際讀取 [traditional-chinese-1.0.0-preview.1.fppplugin](../dist/traditional-chinese-1.0.0-preview.1.fppplugin)，5,952 bytes。
- SHA-256：9a8b2b4d50f20db217c0e0b0162fa13349f49887bd5a5d377e096ad58a511075。
- 清單 ID：io.github.lvbaoshigao.fpp.language-zh-hant；版本：1.0.0-preview.1；app_version：=6.0.0-beta3+2；預覽版，啟用需確認穩定性提示。
- 宿主 [pubspec.yaml](../../../FFmpeg_plus_plus/ffmpegpp_gui/pubspec.yaml) 宣告版本 6.0.0-beta3+2。宿主 HEAD：f5c85aa0edb50fb52db23f4b970ec4ac4ada5b3f。
- 驗證使用當前工作樹。宿主已有其他未提交修改，包括設定頁及既有設定測試；不能將結果描述成只針對乾淨 HEAD。驗證前後 git status 相同，抽取的 12 個宿主／SDK 檔案 SHA-256 相同。
- Flutter 3.50.1 stable，framework ae9b586f34a8443573f82ef57c3bf914a908cbf7，engine 4d35714800b9266b6693a58e1225ecd7e9e45ed7，Dart 3.14.0。
- Python 3.13.5；Linux x86_64，kernel 6.18.60-instabox，glibc 2.41。
- SDK builder SHA-256：f9436c8e54d01bc3907ff6c8b477f3220473167a469e7a3814144b3ff1a7ca72，符合 [sdk.lock.json](../sdk.lock.json)。
- 任務 t1 的 [契約](contract.md)、t2 的 [譯文](../locales/zh-Hant.json)、t3 的 [建置證據](build-verification.md)、t4 的 [組裝證據](../dist/assembly-verification.md) 是輸入資料；下列結果由 t5 另行實際執行。

## 測試入口與執行結果

新增測試維持在外掛目錄，使用宿主快取的依賴設定。沒有複製或改寫宿主產品類別，沒有變更宿主依賴或測試檔案。先執行指定既有測試，再執行讀取實際成品的新測試。既有宿主回歸是基線，不能單獨證明本成品通過。

| 檢查 | 實際結果 | 退出碼 |
| --- | --- | ---: |
| 指定既有 Flutter 語言、設定、生命週期回歸 | 14 項通過，0 跳過 | 0 |
| 本成品宿主契約與設定互動全量 | 11 項通過，0 跳過（9 項契約 + 2 項 widget） | 0 |
| 外掛完整 Python 回歸 | 18 項通過，0 跳過 | 0 |
| 官方 SDK 資料包與 JSON Schema 回歸 | 17 項通過，0 跳過 | 0 |
| 外掛 --check | 302 鍵、參數、來源／根清單／成品一致；兩次 SDK 重建完全一致 | 0 |
| 官方 SDK 對實際外掛根目錄 --self-test | 純資料包建置成功，5,952 bytes；與交付成品逐位元組相同 | 0 |
| 實際 ZIP 的官方 manifest／language JSON Schema | 兩份 Draft 2020-12 schema 均通過 | 0 |
| 新增 Dart 檔案格式檢查 | 4 檔，0 變更 | 0 |
| 宿主檔案及工作樹前後核對 | 12 個指紋無變更，git status 無變更 | 0 |

在 /data/home/git/FFmpeg_plus_plus/ffmpegpp_gui 執行：

~~~sh
flutter test --no-pub test/plugin_language_pack_test.dart test/plugin_language_settings_test.dart test/plugin_extension_lifecycle_test.dart
flutter test --no-pub --reporter expanded --dart-define=FPP_PLUGIN_ROOT=/data/home/git/plugin_FPP/Traditional_Chinese /data/home/git/plugin_FPP/Traditional_Chinese/tests/host
~~~

新測試展開輸出含成品指紋，最後一輪輸出節錄：

~~~text
ACTUAL_PACKAGE traditional-chinese-1.0.0-preview.1.fppplugin SHA256=9a8b2b4d50f20db217c0e0b0162fa13349f49887bd5a5d377e096ad58a511075 bytes=5952
00:04 +11: All tests passed!
~~~

在 /data/home/git/plugin_FPP/Traditional_Chinese 執行：

~~~sh
FPP_SDK_ROOT=/data/home/git/FFmpeg_plus_plus/plugin_sdk python3 -B -m unittest discover -s tests -v
python3 -B tools/build.py --sdk-root /data/home/git/FFmpeg_plus_plus/plugin_sdk --check --output dist/traditional-chinese-1.0.0-preview.1.fppplugin
~~~

在 /data/home/git/FFmpeg_plus_plus 執行官方 SDK 回歸。第一次執行沒有可選的 jsonschema，13 項通過、4 項跳過（exit 0）；這輪沒有記成全量通過。之後將依賴安裝到隔離暫存目錄，再跑完整回歸：

~~~sh
python3 -B -m unittest discover -s plugin_sdk/tests -v
python3 -m pip install --no-cache-dir --target /data/tmp/fpp-t5-verification-_331u8sd/python-deps jsonschema==4.25.1
PYTHONPATH=/data/tmp/fpp-t5-verification-_331u8sd/python-deps python3 -B -m unittest discover -s plugin_sdk/tests -v
~~~

最後一輪為 Ran 17 tests / OK，沒有跳過。暫存依賴為 jsonschema 4.25.1、attrs 26.1.0、jsonschema-specifications 2025.9.1、referencing 0.37.0、rpds-py 2026.9.1；沒有全域安裝依賴。

官方實際根目錄自檢與格式命令：

~~~sh
python3 -B /data/home/git/FFmpeg_plus_plus/plugin_sdk/tools/build_plugin.py --example /data/home/git/plugin_FPP/Traditional_Chinese --output /data/tmp/fpp-t5-verification-_331u8sd/official.fppplugin --self-test
dart format --output=none --set-exit-if-changed /data/home/git/plugin_FPP/Traditional_Chinese/tests/host
~~~

暫存路徑只記錄本次執行位置；重跑時可以使用另一個隔離目錄。純資料包的 --self-test 驗證資料宣告及資源，不代表執行了 WASM。

## 實際覆蓋

[共用成品載入器](../tests/host/host_fixture.dart) 從磁碟讀交付 ZIP、斷言 SHA-256，再呼叫真實宿主 decodePluginPackage（含 ZIP／CRC／路徑檢查）、PluginManifest.fromJson 及 PluginLanguagePack.fromJson。ZIP 譯文必須與維護來源完全相同。沒有用 SDK 範例包或測試內重造的清單替代本成品。

[宿主契約測試](../tests/host/traditional_chinese_host_test.dart) 及 [298 個公共 getter 呼叫](../tests/host/app_strings_getters.dart) 覆蓋：

- 只有根 manifest.json，無 WASM、節點、網路／檔案權限及依賴；能力宣告、預覽標記、版本相容、序列化保留、302 鍵均符合宿主契約。
- 真實 AppStrings 的全部 298 個 String getter；與參考鍵集精確對照，逐項斷言等於 ZIP 譯文。
- zh-Hant、zh_hant、ZH_hANT、zh-Hant-TW、zh_hant_hk、zh-Hant-MO；正規化與父標籤回退。另斷言 zh-TW 不會被自動推斷成 zh-Hant。
- 四個真實參數方法：aiModelCount、aiSearchResultsCount 各 8 個數量（-1、0、1、2、27、1000、2147483647、9007199254740991）；aiSearchingHint、aiNoSearchResultsHint 各 12 個查詢（空值、繁體、單雙引號、反斜線、換行、emoji、參數形狀文字、美元記號、組合 Unicode、API 路徑、前後空白）。共 40 個方法結果斷言，保留換行及參數字面值。
- 實際包的繁體、簡體、英文名稱／摘要，以及 TW／HK、en-US、未知語言的元資料父回退／英文回退。
- 語言選項只有內置 zh、en 加本包 zh-Hant；appWidgetLocale 產出 zh/Hant，文字方向 ltr。
- 完整成品沒有缺譯。為測回退，僅對記憶體副本省略欄位：298 getter 的缺譯欄位回退內置 zh，四個方法也回退；空字串仍是有效空字串；地區測試包缺欄位會回到實際 zh-Hant 父包。這些測試副本沒有寫回成品。
- 真實 AppState 活躍語言快照與 MirrorAppState 接收／清除，驗證分離視窗的資料契約。
- 真實 PluginManager.inspectPackage／installPackage／setEnabled／setFeatureEnabled／uninstall 與 PluginStorage，在隔離目錄實際持久化和重建 manager：安裝預設停用、預覽確認、啟用、停用、重新啟用、重啟讀取、系統總開關、移除、內置語言恢復。runtimeAvailable=false 時資料包仍可用，WASM 回呼呼叫次數為 0。
- 生命週期測試以明示的測試 adapter，按宿主排序將 manager 的活躍宣告送入真實 registry；沒有聲稱這條測試直接調用了 AppState 私有的外掛初始化路徑。
- 舊宿主 5.9.0 可查看／安裝資料，啟用時由真實宿主拋 app_incompatible；6.0.0 正式版不在目前約束。宿主 AppState 目前使用 6.0.0-beta3 建立 manager；真實 SemVer 相容判斷忽略 build metadata，因此宣告中的 +2 不會拒絕該 manager。

[設定互動測試](../tests/host/traditional_chinese_settings_test.dart) 覆蓋：

- 桌面測試在真實 FfmpegppApp 外殼下，將真實 SettingsPage 推入 Navigator，實際點選介面語言「繁體中文」、外掛語言明示覆蓋、切回 English、回到「Follow app language」。斷言 config、appLocale、pluginLocale、元資料名稱、繁體欄位語意及 AppConfig 序列化。
- 清除 registry 後，經真實外殼監聽更新；設定仍保留 zh-Hant 偏好，有效語言及畫面控制項回到 zh，選項移除 zh-Hant，無 widget 例外。
- 行動版設定頁以 360×760、DPR=1、2 倍文字呈現本包「繁體中文」及外掛語言選項，實際切回 English，無 widget 例外。這是 widget 模擬，並非手機驗收。
- 設定測試沿用宿主已有的 AppState.updateConfig 測試 seam，只避開寫入使用者設定；沒有替換 AppStrings、registry、設定頁、選單或桌面應用外殼。

## 初輪失敗、根因及修正

保留以下歷程，避免把試跑失敗描述為一直通過。所有修正僅在新增測試檔內。

| 試跑 | 原始結果 | 根因與處理 | 最終確認 |
| --- | --- | --- | --- |
| 單獨宿主契約檔 | 8 通過、1 失敗，exit 1 | 測試誤以為 inspectPackage 會檢查 app_version；源碼顯示版本限制在啟用階段檢查。改為安裝後 setEnabled，預期 app_incompatible。 | 最小測試 exit 0，完整 11 項 exit 0 |
| 單獨設定檔 | 行動版通過、桌面失敗，exit 1；有一次點擊命中警告 | 文字 finder 誤選選單轉場的非互動文字。改用宿主提供的選項 key 和 hitTestable，保留真實點擊。 | 無命中警告；進入下一個回退斷言 |
| 桌面設定最小重跑 | 移除後控制項仍顯示舊值，exit 1 | 靜態 MaterialApp 容器沒有宿主 FfmpegppApp 對語言註冊 revision 的監聽；SettingsPage 本身依配置簽名快取。改在真實外殼下推入設定頁，沒有改產品選擇器或強制重建冒充回退。 | 最小測試 exit 0，完整 11 項 exit 0 |
| 首次 SDK 回歸 | exit 0，但 4 項跳過 | 缺可選 jsonschema；安裝到隔離暫存目錄。 | 17 通過、0 跳過，exit 0 |

宿主行為來源：[包檢查](../../../FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_manager.dart#L747)、[啟用版本檢查](../../../FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_manager.dart#L905)、[應用外殼語言監聽](../../../FFmpeg_plus_plus/ffmpegpp_gui/lib/app.dart#L304)、[設定頁配置簽名](../../../FFmpeg_plus_plus/ffmpegpp_gui/lib/pages/settings_page.dart#L1234)。

## 補充模式與檔案核驗

一次性 Python 命令從實際 ZIP 取 manifest，以官方 schema 的相對引用註冊表檢查 manifest 與 language pack；另比較官方重建檔與成品、12 個宿主／SDK 指紋及工作樹狀態。實際輸出：

~~~text
HOST_FILES_CHANGED []
HOST_STATUS_UNCHANGED True
OFFICIAL_REBUILD_IDENTICAL True
PACKAGE_SHA256 9a8b2b4d50f20db217c0e0b0162fa13349f49887bd5a5d377e096ad58a511075 BYTES 5952
ACTUAL_PACKAGE_JSON_SCHEMA manifest + language PASS
~~~

以下可獨立重現成品 schema 檢查（在宿主根目錄，沿用臨時依賴）：

~~~sh
PYTHONPATH=/data/tmp/fpp-t5-verification-_331u8sd/python-deps python3 -B - <<'PY'
from pathlib import Path
import json, zipfile
from jsonschema import Draft202012Validator
from referencing import Registry, Resource
sdk = Path('plugin_sdk').resolve()
resources, schemas = [], {}
for path in (sdk / 'schema').glob('*.schema.json'):
    schema = json.loads(path.read_text())
    schema['$id'] = path.as_uri()
    Draft202012Validator.check_schema(schema)
    schemas[path.name] = schema
    resources.append((path.as_uri(), Resource.from_contents(schema)))
registry = Registry().with_resources(resources)
with zipfile.ZipFile('/data/home/git/plugin_FPP/Traditional_Chinese/dist/traditional-chinese-1.0.0-preview.1.fppplugin') as archive:
    manifest = json.loads(archive.read('manifest.json'))
Draft202012Validator(schemas['manifest.schema.json'], registry=registry).validate(manifest)
Draft202012Validator(schemas['language.schema.json'], registry=registry).validate(manifest['language_packs'][0])
print('Actual manifest + language schemas: PASS')
PY
~~~

主要宿主來源指紋（驗證前後相同）：

| 來源 | SHA-256 |
| --- | --- |
| [PluginManifest](../../../FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_manifest.dart) | 80bca88660bfd9ad8b8fe199be73a9b8da65f3c128504df7532bb948bc608da3 |
| [PluginLanguagePack／Registry](../../../FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_language_pack.dart) | 2be3824d3d4f332a7ddaabaee6db3526702172bb224186d6357fda1b31d58211 |
| [PluginManager](../../../FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_manager.dart) | 18a9861b175419c7611b2ab8fb1ab3388f60515426615c0a759be2802c9b3b26 |
| [PluginStorage](../../../FFmpeg_plus_plus/ffmpegpp_gui/lib/plugins/plugin_storage.dart) | 9e2b497f5d0dfb9a1f2e1050485810e149a4392c69f90f8aed1739403ab30bc9 |
| [AppStrings](../../../FFmpeg_plus_plus/ffmpegpp_gui/lib/theme/app_strings.dart) | 3ae8265d412035f05e25c4c889f96c0dc51a2f7f4f279c388bbab4207740b17c |
| [SettingsPage](../../../FFmpeg_plus_plus/ffmpegpp_gui/lib/pages/settings_page.dart) | 7ff8c5c55fa9361c68a9532d51e2d93572d72b93e511e09119730d9ee12d6a1c |
| [AppState](../../../FFmpeg_plus_plus/ffmpegpp_gui/lib/providers/app_state.dart) | 325bc52cd42dd331e909cf294ff5d23172dc14c44f79fec3dfb7284f031b0e9f |

## 剩餘限制 / Limits

- flutter devices --machine（exit 0）僅列 Linux x64；DISPLAY 和 WAYLAND_DISPLAY 均未設定。沒有連接 Android／iOS 裝置或桌面圖形會話，因此未執行原生 GUI 手動匯入、檔案選擇器、實體手機字型／排版、原生分離視窗 IPC 或跨平台持久化驗收。
- 已實際跑過 headless Flutter widget 測試，包含真實外殼與設定頁；沒有截圖／golden、原生應用建置或完整宿主全量測試的證據。本任務要求的三組宿主測試，以及外掛與相關 SDK 的完整測試已執行。
- 生命週期與資料持久化在隔離目錄執行。外掛初始化到 AppState 的完整平台路徑、作業系統設定目錄和原生後端啟動不在本輪覆蓋內。
- 外掛只提供目前 AppStrings 可擴充路徑的 302 項。硬編碼 UI、lang/isZh 分支、標準控制項、第三方外掛文字仍由宿主各自處理；不能宣稱整個應用已完全繁體化。
- 實際來源倉庫、已推送完整提交與命名空間歸屬尚待正式市場登記階段確認。本輪沒有改動市場、登記遠端來源或發布成品。

English result: the delivered 5,952-byte package passed 9 host contract tests and 2 settings widget tests against the actual host classes. The requested 14 existing host tests, 18 plugin Python tests, and all 17 official SDK data/schema tests passed. Initial test-harness mistakes and the optional schema dependency skip were resolved as documented. Native device/desktop GUI, file-picker import and complete platform startup remain unverified; the original host product sources were not modified.
