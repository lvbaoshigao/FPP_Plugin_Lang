#!/usr/bin/env python3
"""Compile read-only Qt/Android host sources and validate the delivered package.

Requires a C++20 compiler, Qt6Core development files, Java, and cached Kotlin
compiler/stdlib/org.json JARs (or the explicit environment paths below). All
compiler outputs and extracted files live outside the repository. This checks
the actual Qt manifest parser and Android JVM parser/locale resolution, not UI.
Set KOTLIN_COMPILER_CP, KOTLIN_STDLIB and JSON_JAR for explicit JAR paths.
--qt-build also exercises Qt package installation and runtime language hooks.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def run(command, environment=None):
    result = subprocess.run(command, check=True, text=True, capture_output=True, timeout=180, env=environment)
    if result.stdout.strip():
        print(result.stdout.strip(), flush=True)
    return result.stdout


def cached_jar(group, artifact, version=None):
    cache = Path(os.environ.get("GRADLE_USER_HOME", Path.home() / ".gradle"))
    base = cache / "caches/modules-2/files-2.1" / group / artifact
    matches = sorted(base.glob((version or "*") + "/*/" + artifact + "-*.jar"))
    if not matches:
        raise ValueError("Missing cached JAR: " + group + ":" + artifact)
    return matches[-1]


def verify_qt_runtime(qt, build, package, stage):
    """Use a built Ninja Qt client for unrelated application dependencies.

    Recompile the current original package installer, language runtime and
    manifest validator. Existing app archives supply only other dependencies.
    Never invoke a build in or write to the user's client checkout.
    """
    cache = (build / "CMakeCache.txt").read_text(encoding="utf-8")
    configured_root = re.search(r"^CMAKE_HOME_DIRECTORY:INTERNAL=(.*)$", cache, re.MULTILINE)
    if configured_root is None or Path(configured_root[1]).resolve() != qt:
        raise ValueError("--qt-build must belong to --qt-root")
    ninja = (build / "build.ninja").read_text(encoding="utf-8")
    marker = "build qt_app/app/CMakeFiles/ffmpegpp_app.dir/general_settings.cpp.o:"
    if marker not in ninja:
        raise ValueError("--qt-build must contain the built Qt application's Ninja targets")
    block = ninja[ninja.index(marker):].split("\nbuild ", 1)[0]
    match = re.search(r"^  INCLUDES = (.*)$", block, re.MULTILINE)
    if match is None:
        raise ValueError("Cannot read Qt application's compiler include paths")
    flags = ["-std=c++20", "-O0", "-fPIC", "-I" + str(qt / "qt_app"), *shlex.split(match[1])]
    sources = [ROOT / "tests/native/qt_runtime_probe.cpp", qt / "qt_app/app/general_settings.cpp",
               qt / "qt_app/app/extension_settings.cpp", qt / "qt_app/plugins/manifest_validation.cpp"]
    objects = []
    for source in sources:
        target = stage / ("runtime-" + source.stem + ".o")
        run([os.environ.get("CXX", "c++"), *flags, "-c", str(source), "-o", str(target)])
        objects.append(target)
    archives = sorted(build.glob("qt_app/**/lib*.a"))
    if not archives:
        raise ValueError("--qt-build has no built Qt application archives")
    resources = sorted(build.glob("qt_app/theme/CMakeFiles/ffmpegpp_theme_resources_1.dir/.qt/rcc/*.o"))
    qt_flags = shlex.split(run(["pkg-config", "--libs", "Qt6Widgets", "Qt6Core", "Qt6Network",
                               "Qt6Concurrent", "Qt6Svg", "Qt6DBus"]).strip())
    binary = stage / "qt_runtime_probe"
    run([os.environ.get("CXX", "c++"), *map(str, objects), *map(str, resources),
         "-Wl,--start-group", *map(str, archives), "-Wl,--end-group", *qt_flags,
         "-lz", "-ldl", "-o", str(binary)])
    result = run([str(binary), str(package)], dict(os.environ, QT_QPA_PLATFORM="offscreen")).strip()
    fingerprints = {str(path): hashlib.sha256(path.read_bytes()).hexdigest() for path in archives + resources}
    return result, fingerprints


def verify(args, stage):
    qt = args.qt_root.resolve()
    mobile = args.mobile_root.resolve()
    package = args.package.resolve()
    qt_sources = [qt / "qt_app/plugins/manifest_validation.cpp", qt / "qt_app/model/model.cpp"]
    mobile_base = mobile / "android/app/src/main/kotlin/com/ffmpegpp/ffmpegpp_gui"
    mobile_sources = [mobile_base / "plugins" / name for name in
                      ("PluginJson.kt", "PluginArchive.kt", "PluginManifest.kt", "PluginContributions.kt")]
    mobile_sources.append(mobile_base / "LanguageKeys.kt")
    watched = qt_sources + mobile_sources + [qt / "qt_app/app/language_keys.inc"]
    if args.qt_build:
        watched += [qt / "qt_app/app/general_settings.cpp", qt / "qt_app/app/extension_settings.cpp",
                    qt / "qt_app/app/extension_browser.inc"]
    before = {str(path): hashlib.sha256(path.read_bytes()).hexdigest() for path in watched}
    with zipfile.ZipFile(package) as archive:
        manifest_bytes = archive.read("manifest.json")
    manifest_path = stage / "manifest.json"
    manifest_path.write_bytes(manifest_bytes)
    qt_flags = shlex.split(run(["pkg-config", "--cflags", "--libs", "Qt6Core"]).strip())
    qt_binary = stage / "qt_manifest_probe"
    run([os.environ.get("CXX", "c++"), "-std=c++20", "-O0",
         "-I" + str(qt / "qt_app"), "-I" + str(qt / "server_cpp/include"),
         str(ROOT / "tests/native/qt_manifest_probe.cpp"), *map(str, qt_sources),
         *qt_flags, "-o", str(qt_binary)])
    qt_result = run([str(qt_binary), str(manifest_path), str(ROOT / "locales")]).strip()
    qt_runtime, qt_dependencies = None, {}
    if args.qt_build:
        qt_runtime, qt_dependencies = verify_qt_runtime(qt, args.qt_build.resolve(), package, stage)
    compiler_cp = os.environ.get("KOTLIN_COMPILER_CP")
    compiler = None if compiler_cp else cached_jar("org.jetbrains.kotlin", "kotlin-compiler-embeddable")
    version = compiler.parents[1].name if compiler else None
    stdlib = Path(os.environ.get("KOTLIN_STDLIB") or cached_jar("org.jetbrains.kotlin", "kotlin-stdlib", version))
    json_jar = Path(os.environ.get("JSON_JAR") or cached_jar("org.json", "json"))
    if not compiler_cp:
        compiler_jars = [compiler, stdlib, cached_jar("org.jetbrains.kotlin", "kotlin-daemon-embeddable", version),
                         cached_jar("org.jetbrains.kotlin", "kotlin-reflect"),
                         cached_jar("org.jetbrains.kotlinx", "kotlinx-coroutines-core-jvm"),
                         cached_jar("org.jetbrains", "annotations")]
        compiler_cp = os.pathsep.join(map(str, compiler_jars))
    runtime_cp = os.pathsep.join(map(str, [stdlib, json_jar]))
    classes = stage / "kotlin-classes"
    run(["java", "-cp", compiler_cp, "org.jetbrains.kotlin.cli.jvm.K2JVMCompiler",
         "-no-stdlib", "-no-reflect", "-jvm-target", "17", "-classpath", runtime_cp,
         "-d", str(classes), *map(str, mobile_sources), str(ROOT / "tests/native/MobileLanguageProbe.kt")])
    mobile_result = run(["java", "-cp", str(classes) + os.pathsep + runtime_cp,
                         "com.ffmpegpp.ffmpegpp_gui.MobileLanguageProbeKt", str(package),
                         str(mobile / "android/app/src/main/assets/plugin_sdk"), str(ROOT / "locales")]).strip()
    after = {str(path): hashlib.sha256(path.read_bytes()).hexdigest() for path in watched}
    if before != after:
        raise ValueError("Host source files changed during verification")
    report = {"package": package.name, "package_sha256": hashlib.sha256(package.read_bytes()).hexdigest(),
              "qt": qt_result, "qt_runtime": qt_runtime, "qt_runtime_dependencies_sha256": qt_dependencies,
              "android_jvm": mobile_result, "host_sources_sha256": before,
              "host_sources_unchanged": True, "native_ui_tested": False}
    (stage / "native-host-results.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", type=Path, required=True)
    parser.add_argument("--qt-root", type=Path, default=ROOT.parent / "FFmpeg_plus_plus-qt-ui-port")
    parser.add_argument("--mobile-root", type=Path, default=ROOT.parent / "FFmpeg_plus_plus-mobile_UI")
    parser.add_argument("--qt-build", type=Path, help="Optional already built Ninja Qt client; also test actual ZIP install, five locales and disable/remove")
    parser.add_argument("--build-dir", type=Path, help="Optional persistent compiler output directory outside this repository")
    args = parser.parse_args()
    try:
        if args.build_dir:
            stage = args.build_dir.resolve()
            if stage == ROOT or ROOT in stage.parents:
                raise ValueError("Build directory must be outside the repository")
            stage.mkdir(parents=True, exist_ok=True)
            verify(args, stage)
        else:
            with tempfile.TemporaryDirectory(prefix="fpp-native-hosts-") as temporary:
                verify(args, Path(temporary))
    except subprocess.CalledProcessError as error:
        parser.exit(1, str(error) + "\n" + error.stdout + error.stderr)
    except (ValueError, OSError, zipfile.BadZipFile) as error:
        parser.exit(1, str(error) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
