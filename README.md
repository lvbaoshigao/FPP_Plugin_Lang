# FFmpeg_plus_plus 多语言包

为 FFmpeg_plus_plus 的 PC 和 Android 客户端提供繁体中文、日语、德语、法语和韩语翻译。当前版本 **1.2.0-preview.1** 提供三端通用基础包，以及五个按语言分发的 Qt 扩展包。通用包每种 329 项；Qt 扩展包每种包含 **2,433 项 Qt 界面译文**。

[English](README.en.md) · [接口契约](docs/contract.md) · [验证记录](docs/verification.md) · [MIT 许可证](LICENSE)

## 语言与客户端

| 语言 | 选择器中的名称 | locale | 缺失文本的后备语言 |
| --- | --- | --- | --- |
| 繁体中文 | 繁體中文 | `zh-Hant` | 简体中文 `zh` |
| 日语 | 日本語 | `ja` | 英语 `en` |
| 德语 | Deutsch | `de` | 英语 `en` |
| 法语 | Français | `fr` | 英语 `en` |
| 韩语 | 한국어 | `ko` | 英语 `en` |

| 客户端源码目录 | 目标版本 | 源码面向的平台 | 已审查的语言接口 |
| --- | --- | --- | --- |
| `FFmpeg_plus_plus` | `6.0.0-beta3` | Windows / Linux / macOS，Flutter 桌面端 | AppStrings 的 298 个 getter、4 个参数方法 |
| `FFmpeg_plus_plus-qt-ui-port` | `6.0.0-beta3`，须包含本次客户端修复 | Windows / Linux / macOS，Qt 桌面端 | 扩展包 2,433 项规范界面文案，保留旧接口兼容 |
| `FFmpeg_plus_plus-mobile_UI` | `6.0.0-beta3` | Kotlin Android 原生客户端 | LanguageKeys.kt 的 283 个不同静态键，另有导航直接查键 |

每种语言的 329 项由官方 SDK 的 302 项及 Qt 新增的 27 项组成。三个客户端按各自接口使用其中的文本。平台列说明源码目标；实际执行的检查及未执行的平台验收见[验证记录](docs/verification.md)。当前不声明 iOS 支持。

清单采用 `format_version=1`、`api_version=1`，要求 `plugin_languages.v1`、`language_packs.v1`，客户端版本约束为 **`app_version: "=6.0.0-beta3"`**。版本匹配后仍须具备两项能力。兼容声明的机器可读版本见 [compatibility.json](compatibility.json)。

插件 ID 为 `io.github.lvbaoshigao.fpp.multilingual`，显示名称为“多语言包”。旧包 ID `io.github.lvbaoshigao.fpp.language-zh-hant` 与新版不同，不会自动替换或迁移；请先停用或卸载旧包，再导入、启用新版并重新选择应用语言，避免相同 locale 的贡献冲突。

## Qt 扩展包安装

Qt 用户需要包含本次翻译接口和调用点修复的新版 Qt 客户端，并声明 `qt_ui_strings.v1`。旧客户端只查询 90 个标签，单独更新包无法解决漏翻；Qt 扩展包会对旧客户端明确报不兼容。目标版本仍为 `6.0.0-beta3`，通过能力标记区分新旧构建。

| 语言 | 安装文件 |
| --- | --- |
| 繁体中文 | `qt-zh-Hant-1.2.0-preview.1.fppplugin` |
| 日语 | `qt-ja-1.2.0-preview.1.fppplugin` |
| 德语 | `qt-de-1.2.0-preview.1.fppplugin` |
| 法语 | `qt-fr-1.2.0-preview.1.fppplugin` |
| 韩语 | `qt-ko-1.2.0-preview.1.fppplugin` |

每包贡献一种显示名带 `· Qt` 的语言。可安装一个或全部五个，在应用语言中选择。ID 为 `io.github.lvbaoshigao.fpp.multilingual.qt.<小写 locale>`，可与通用包共存；Qt 中应选择带 `· Qt` 的条目。Flutter 与 Kotlin Android 继续使用下面的通用包。

完整 Qt 词库位于 [reference/qt-strings.json](reference/qt-strings.json)，译文位于 `qt-locales/*.json`，覆盖设置、队列、快速配置、项目、插件市场、主题、节点库、属性表单、逻辑对话框和搜索帮助等已接入文案。用户名称、路径、外部插件文本、后端原始错误及日志保留原内容。完整性以该明确词库为准，并非所有系统与第三方界面的翻译承诺。

五种完整语言放入同一清单会超过宿主限制，因此分包并保留 192 KiB 字符串、256 KiB 清单上限：

```sh
python3 -B tools/build_qt.py --all
python3 -B tools/build_qt.py --all --check
```

## 通用包安装和切换

