# 构建与复核方法

本页说明多语言包 `1.2.0-preview.1` 的重现方法。实际执行日期、成品指纹、测试结果及限制统一记录于 [verification.md](verification.md)，本页不沿用旧繁体中文单语言包的历史结果。

## 环境与入口

需要 Python 3.9+ 标准库及已审查的 FPP plugin SDK。以下命令在本插件根目录执行：

```sh
python3 -B tools/build.py
python3 -B -m unittest discover -s tests -v
python3 -B tools/build.py --check --output dist/multilingual-1.2.0-preview.1.fppplugin
```

构建默认选择相邻 `../FFmpeg_plus_plus/plugin_sdk`。可用 `FPP_SDK_ROOT` 或 `--sdk-root` 覆盖；显式参数优先。三个客户端 SDK 均有受审查的指纹，可分别复核既有成品：

```sh
python3 -B tools/build.py --sdk-root ../FFmpeg_plus_plus/plugin_sdk --check --output dist/multilingual-1.2.0-preview.1.fppplugin
python3 -B tools/build.py --sdk-root ../FFmpeg_plus_plus-qt-ui-port/plugin_sdk --check --output dist/multilingual-1.2.0-preview.1.fppplugin
python3 -B tools/build.py --sdk-root ../FFmpeg_plus_plus-mobile_UI/plugin_sdk --check --output dist/multilingual-1.2.0-preview.1.fppplugin
```

首次使用时先运行普通构建生成根清单及成品，再执行 `--check`。SDK checkout 可以位于其他目录，指纹只约束文件内容。锁文件见 [sdk.lock.json](../sdk.lock.json)；发现新指纹时先审查差异。工具不会自行下载 SDK 或依赖。

## 构建保证

[tools/build.py](../tools/build.py)从脚本位置寻找插件来源，普通构建依次完成：

1. 校验 SDK builder 和官方键参考的已批准指纹，载入官方 302 项与额外 27 个客户端键。
2. 读取五份 `locales/*.json`，检查精确键集合、非空字符串、重复键、占位符、UTF-16 与 UTF-8 大小限制。
3. 将五份译文按固定顺序写入模板副本，验证版本、语言 envelope、必需能力及零权限声明。
4. 在系统临时目录通过真实 SDK `build_plugin.py --self-test` 连续生成两个 ZIP，验证条目、清单与来源一致，比较全部字节。
5. 再次装配来源以检测构建期间的输入变化，全部成功后原子写入生成的根清单、安装包与构建信息。

默认安装包为 `dist/multilingual-1.2.0-preview.1.fppplugin`。安装 ZIP 只有紧凑的 `manifest.json`；仓库根清单为便于审查的缩进 JSON，两者内容相同。`.build-info.json` 包含插件版本、客户端声明、语言和键数、来源及 SDK 指纹、成品指纹、Python 和 zlib 版本。

`--check` 复核仓库根清单，并在临时目录双重建。指定 `--output` 时还会读取既有 ZIP，与维护来源及新构建比较；不更新项目文件。普通构建的 `--output` 可指定新的 `.fppplugin` 路径。

相同 SDK、Python 和 zlib 环境中的重复构建比较可以证明本轮字节一致；跨压缩库版本仍应单独比对成品。`dist/` 和 agent 工作目录不提交到 Git，验证临时副本和日志放在仓库外。

## 检查范围

完整 Qt 包通过 `python3 -B tools/build_qt.py --all` 构建，通过相同命令加 `--check` 复核。每个语言单独执行两次真实 SDK 构建，输出 `dist/qt-<locale>-1.2.0-preview.1.fppplugin`、清单及指纹。更新词库先运行 `python3 -B tools/extract_qt_catalog.py`，需要相邻 Qt 源码。

完成客户端重建后，可运行 `python3 -B tools/check_complete_qt.py --qt-build /path/to/qt-build --build-dir /data/tmp/fpp-qt-check`。该探针安装五个真实完整包，逐条核对实际客户端完整目录，并在同一控件树中正反切换五种语言；旧 90 标签探针不作为完整 Qt 覆盖证据。构建目录必须位于仓库外。

[tests/test_tooling.py](../tests/test_tooling.py)覆盖数据完整性、占位符、权限、大小、SDK 指纹、根清单过期和 ZIP 内容等错误输入。SDK 自检验证安装包声明，不代表运行过 WASM；本包没有 WASM。宿主契约和设置测试位于 [tests/host](../tests/host)，需要相应宿主的 Flutter 测试环境。

源码审查、数据回归与真实客户端执行应分别记录。Windows、Linux、macOS 原生 GUI、Android 实机、系统文件选择器、字体覆盖和放大文字排版的结果，以实际执行证据为准，不能由安装包构建成功推定。

维护者修改译文、模板、兼容声明或工具后，应重建、运行适用检查，再提交维护来源和生成的 [manifest.json](../manifest.json)。
