# FPP_Plugin_TC
FFmpeg_Plus_Plus的繁体中文插件

# 繁體中文語言包

為 FFmpeg Plus Plus 的可擴充 AppStrings 提供 **302 個繁體中文翻譯鍵**，包括 298 個 getter 和 4 個參數模板。本包只新增 zh-Hant 介面選項，保留宿主內置的簡體中文與英語；插件顯示名稱與簡介提供中文及英文。

[English instructions](README.en.md) · [介面契約與來源證據](docs/contract.md) · [MIT 授權](LICENSE)

目前版本為 **1.0.0-preview.1**，本地候選 ID 為 `io.github.lvbaoshigao.fpp.language-zh-hant`，作者顯示名稱為 FPP Language Pack Contributors。命名空間歸屬、真實 HTTPS 原始碼倉庫與已推送的固定提交，須在正式市場登記前確認。

## 安裝與切換

1. 依下一節從原始碼建置，取得副檔名為 .fppplugin 的成品。請先核對宿主版本與所需能力。
2. 在宿主「設定 → 實驗性功能」開啟插件系統，進入插件管理頁匯入成品。
3. 核對名稱、版本、語言貢獻與權限，再啟用本插件。此版本為預覽版，宿主可能顯示穩定性確認。
4. 回到設定的「介面語言」，選擇「繁體中文」。只匯入成品不會自動切換語言。
5. 可檢查主要導覽顯示「專案」、「處理佇列」、「設定」、「外掛」。需要還原時可改選內置簡體中文或 English。

「插件語言」控制插件名稱、簡介等顯示文字，可獨立設定；切換它不會切換整個應用程式的介面語言。停用、卸載本包或關閉插件系統後，貢獻會移除，介面回到可用的內置語言。宿主可能保留已儲存的 zh-Hant 偏好，重新啟用時可能恢復原選擇。

若找不到繁體中文選項，請依序核對插件總開關、本包啟用狀態、宿主相容性，以及是否有另一個啟用插件提供相同 locale。相同 locale 由按 pluginId 排序後的首包提供；後續包不會補齊首包的缺鍵。

## 建置與驗證

一般建置只需要 **Python 3.9+、標準庫及相符的 FPP plugin SDK**。本包無 WASM、節點、clang、Node.js 或網路相依，不需要 WASM 後端在線。工具不會下載任何依賴，也不會改寫宿主。

從本插件目錄執行：

~~~sh
python3 -B tools/build.py --sdk-root /data/home/git/FFmpeg_plus_plus/plugin_sdk
FPP_SDK_ROOT=/data/home/git/FFmpeg_plus_plus/plugin_sdk python3 -B -m unittest discover -s tests -v
python3 -B tools/build.py --sdk-root /data/home/git/FFmpeg_plus_plus/plugin_sdk --check --output dist/traditional-chinese-1.0.0-preview.1.fppplugin
~~~

以上絕對路徑是本地示例，請改成自己的 SDK 路徑。在 PowerShell 可先設定 `$env:FPP_SDK_ROOT = 'C:\path\to\plugin_sdk'`，再執行兩條 Python 命令；Windows 也可用 `py -3` 取代 `python3`。

SDK 路徑依序採用 `--sdk-root`、環境變數 `FPP_SDK_ROOT`、與原始工作區相同的相鄰 FFmpeg_plus_plus/plugin_sdk 目錄。建置入口依腳本位置找原始碼，可從其他工作目錄呼叫；測試的 discovery 命令須在插件根目錄執行。摘要只鎖定 SDK 檔案內容，不綁定 checkout 的絕對位置。

建置將 [單一維護譯文](locales/zh-Hant.json) 依 [SDK 參考鍵](reference/language-strings.json) 排序，編入 [清單模板](manifest.template.json)，再以真實 SDK 的 build_plugin.py --self-test **連續建置兩次並比較完整 ZIP 位元組**。全部通過後才寫入 [根清單](manifest.json)及 dist 成品。根清單應隨原始碼提交，以便市場 clone 後直接檢查；不要手動編輯它。

預設輸出為 `dist/traditional-chinese-1.0.0-preview.1.fppplugin`，旁邊另有 `traditional-chinese-1.0.0-preview.1.build-info.json`，記錄成品／來源／SDK 的 SHA-256、Python 與 zlib 版本；中介來源不會放進安裝包。成品 ZIP 中只有根 manifest.json，譯文已內聯。固定 ZIP 時間與檔案權限由官方 SDK 提供。相同 Python/zlib 與鎖定 SDK 環境須產生相同位元組；跨 zlib 版本的壓縮結果仍需另行比對。

`--check` 會核對已提交的根清單並在暫存目錄重建，不寫回專案檔案；加上 `--output` 會同時核對指定既有成品。缺少根清單或內容過期會以非零狀態結束，應先正常建置。可用 `--output` 指定新的 .fppplugin 輸出路徑。

