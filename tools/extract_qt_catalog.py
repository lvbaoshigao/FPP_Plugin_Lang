#!/usr/bin/env python3
"""Extract the Qt client's explicit UI vocabulary, never user or media data."""
import argparse
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
LITERAL = r'"((?:[^"\\]|\\.)*)"'
PAIR = re.compile(r'\{\s*(?:QStringLiteral\()?'+LITERAL+
                  r'\)?\s*,\s*(?:QStringLiteral\()?'+LITERAL+r'\)?\s*\}')

def decode(value):
    return json.loads('"' + value.replace("\\'", "'") + '"')

def key_for(source):
    return "qt" + hashlib.sha256(source.encode("utf-8")).hexdigest()[:16]

def extract(qt):
    vocabulary = {}
    fingerprints = {}
    def read(relative):
        source = qt / relative
        data = source.read_bytes()
        fingerprints[relative] = hashlib.sha256(data).hexdigest()
        return data.decode("utf-8")
    def insert(text, relative, overwrite=True):
        for match in PAIR.finditer(text):
            zh, en = map(decode, match.groups())
            if overwrite or zh not in vocabulary:
                vocabulary[zh] = {"zh": zh, "en": en, "source": relative}
    general = "qt_app/app/general_settings.cpp"
    source = read(general)
    section = source[source.index("constexpr auto dictionary"):source.index("const QHash<QString, QString>& translations()")]
    insert(section, general)
    library = "qt_app/widgets/library/library_panel.cpp"
    source = read(library)
    section = source[source.index("QString builtInNodeEnglishLabel"):source.index("NodeLibraryPanel::NodeLibraryPanel")]
    english = dict((decode(a), decode(b)) for a,b in PAIR.findall(section))
    model = "qt_app/model/model.cpp"
    source = read(model)
    section = source[source.index("const std::pair<T,const char*> types[]"):source.index("for(auto [t,label]:types)")]
    for identity, raw in re.findall(r'\{T::([A-Za-z0-9_]+),'+LITERAL+r'\}', section):
        zh = decode(raw)
        if zh not in vocabulary:
            vocabulary[zh] = {"zh": zh, "en": english[identity], "source": model}
    shell = "qt_app/app/workbench_pages.cpp"
    source = read(shell)
    section = source[source.index("const QHash<QString, QString>& shellTranslations()"):source.index("QStringList recentGraphPaths()")]
    insert(section, shell)
    extra = "qt_app/app/language_extra.inc"
    if (qt / extra).is_file():
        insert(read(extra), extra)
    strings = {key_for(zh): value for zh, value in sorted(vocabulary.items())}
    if len(strings) != len(vocabulary):
        raise ValueError("UI key collision")
    for key, value in strings.items():
        value["placeholders"] = sorted(re.findall(r"%L?[1-9][0-9]?", value["zh"]))
        if sorted(re.findall(r"%L?[1-9][0-9]?", value["en"])) != value["placeholders"]:
            raise ValueError("Qt source placeholder mismatch: "+key)
    return {"schema_version": 1, "key_algorithm": "qt + first 16 lowercase hex digits of SHA-256(canonical Chinese UTF-8)",
            "source_sha256": fingerprints, "strings": strings}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--qt-root", type=Path, default=ROOT.parent / "FFmpeg_plus_plus-qt-ui-port")
    parser.add_argument("--output", type=Path, default=ROOT / "reference/qt-strings.json")
    parser.add_argument("--check", action="store_true", help="Check the committed snapshot without rewriting it")
    parser.add_argument("--runtime-catalog", type=Path, help="Compare a compiled language-pack test's --dump-catalog JSON")
    args = parser.parse_args()
    result = extract(args.qt_root)
    encoded = json.dumps(result, ensure_ascii=False, indent=2)+"\n"
    if args.check:
        if args.output.read_text(encoding="utf-8") != encoded:
            parser.error("Qt UI snapshot is stale")
    else:
        args.output.write_text(encoded, encoding="utf-8")
    if args.runtime_catalog:
        runtime = json.loads(args.runtime_catalog.read_text(encoding="utf-8"))
        expected = {key: {"zh": entry["zh"], "en": entry["en"]} for key, entry in result["strings"].items()}
        if runtime != expected:
            parser.error("Compiled Qt runtime catalog differs from the source snapshot")
    print("Qt UI vocabulary:", len(result["strings"]))

if __name__ == "__main__":
    main()