1. 从源码构建或取得 `multilingual-1.2.0-preview.1.fppplugin`。
2. 在客户端设置中开启插件系统，进入插件管理；已安装旧 ID 包时先停用或卸载，再导入新版文件。
3. 核对版本和语言贡献，启用本包，并按宿主提示确认预览版。`IsPreview=true`，仅导入不会自动启用或切换语言。
4. 回到“应用语言”或“界面语言”，选择“繁體中文”“日本語”“Deutsch”“Français”或“한국어”。

“插件语言”用于插件名称、简介等显示信息，和应用界面语言可以分别设置。要切换整个应用，请操作应用语言选择器。Qt 和 Kotlin Android 原生客户端内部保存 `plugin:<id>/<locale>`，例如 `plugin:io.github.lvbaoshigao.fpp.multilingual/ja`；正常使用只需选择语言名称，无须手动编辑配置。

停用或移除本包后，相应语言贡献不可用，客户端按自身规则回退到内置语言。若没有出现选项，检查插件总开关、本包启用状态、预览版确认和客户端兼容性。包内不附带字体；日文、韩文等字符的显示依赖设备或宿主选用的字体，缺字时请选择支持该语言的字体。

## 构建与检查

需要 **Python 3.9+、标准库以及匹配指纹的 FPP plugin SDK**。在插件根目录运行：

```sh
python3 -B tools/build.py
python3 -B -m unittest discover -s tests -v
python3 -B tools/build.py --check --output dist/multilingual-1.2.0-preview.1.fppplugin
```

默认使用相邻的 `../FFmpeg_plus_plus/plugin_sdk`。可通过 `FPP_SDK_ROOT` 或优先级更高的 `--sdk-root` 指定 SDK。三个相邻客户端仓库的已审查 SDK 指纹均受支持，例如：

```sh
python3 -B tools/build.py --sdk-root ../FFmpeg_plus_plus-mobile_UI/plugin_sdk
python3 -B tools/build.py --sdk-root ../FFmpeg_plus_plus-qt-ui-port/plugin_sdk
```

Windows 可使用 `py -3`，PowerShell 可设置 `$env:FPP_SDK_ROOT = 'C:/path/to/plugin_sdk'`。SDK 指纹不匹配时应先审查版本差异，不能直接替换锁文件来跳过检查。

构建校验五种语言的键、非空文本、占位符、清单和大小预算，调用真实 SDK 的 `build_plugin.py --self-test` 两次并比较完整 ZIP 字节，成功后才更新：

- [manifest.json](manifest.json)：供宿主读取的生成清单，应随源码提交。
- `dist/multilingual-1.2.0-preview.1.fppplugin`：可导入的安装包。
- 同目录的 `.build-info.json`：来源、SDK 和成品指纹，以及构建环境信息。

`--check` 在临时目录重建，核对根清单；附带 `--output` 时同时核对已有成品，不写回项目文件。安装 ZIP 只有根 `manifest.json`，译文全部内联。包不包含执行代码、WASM、节点或字体；不请求文件读写或网络权限，也没有运行时依赖。构建方法详见[构建说明](docs/build-verification.md)。

## 维护与范围

通用译文分别维护于 [zh-Hant.json](locales/zh-Hant.json)、[ja.json](locales/ja.json)、[de.json](locales/de.json)、[fr.json](locales/fr.json)、[ko.json](locales/ko.json)。Qt 译文维护于 `qt-locales/*.json`；修改 Qt 客户端文案后，以 `python3 -B tools/extract_qt_catalog.py` 更新 `reference/qt-strings.json`，再运行 `python3 -B tools/build_qt.py --all` 及其 `--check` 检查。名称、简介和版本修改 [manifest.template.json](manifest.template.json)，兼容声明同步修改 [compatibility.json](compatibility.json)，然后重新构建通用包。不要直接修改生成的根清单。

[官方键快照](reference/language-strings.json)保持 SDK 原样；[客户端补充键](reference/client-strings.json)单独维护。新增或升级接口时，应同步键集合、五种译文、SDK 锁、兼容声明与测试。四个参数模板保留 `{n}` 或 `{q}`，不使用 ICU 或 printf 语法。详细规则见[接口契约](docs/contract.md)。

本包无法替换客户端未通过语言接口查询的硬编码文案、第三方插件自己的文本、系统对话框或所有动态拼接内容。“329 项完整”表示键集合完整，不等于整个软件的每个页面已经全部翻译。不同系统的字体、排版、文件选择器和语言切换体验仍需在对应客户端确认。

`dist/` 和 agent 工作目录已列入 Git 排除配置，临时验证文件应放在仓库外。更新时提交译文、模板、兼容声明、工具、测试、文档及重新生成的根清单。

本项目译文、工具和文档采用 [MIT](LICENSE)；SDK 参考材料的原作者归属和许可保留于 [NOTICE.md](NOTICE.md) 与 [LICENSES/FPP-SDK-MIT.txt](LICENSES/FPP-SDK-MIT.txt)。
