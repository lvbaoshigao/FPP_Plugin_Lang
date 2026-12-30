# 多语言插件验证记录

## 1.2.0-preview.1（2026-12-30）

本轮完成繁体中文、日语、德语、法语和韩语的 Qt 完整词库：每种语言 **2,433 项**，五个单语言 Qt 包共 **12,165 项**。通用包保持每种 329 项、共 1,645 项，供 Flutter PC、Kotlin Android 及旧 Qt 接口使用。目标客户端均为 `6.0.0-beta3`；Qt 完整包额外要求 `qt_ui_strings.v1`，须配套本轮更新的 Qt 客户端。

本次修改了相邻 Qt 客户端的产品源码，包括完整词库查询、动态语言切换、模板参数保护、标准按钮、节点库、属性表单及设置/队列/AI/项目等调用点；下文旧版本“未修改客户端源码”的记录只描述当时的历史验证。没有修改 Flutter 或 Kotlin 客户端产品源码。旧 90 标签探针仅验证旧接口，不再作为整个 Qt 界面已完成翻译的证据。

配套 Qt 客户端本地提交为 `d5b6c8bc63bb65bde858c2a3b0386c8154a640c7`。本记录中的完整包测试和 Linux 编译产物对应此提交的源码。

### 安装包与大小

文件名均以 `-1.2.0-preview.1.fppplugin` 结尾；安装 ZIP 只包含根 `manifest.json`，无执行代码。

| 文件前缀 | ZIP 字节 | SHA-256 |
| --- | ---: | --- |
| `multilingual` | 25,731 | `3b078d6d5a959a5a71ec4499c4c299e8ddea597f44937df9f83b0c8292095d9d` |
| `qt-zh-Hant` | 62,055 | `03d8c91b7974eb52fbd478b718060ae4b24e14369dc7840647a2593e75db941f` |
| `qt-ja` | 69,731 | `9c3fa3c8ac2649ece221a2b4d1d59758b78362e39f790649bc6a6227c7a85b9a` |
| `qt-de` | 66,210 | `a7dae0aef4d52e50651a998f174ba4d14039870f32e9aa8dbdbab3c509a2bd4a` |
| `qt-fr` | 66,591 | `51e9ffa107f46e028a93d107d470f7d5fe597b8ba817b8497b193d859df1266b` |
| `qt-ko` | 64,316 | `9bf3971c97cbb389ebf6668b0a9b0f30e7250dc47159a3a329892035217c0506` |

五个 Qt 字符串字典的紧凑 UTF-8 大小依次为 139,249、195,442、172,842、179,632、178,631 字节，全部满足原有 192 KiB 上限；各清单的紧凑版和缩进版均在 256 KiB 内。日语字典只余 1,166 字节预算，后续扩充必须继续检查大小。Qt 包仅含 Qt 专用哈希键，不重复放入 329 个通用键。

### 数据、真实安装与界面回归

| 检查 | 结果 |
| --- | --- |
| Python 数据及构建回归 | 26 项全部通过 |
| Qt 词表与编译客户端目录 | 2,433 项键、规范中文和英文精确一致 |
| 五个 Qt 包重复构建 | 每包真实 SDK 连续构建两次，完整字节相同；`--check` 通过 |
| 通用包重复构建 | 与根清单、最终 ZIP 和固定 SHA-256 一致 |
| Qt 完整包真实安装与切换 | 5 种语言、24,330 次逐条核对、同一控件树 10 次切换全部通过 |
| Qt 语言运行时回归 | 6 项全部通过 |
| Qt 设置完整回归 | 137 项全部通过，包含 640px / 18pt 布局回归 |
| Qt 主窗口回归 | 46 项全部通过 |
| Qt 节点库回归 | 34 项全部通过 |
| Qt 属性面板回归 | 19 项全部通过 |
| Qt 编辑器受影响用例 | 文件、草稿、校验、状态显示等 42 项全部通过 |
| Flutter 通用包宿主及设置 | 26 项全部通过，读取本版实际 ZIP |
| Qt 通用包清单 / Kotlin JVM | 各验证 5 种语言、1,645 项译文，通过 |
| 更新 Qt 对通用包的兼容回归 | 450 次旧标签核对及实际安装、启停、重启用、卸载全部通过 |

