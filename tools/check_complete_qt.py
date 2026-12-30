#!/usr/bin/env python3
"""Install all five complete packages in a freshly built Qt host and check every key."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import subprocess

from plugin_data import ROOT, LOCALES, assemble, pretty_bytes
from qt_data import assemble_qt


def run(command, **kwargs):
    result = subprocess.run(command, text=True, capture_output=True, timeout=180, **kwargs)
    if result.returncode:
        raise ValueError(result.stdout + result.stderr)
    return result.stdout


def verify(build, stage):
    qt = ROOT.parent / "FFmpeg_plus_plus-qt-ui-port"
    cache = (build / "CMakeCache.txt").read_text()
    configured = re.search(r"^CMAKE_HOME_DIRECTORY:INTERNAL=(.*)$", cache, re.MULTILINE)
    if configured is None or Path(configured[1]).resolve() != qt.resolve():
        raise ValueError("Qt build directory does not match the adjacent Qt client")
    ninja = (build / "build.ninja").read_text()
    marker = "build qt_app/app/CMakeFiles/ffmpegpp_app.dir/general_settings.cpp.o:"
    block = ninja[ninja.index(marker):].split("\nbuild ", 1)[0]
    includes = re.search(r"^  INCLUDES = (.*)$", block, re.MULTILINE)
    archives = sorted(build.glob("qt_app/**/lib*.a"))
    resources = sorted(build.glob("qt_app/theme/CMakeFiles/ffmpegpp_theme_resources_1.dir/.qt/rcc/*.o"))
    if not archives or includes is None:
        raise ValueError("Qt host libraries have not been built")
    sdk_flags = shlex.split(run(["pkg-config", "--libs", "Qt6Widgets", "Qt6Core", "Qt6Network",
                                "Qt6Concurrent", "Qt6Svg", "Qt6DBus"]))
    binary = stage / "qt_complete_probe"
    run([os.environ.get("CXX", "c++"), "-std=c++20", "-O0", "-fPIC",
         "-I" + str(qt / "qt_app"), *shlex.split(includes[1]),
         str(ROOT / "tests/native/qt_complete_probe.cpp"), *map(str, resources),
         "-Wl,--start-group", *map(str, archives), "-Wl,--end-group",
         *sdk_flags, "-lz", "-ldl", "-o", str(binary)])
    version = assemble()["Basic_info"]["Version"]
    packages = [ROOT / "dist" / ("qt-" + locale + "-" + version + ".fppplugin") for locale in LOCALES]
    from plugin_data import verify_package
    for locale, package in zip(LOCALES, packages):
        verify_package(package, assemble_qt(locale))
    output = run([str(binary), *map(str, packages)], env=dict(os.environ, QT_QPA_PLATFORM="offscreen"))
    print(output, end="")
    report = {"result": output.strip(),
              "packages_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in packages},
              "host_dependencies_sha256": {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in archives + resources},
              "qt_sources_sha256": {str(p.relative_to(qt)): hashlib.sha256(p.read_bytes()).hexdigest()
                                     for p in sorted((qt / "qt_app").rglob("*"))
                                     if p.is_file() and p.suffix in {".cpp", ".h", ".hpp", ".inc"}},
              "native_platform_ui_tested": False}
    (stage / "complete-qt-results.json").write_bytes(pretty_bytes(report))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--qt-build", type=Path, required=True)
    parser.add_argument("--build-dir", type=Path, required=True)
    args = parser.parse_args()
    stage = args.build_dir.resolve()
    if stage == ROOT or ROOT in stage.parents:
        parser.error("Build directory must be outside the plugin repository")
    stage.mkdir(parents=True, exist_ok=True)
    try:
        verify(args.qt_build.resolve(), stage)
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        parser.exit(1, str(error) + "\n")


if __name__ == "__main__":
    main()
