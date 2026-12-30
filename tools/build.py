#!/usr/bin/env python3
"""Build/check the five-language pack using the FPP SDK; Python 3.9+ standard library."""
import argparse
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import zipfile
import zlib

from plugin_data import (
    ROOT, HOST_VERSION, LOCALES, assemble, check_generated_manifest, load_reference,
    pretty_bytes, read_json, sha256, verify_package,
)


def resolve_sdk(explicit=None, root=ROOT):
    configured = explicit or os.environ.get("FPP_SDK_ROOT")
    path = Path(configured).expanduser() if configured else root.parent / "FFmpeg_plus_plus" / "plugin_sdk"
    path = path.resolve()
    lock = read_json(root / "sdk.lock.json")
    if lock["host_version"] != HOST_VERSION:
        raise ValueError("SDK lock host version differs from reviewed contract")
    for relative, expected in lock["files"].items():
        source = path / relative
        if not source.is_file():
            raise ValueError("SDK file missing: " + str(source) + "; pass --sdk-root /path/to/plugin_sdk")
        approved = [expected] + lock.get("compatible_files", {}).get(relative, [])
        if sha256(source.read_bytes()) not in approved:
            raise ValueError("SDK fingerprint changed: " + relative + "; validate the SDK update before updating sdk.lock.json")
    load_reference(root)
    return path


def run_sdk_builder(sdk_root, stage, output):
    command = [sys.executable, "-B", str(sdk_root / "tools" / "build_plugin.py"),
               "--example", str(stage), "--output", str(output), "--self-test"]
    environment = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    result = subprocess.run(command, env=environment, capture_output=True, text=True, encoding="utf-8", timeout=60)
    if result.returncode:
        raise ValueError("SDK builder failed (exit " + str(result.returncode) + "):\n" + result.stdout + result.stderr)
    return result.stdout.strip()


def sdk_rebuild(sdk_root, manifest):
    """Build twice through the SDK CLI, checking the actual outputs byte for byte."""
    with tempfile.TemporaryDirectory(prefix="fpp-multilingual-") as temporary:
        stage = Path(temporary)
        (stage / "manifest.json").write_bytes(pretty_bytes(manifest))
        first, second = stage / "first.fppplugin", stage / "second.fppplugin"
        run_sdk_builder(sdk_root, stage, first)
        run_sdk_builder(sdk_root, stage, second)
        verify_package(first, manifest)
        verify_package(second, manifest)
        data = first.read_bytes()
        if data != second.read_bytes():
            raise ValueError("SDK repeated builds produced different package bytes")
        return data


def atomic_write(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(prefix="." + path.name + ".", dir=str(path.parent))
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(temporary, 0o644)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def build_info(root, manifest, package, sdk):
    sources = ["manifest.template.json", "reference/language-strings.json",
               "reference/client-strings.json", "sdk.lock.json", "compatibility.json",
               "tools/build.py", "tools/plugin_data.py"]
    sources += ["locales/" + locale + ".json" for locale in LOCALES]
    return {
        "plugin_id": manifest["id"], "version": manifest["Basic_info"]["Version"],
        "host_version": HOST_VERSION, "package_sha256": sha256(package), "package_bytes": len(package),
        "locales": list(LOCALES),
        "keys_per_locale": len(manifest["language_packs"][0]["strings"]),
        "clients": read_json(root / "compatibility.json")["clients"],
        "generated_manifest_sha256": sha256(pretty_bytes(manifest)),
        "source_sha256": {relative: sha256((root / relative).read_bytes()) for relative in sources},
        "sdk_sha256": {relative: sha256((sdk / relative).read_bytes())
                       for relative in read_json(root / "sdk.lock.json")["files"]},
        "python_version": platform.python_version(), "zlib_version": zlib.ZLIB_RUNTIME_VERSION,
        "repeated_sdk_builds_identical": True,
    }


def build(root=ROOT, sdk_root=None, output=None, check=False):
    root = Path(root).resolve()
    sdk = resolve_sdk(sdk_root, root)
    manifest = assemble(root)
    if check:
        check_generated_manifest(root / "manifest.json", manifest)
    destination = Path(output).expanduser().absolute() if output is not None else None
    if destination is not None and destination.suffix != ".fppplugin":
        raise ValueError("output must have .fppplugin extension")
    if destination is not None and destination.is_symlink():
        raise ValueError("output must not be a symlink")
    data = sdk_rebuild(sdk, manifest)
    # A translator/editor may have changed an input while the subprocesses ran.
    if assemble(root) != manifest:
        raise ValueError("inputs changed during build; retry after the edit finishes")
    if check:
        if destination is not None:
            verify_package(destination, manifest)
            if destination.read_bytes() != data:
                raise ValueError("existing package bytes differ from fresh SDK rebuild")
        return manifest, data, None
    if destination is None:
        destination = root / "dist" / ("multilingual-" + manifest["Basic_info"]["Version"] + ".fppplugin")
    info = pretty_bytes(build_info(root, manifest, data, sdk))
    # Only validated, reproducible data reaches the stable root manifest and dist.
    atomic_write(root / "manifest.json", pretty_bytes(manifest))
    atomic_write(destination, data)
    atomic_write(destination.with_suffix(".build-info.json"), info)
    return manifest, data, destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdk-root", type=Path, help="SDK directory / SDK 目錄; also FPP_SDK_ROOT")
    parser.add_argument("--output", type=Path, help="package destination, or existing package to verify with --check / 成品路徑")
    parser.add_argument("--check", action="store_true", help="check root manifest and rebuild twice without writing project files / 唯讀自檢")
    args = parser.parse_args()
    try:
        manifest, data, destination = build(sdk_root=args.sdk_root, output=args.output, check=args.check)
    except (ValueError, OSError, KeyError, TypeError, IndexError, subprocess.SubprocessError, zipfile.BadZipFile) as error:
        print("失敗 / Failed: " + str(error), file=sys.stderr)
        return 1
    count = len(manifest["language_packs"][0]["strings"])
    print("通過 / Passed: " + str(len(LOCALES)) + " locales × " + str(count) +
          " keys; placeholders; source/manifest/package consistency; two identical SDK builds.")
    print("SHA-256: " + sha256(data) + " (" + str(len(data)) + " bytes)")
    if destination is not None:
        print("成品 / Package: " + str(destination))
    elif args.output:
        print("已核對成品 / Verified package: " + str(args.output))
    return 0


if __name__ == "__main__":
    sys.exit(main())
