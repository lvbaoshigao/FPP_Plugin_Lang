# 多语言插件接口契约

本契约对应插件 `1.2.0-preview.1`，依据相邻 PC Flutter、PC Qt 和 Android 原生客户端的 `6.0.0-beta3` 源码审查。声明值见 [manifest.template.json](../manifest.template.json) 和 [compatibility.json](../compatibility.json)；实际测试结果见 [verification.md](verification.md)。

## 清单与包结构

插件 ID 为 `io.github.lvbaoshigao.fpp.multilingual`。它与旧 ID `io.github.lvbaoshigao.fpp.language-zh-hant` 属于不同安装身份；新版不会自动替换旧包或迁移已保存的选择。安装前应停用或卸载旧包，导入并启用新版后重新选择应用语言。显示名称为多语言包，`Basic_info.Version=1.2.0-preview.1`、`IsPreview=true`。清单协议和插件 API 均为版本 1，客户端约束为 `app_version="=6.0.0-beta3"`，同时要求 `plugin_languages.v1`、`language_packs.v1`。版本约束不等于全部平台已实际验收。

安装包为 `.fppplugin` ZIP，仅有根 `manifest.json`；没有 WASM、入口程序、节点或附加文件。`dependencies=[]`，文件权限 `read=false`、`write=false`，`network=[]`。宿主负责读取包与保存安装状态，插件本身不执行文件或网络操作。

`languages` 和 `language_packs` 按 `zh-Hant`、`ja`、`de`、`fr`、`ko` 排列。每个 envelope 的 `kind=ffmpegpp.language`、`schema_version=1`、`direction=ltr`。繁体中文 `fallback=zh`，其他语言 `fallback=en`。插件名称和简介另提供简体中文、英语及五种目标语言的本地化信息。

## 键集合与参数

通用基础包每种语言精确覆盖 329 项，五种语言共 1,645 项：

- [官方 SDK 快照](../reference/language-strings.json)：298 个 AppStrings getter 和 4 个参数方法。快照原样保留，其内容指纹由 [sdk.lock.json](../sdk.lock.json) 固定。
- [客户端补充键](../reference/client-strings.json)：Qt 原生接口额外使用的 27 个静态键，单独记录来源与基础文案。

| 参数方法 | 必须保留的占位符 |
| --- | --- |
| `aiModelCount` | `{n}` |
| `aiSearchResultsCount` | `{n}` |
| `aiSearchingHint` | `{q}` |
| `aiNoSearchResultsHint` | `{q}` |

宿主做字面参数替换，不支持 ICU、plural 或 printf 语法。其他键不含参数。构建拒绝缺键、未知键、空译文、NUL、重复 JSON 键及不匹配的占位符；每条译文最多 8,192 个 UTF-16 代码单元，每种语言的紧凑 JSON 最多 192 KiB，根清单的紧凑版和缩进版均须不超过 256 KiB（含末尾换行）。

## 各客户端的消费范围

| 客户端 | 入口 | 审查范围 |
| --- | --- | --- |
| Flutter PC：`FFmpeg_plus_plus` | `ffmpegpp_gui/lib/theme/app_strings.dart` | 298 getter + 4 方法全部通过 `_tr` 查询 |
| Qt PC：`FFmpeg_plus_plus-qt-ui-port` | `general_settings.cpp` 的完整目录及旧 `language_keys.inc` | 扩展接口 2,433 项规范文案；保留旧 90 标签 / 86 键兼容 |
| Kotlin Android 原生：`FFmpeg_plus_plus-mobile_UI` | `LanguageKeys.kt`、`MobileApp.kt`、`MobileNavigation.kt` 及原生插件实现 | 283 个不同静态键，另有导航直接查键 |

PC 源码目标为 Windows、Linux、macOS；移动端目标为 Android，不声明 iOS 支持。不同客户端有各自的查键、语言选项和后备逻辑。Qt 与 Android 原生端使用 `plugin:<id>/<locale>` 保存语言选择；Flutter 通过其语言 registry 使用 locale。安装指引应让用户选择显示名称，不能把某一端的配置格式套用到另一端。

应用语言与插件显示信息语言分别设置。启用预览包时按宿主要求确认；导入不自动切换应用语言。停用和移除后由宿主处理语言贡献与回退。字体由宿主和设备提供，包内没有字体资源。

完整键集合只保证开放接口的翻译覆盖。硬编码 UI、未接入接口的中英文分支、第三方插件文本、系统控件和动态拼接内容不能靠增加包内键替换。

## 维护与验证责任

五个 Qt 单语言扩展包使用同一协议，各含 2,433 个 Qt 专用键；329 个通用键由通用基础包单独提供。ID 在通用 ID 后追加 `.qt.<小写 locale>`；`languages`、`language_packs` 各只有当前语言一项，能力另加 `qt_ui_strings.v1`。

Qt 专用键为 `qt` 加规范中文 UTF-8 的 SHA-256 前 16 个小写十六进制字符。提取的词表应与编译客户端 `languagePackCatalog()` 精确一致。文案改变会产生新键。每份译文必须覆盖精确键集合，并保留 `%1`、`%2`、`%L1` 等参数的多重集合；通用参数仍为 `{n}` / `{q}`。用户数据在翻译模板之后一次插入。迭代变量帮助中的 `{i}`、`{i0}`、`{n}`、`{i:03}` 保留原样。

界面保存来源与渲染值以便重新翻译；节点库、队列、快速配置、属性表单及搜索帮助在语言变化后刷新。标准按钮优先使用语言包，其他 Qt 控件按当前 locale 加载 Qt 自带目录；没有安装对应 Qt 目录的系统控件仍受安装环境限制。

[tools/plugin_data.py](../tools/plugin_data.py)约束本包的数据结构、完整性和权限；官方 SDK builder 负责生成宿主安装 ZIP。构建调用真实 SDK 两次，比较输出并验证包内清单。三个相邻 SDK 的已审查指纹记录在锁文件中，SDK 移动目录后仍可按相同内容使用。

更新通用翻译应修改 `locales/*.json`；Qt 翻译修改 `qt-locales/*.json`。Qt 客户端文案变化后运行 `tools/extract_qt_catalog.py` 更新 `reference/qt-strings.json`，补齐五种译文，再运行 `tools/build_qt.py --all` 及其 `--check` 检查。显示信息修改模板；版本和客户端范围同步兼容声明。重建通用包并提交生成的根清单，保留官方快照和 SDK 归属。SDK 升级时先审查 builder、schema、引用键及客户端差异，再更新锁文件和相应测试。

Python 本地回归验证数据和构建。真实客户端类、语言切换、持久化和设备排版需要各自的宿主测试或平台验收，不能从 Python 成功推定。可重跑入口见 [build-verification.md](build-verification.md)，本轮实际执行范围以 [verification.md](verification.md) 为准。