完整包探针链接最终编译的 Qt 客户端库，安装并启用五个真实 ZIP，不以源码 JSON 代替安装结果。检查涵盖标签、无障碍名称、占位符和不透明路径参数、组合框、页签、标准按钮、实际属性面板及图数据不变、运行环境设置状态的重新翻译、窄面板按钮换行，以及后台线程查询翻译时切换语言。布局断言在真实滚动容器中等待语言事件和布局请求处理完毕后执行。

```text
QT_COMPLETE_PASS locales=5 catalog_entries=2433 actual_hash_checks=24330 live_tree_switches=10 templates_paths_combos_tabs_standard_buttons=pass
```

重跑命令：

```sh
python3 -B tools/extract_qt_catalog.py --check
python3 -B tools/build_qt.py --all --check
python3 -B tools/build.py --check --output dist/multilingual-1.2.0-preview.1.fppplugin
python3 -B -m unittest discover -s tests -v
python3 -B tools/check_complete_qt.py \
  --qt-build /tmp/ffpp-parity.PwidCSeF/qt \
  --build-dir /data/tmp/fpp-complete-qt-verification
python3 -B tools/check_native_hosts.py \
  --package dist/multilingual-1.2.0-preview.1.fppplugin \
  --qt-build /tmp/ffpp-parity.PwidCSeF/qt \
  --build-dir /data/tmp/fpp-lang-1.2-native
```

### 客户端编译与边界

Linux x86_64 / Qt 6.8.2 下成功编译 `ffmpegpp_qt`、`ffmpegpp_language_pack_test`、`ffmpegpp_settings_test`、`ffmpegpp_library_tests`、`ffmpegpp_app_test`、`ffmpegpp_editor_test`，并用 CMake 安装生成包含后端、Qt 依赖和平台插件的可搬移目录。随包包含 `zh_CN`、`zh_TW`、`ja`、`de`、`fr`、`ko` 六份 Qt 标准控件目录。最终安装目录的 `--smoke-exit`、`--network-check`、`--backend-check` 均以 0 退出，TLS 后端可加载，实际后端 ping 返回 `pong=true`。

编译目录、依赖、日志、安装状态、交付产物与 agent 工作文件均位于仓库外；插件仓库 `dist/` 和 agent 工作目录保持 Git 排除。Qt 规范中英文参考的原始许可保留于 `LICENSES/FPP-Qt-SOURCE.txt`，不能将其概括为 SDK 的 MIT 许可。

本轮编译的是 Linux 客户端和六个插件包，未生成 Windows/macOS 客户端或 Android APK。Qt 检查使用 offscreen，Kotlin 使用实际 JVM 解析和语言选择代码；未执行 Windows/macOS 原生 GUI、Android 真机或各系统字体、文件选择器的完整验收。翻译覆盖以已审查的 2,433 项 Qt 词库及 329 项通用接口为准，用户数据、第三方插件文本及原始后端诊断保留原文，不声明 iOS 支持。

## 1.1.0-preview.2 历史身份调整（2026-12-30）

本版本将插件 ID 改为 `io.github.lvbaoshigao.fpp.multilingual`，名称仍为“多语言包”。旧 ID `io.github.lvbaoshigao.fpp.language-zh-hant` 与新版是不同安装身份；请先停用或卸载旧包，再导入、启用新版并重新选择应用语言。宿主不会自动替换旧包或迁移已保存的语言选择。五种语言的译文、权限及宿主版本范围保持不变。

| 项目 | 结果 |
| --- | --- |
| 文件 | `dist/multilingual-1.1.0-preview.2.fppplugin` |
| SHA-256 | `0717ea514e5019ffb789255b2cbef07d59d62f0a45a081cd8d6d8ad4c231233b` |
| ZIP 大小 | 25,731 字节 |
| ZIP 内容 | 仅根 `manifest.json`，78,085 字节 |
| 仓库根清单 | 同内容的缩进 JSON，95,310 字节 |

本轮重新执行 Python 本地回归，**22 项全部通过**。Flutter、Qt 和 Android 三份已批准 SDK 各连续构建两次，并通过 `--check --output dist/multilingual-1.1.0-preview.2.fppplugin` 核对根清单和全部成品字节；结果均与上表一致。宿主测试中的安装包名称、ID、版本及固定成品指纹已同步更新。

