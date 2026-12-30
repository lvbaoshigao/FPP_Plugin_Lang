#!/usr/bin/env python3
"""Build one or all complete Qt UI language packs without increasing host limits."""
import argparse
from pathlib import Path

from build import atomic_write, build_info, resolve_sdk, sdk_rebuild
from plugin_data import ROOT, LOCALES, pretty_bytes, sha256, verify_package, read_json
from qt_data import assemble_qt, load_qt_reference

def build_qt(locale, sdk_root=None, check=False, root=ROOT):
    sdk = resolve_sdk(sdk_root, root)
    manifest = assemble_qt(locale, root)
    version = manifest["Basic_info"]["Version"]
    output = root / "dist" / ("qt-" + locale + "-" + version + ".fppplugin")
    package = sdk_rebuild(sdk, manifest)
    if assemble_qt(locale, root) != manifest:
        raise ValueError("Qt inputs changed during build")
    if check:
        verify_package(output, manifest)
        if output.read_bytes() != package:
            raise ValueError("Qt package differs from fresh SDK build")
    else:
        atomic_write(output, package)
        atomic_write(output.with_suffix(".manifest.json"), pretty_bytes(manifest))
        provenance = build_info(root, manifest, package, sdk)
        provenance.update(locale=locale, locales=[locale],
                          qt_keys=len(load_qt_reference(root)["strings"]),
                          total_keys=len(manifest["language_packs"][0]["strings"]))
        for relative in ("tools/build_qt.py", "tools/qt_data.py", "tools/extract_qt_catalog.py",
                         "reference/qt-strings.json", "qt-locales/" + locale + ".json"):
            provenance["source_sha256"][relative] = sha256((root / relative).read_bytes())
        provenance["qt_source_sha256"] = read_json(root / "reference/qt-strings.json")["source_sha256"]
        atomic_write(output.with_suffix(".build-info.json"), pretty_bytes(provenance))
    print(locale + ": " + str(output) + " SHA256=" + sha256(package))
    return manifest, package, output

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument("--locale", choices=list(LOCALES))
    choice.add_argument("--all", action="store_true")
    parser.add_argument("--sdk-root", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for locale in LOCALES if args.all else [args.locale]:
        build_qt(locale, args.sdk_root, args.check)

if __name__ == "__main__":
    main()