[本地回歸](tests/test_tooling.py)會故意刪鍵、增加未知鍵、移除或改名參數、插入空值與 NUL、超過 UTF-16／UTF-8 預算、擴大權限、變更 SDK 或竄改 ZIP，確認建置會拒絕。也驗證 SDK 換目錄後仍能建置，以及與實際來源的一致性。這些是資料與建置檢查；宿主實際匯入、選單、回退和啟停行為須以最終成品另做宿主驗證，不能由 Python 測試成功推定。

維護者的完整 SDK 與 Flutter 回歸入口見 [契約第 6 節](docs/contract.md#6-可執行驗證入口與驗收責任)。SDK 全量 Schema 測試另需 jsonschema／referencing，缺少時會跳過；本插件建置及本地回歸不需要它們。請記錄實際 skip，不將其視為通過。SDK 若需生成 fixture，應在可寫的隔離複本執行。

## 支援範圍及限制

本包涵蓋目前 302 個可擴充 AppStrings 鍵，包含設定、導覽、佇列及部分 AI 介面。宿主仍有直接選取中英文的硬編碼文字；因此部分畫面可能仍顯示簡體中文或英語。

| 請求 locale | 本包啟用時的結果 |
| --- | --- |
| zh-Hant | 本包繁體中文 |
| zh-Hant-TW、zh-Hant-HK | 由父標籤 zh-Hant 取得本包 |
| ZH_hAnt_tw | 歸一化為 zh-Hant-TW，再使用本包 |
| zh-TW、zh-HK | 內置 zh；宿主不推斷 Hant script |
| en、zh | 保留宿主內置英語、簡體中文 |

包的 fallback=zh，方向為 ltr。協議允許缺鍵時退回內置簡體中文，空字串則會直接顯示空白；本專案的完整包檢查會拒絕缺鍵和空譯文，便於發現維護錯誤。

四個參數模板須保留：aiModelCount、aiSearchResultsCount 使用 {n}；aiSearchingHint、aiNoSearchResultsHint 使用 {q}。宿主做字面替換，不支援 ICU、plural 或 printf 格式。請保留譯文中原有換行、路徑、專有名詞及占位符。

## 相容版本

| 項目 | 本地候選宣告 |
| --- | --- |
| 插件版本 | 1.0.0-preview.1，IsPreview=true |
| 目標宿主 | 6.0.0-beta3+2；app_version =6.0.0-beta3+2 |
| 清單／API | format_version=1、api_version=1 |
| 必需能力 | plugin_languages.v1、language_packs.v1 |
| 實際介面貢獻 | 只註冊 zh-Hant，一包 302 鍵 |
| 權限 | 檔案 read=false、write=false；network=[] |

此範圍保守鎖定開發契約的宿主，不承諾歷史或未來版本已支援。宿主比較版本時忽略 +build metadata，同一 beta3 的其他 build 仍可能通過等號比較，所以驗證記錄還須保留實際宿主識別。版本符合也必須同時支援兩個必需能力。

SDK builder 和鍵參考的內容摘要固定於 [SDK 鎖](sdk.lock.json)。若不相符，先確認是否用了正確 SDK；不要只為消除錯誤而自動更新摘要。

## 更新

1. 翻譯修訂只編輯 [譯文源](locales/zh-Hant.json)，顯示名稱、版本或相容聲明則編輯 [模板](manifest.template.json)。
2. 執行建置、完整本地回歸及 `--check --output`；提交譯文、模板和重新生成的 [根清單](manifest.json)。dist 成品預設忽略，由使用者從來源重建。
3. 更新 SDK 時先審查官方 builder、參考鍵、能力及宿主介面的差異。在隔離複本跑官方 SDK 回歸及最終包的宿主驗證，再同步 [參考快照](reference/language-strings.json)、[SDK 鎖](sdk.lock.json)、鍵數／參數檢查及相容版本。可用以下標準庫命令查看新摘要，經審查後手動寫入鎖檔：

~~~sh
python3 -B -c 'import hashlib,pathlib,sys; p=pathlib.Path(sys.argv[1]); print(hashlib.sha256(p.read_bytes()).hexdigest())' /path/to/plugin_sdk/tools/build_plugin.py
python3 -B -c 'import hashlib,pathlib,sys; p=pathlib.Path(sys.argv[1]); print(hashlib.sha256(p.read_bytes()).hexdigest())' /path/to/plugin_sdk/reference/language-strings.json
~~~

4. 每次更新應增加 Version，重建成品並在宿主重新匯入；確認覆蓋提示和語言選項後啟用。可先保留舊版包，以便退回前一版本。
5. 正式市場登記採真實、可讀的 HTTPS Git 原始碼倉庫及已推送的完整固定提交，source.path 指向插件根；確認 ID 歸屬、版本與清單一致，再依市場工具生成索引。遠端推送或 PR 前須取得明確授權。此來源目前不附虛構 URL 或提交。

## 授權

本專案的譯文、工具與文件採 [MIT](LICENSE)。SDK 參考資料的原作者為 lvbaoshigao，原始 [MIT 通知](LICENSES/FPP-SDK-MIT.txt)與[第三方歸屬](NOTICE.md)隨原始碼保留。安裝 ZIP 僅含宿主所需清單；授權和說明以原始碼交付。