使用下文同一隔离 Flutter 宿主副本、同一组测试入口及新版实际 ZIP 重新执行，**26 项全部通过**，覆盖新 ID/版本解析、安装启停卸载、五种语言与放大文字设置交互。

本轮另执行以下原生宿主验证，Qt 清单解析、Qt 实际安装/语言切换/停用/重启用/卸载，以及 Android JVM 解析和语言选择探针均通过：

```sh
python3 -B tools/check_native_hosts.py \
  --package dist/multilingual-1.1.0-preview.2.fppplugin \
  --build-dir /data/tmp/fpp-lang-id-20261230 \
  --qt-build /tmp/ffpp-parity.PwidCSeF/qt
```

Qt 报告 `locales=5 translations=1645` 和 `mapped_label_checks=450 install_enable_select_disable_reenable_remove=pass`；Android 报告 `locales=5 translations=1645`，成品指纹与上表一致。验证报告确认所读宿主源码未改变。原生探针使用 offscreen Qt 和 JVM；本轮未执行 Windows/macOS GUI 或 Android 真机验收。

## 1.1.0-preview.1 历史验证

以下记录对应更名前的旧 ID 和旧成品，保留用于追溯；其中的旧版成品指纹及同 ID 升级说明不适用于新版。

本记录对应 2026-12-30 的 `1.1.0-preview.1`，覆盖 Flutter 原版、Qt 重构版和 Kotlin Android 重构版，三者客户端版本均为 `6.0.0-beta3`。验证使用最终安装包与各分支原始宿主代码；依赖副本、编译输出、日志和安装状态均在仓库外。

### 最终成品

| 项目 | 结果 |
| --- | --- |
| 文件 | `dist/multilingual-1.1.0-preview.1.fppplugin` |
| SHA-256 | `7f16fbbcb99f66fd894f24e1f8902a3fd342fa67efbeda987efa3f52ec9aef4f` |
| ZIP 大小 | 25,736 字节 |
| ZIP 内容 | 仅根 `manifest.json`，78,089 字节 |
| 仓库根清单 | 同内容的缩进 JSON，95,314 字节 |
| 译文 | 五种语言各 329 项，共 1,645 项 |
| 客户端约束 | `=6.0.0-beta3`，同时要求两项语言能力 |

保留旧 ID 以支持同 ID 升级。SemVer 比较忽略构建元数据，`6.0.0-beta3+2` 也满足约束；这不表示其他 beta 或正式版已经验证。

### 数据与 SDK 构建

以下命令均成功，Python 本地回归 **22 项全部通过**：

```sh
python3 -B tools/build.py
python3 -B -m unittest discover -s tests -v
python3 -B tools/build.py --check --output dist/multilingual-1.1.0-preview.1.fppplugin
python3 -B tools/build.py --check --sdk-root ../FFmpeg_plus_plus-mobile_UI/plugin_sdk --output dist/multilingual-1.1.0-preview.1.fppplugin
python3 -B tools/build.py --check --sdk-root ../FFmpeg_plus_plus-qt-ui-port/plugin_sdk --output dist/multilingual-1.1.0-preview.1.fppplugin
```

每份 SDK 都以 `--self-test` 重建两次，全部 ZIP 字节相同，并与交付包一致。回归覆盖五种精确键集合、缺键/重复键/未知键、非空文本、四个参数模板、占位符、UTF-16/UTF-8 大小预算、256 KiB 精确边界、权限、过期兼容声明、根清单与 ZIP 篡改、SDK 指纹/移位及非项目目录执行。

官方 302 项快照保持原样。已审查的 Flutter builder 更新涉及特定示例校验和 WASM 链接参数，Qt/Kotlin builder 另支持 settings、platforms、host_action；均未改变本包使用的语言 envelope 和纯数据 ZIP 编码。三份 SDK 的实际成品字节比较也通过。

### Flutter 原版

在 `/data/tmp/fpp-lang-flutter-5j1j_taz/host` 的隔离副本中，使用 Flutter 3.50.1、Dart 3.14.0、独立 PUB_CACHE，先执行 `flutter --no-version-check pub get --offline --enforce-lockfile`，再执行：

```sh
flutter --no-version-check test --no-pub --concurrency=1 --reporter expanded \
  --dart-define=FPP_PLUGIN_ROOT=/data/home/git/FPP_Plugin_Lang \
  test/plugin_language_pack_test.dart \
  test/plugin_language_settings_test.dart \
  test/plugin_extension_lifecycle_test.dart \
  /data/home/git/FPP_Plugin_Lang/tests/host
```

结果为 **26 项全部通过**：14 项宿主既有回归、10 项本插件契约测试及 2 项设置交互测试。测试读取固定 SHA-256 的真实 ZIP，经宿主 ZIP/CRC 校验、PluginManifest、PluginLanguagePack 和 PluginManager 处理。

五种语言全部 298 个公共 getter、4 个参数方法、地区标签、参数原样插入、本地化名称、无 WASM 生命周期、重启、停用、卸载及不兼容版本均通过。桌面设置列出五种语言；移动布局在 360 × 760、2 倍文字缩放下逐一选择五种语言并切回 English，未出现布局异常。

原客户端 797 个文件指纹及 Git 状态保持一致，原目录未生成 `.dart_tool`，隔离锁文件与原件相同。宿主有现存 Windows 片段着色器警告，没有测试失败；本轮未执行 Windows 原生构建。

### Qt 重构版

[原生验证工具](../tools/check_native_hosts.py)编译原始 `manifest_validation.cpp` 和模型代码，结合[清单探针](../tests/native/qt_manifest_probe.cpp)，检查最终包五个 envelope、1,645 项译文、Qt 全部映射键、不兼容版本及错误回退语言。

[运行时探针](../tests/native/qt_runtime_probe.cpp)编译当前 `general_settings.cpp`、`extension_settings.cpp` 和校验代码，链接对应 Qt 构建的宿主库，在隔离 QSettings/安装目录中调用真实 ZIP 安装、启用、语言选择及 `localize` API。Qt 使用 offscreen 平台。

结果为 `QT_RUNTIME_PASS locales=5 mapped_label_checks=450 install_enable_select_disable_reenable_remove=pass`：五种语言各 90 个源码标签均与包内译文一致，停用、重新启用及卸载后的语言可选性与回退也通过。

### Kotlin Android 重构版

使用缓存 Kotlin 2.3.10、JVM 17 目标及 org.json 20240303，直接编译原始 `PluginArchive.kt`、`PluginJson.kt`、`PluginManifest.kt`、`PluginContributions.kt` 和 `LanguageKeys.kt`，结合 [Android 探针](../tests/native/MobileLanguageProbe.kt)执行最终 ZIP。

五种语言全部 1,645 项译文、Android 283 个静态映射键、4 个参数模板、地区/下划线标签、本地化名称/简介、显式插件所有者绑定、缺失/停用插件回退、零权限、版本兼容检查，以及截断 ZIP/错误 envelope 的拒绝均通过。执行的是实际客户端 JVM 解析和语言选择代码，未运行 Android 设备界面。

原生两类测试的重跑命令：

```sh
python3 -B tools/check_native_hosts.py \
  --package dist/multilingual-1.1.0-preview.1.fppplugin \
  --build-dir /data/tmp/fpp-lang-verification \
  --qt-build /tmp/ffpp-parity.PwidCSeF/qt
```

需要 C++/Qt、Java 和 Kotlin 缓存。`--qt-build` 须对应 `--qt-root` 源码且已用 Ninja 编译。省略它仍执行 Qt 清单解析和 Kotlin JVM 验证，不执行 Qt 安装/切换探针。最终整合命令 exit 0，三个探针全部通过，报告 `native-host-results.json` 记录包、宿主源码和链接库指纹，确认所读宿主源码未改变。

### 边界

同一包已经通过三套实际宿主接口。尚未执行 Windows/macOS 原生 GUI、Android 真机导入/文件选择器、各系统字体和完整页面排版验收，不声明 iOS 支持。Flutter 移动布局测试不代替 Kotlin 原生 UI 测试。

329 项覆盖各分支当前开放语言键的并集。未接入语言接口的硬编码文字、动态拼接内容、第三方插件与系统对话框仍由宿主处理，不能单靠本插件替换。构建产物和 agent 工作目录排除在 Git 外；本轮未修改三个客户端仓库的产品源码。
