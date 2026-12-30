"""Complete Qt UI packs using the standard language envelope and size limits."""
import copy
import re

from plugin_data import (ROOT, LOCALES, MANIFEST_BUDGET, STRINGS_BUDGET, assemble,
                         compact, package_manifest_bytes, pretty_bytes, read_json, _text)
from extract_qt_catalog import key_for

QT_CAPABILITY = "qt_ui_strings.v1"
METADATA = {
    "zh": ("Qt 完整界面", "Qt 重构版完整界面翻译；需要支持 qt_ui_strings.v1 的新版 Qt 客户端。"),
    "en": ("Complete Qt UI", "Complete Qt UI translation. Requires a Qt client supporting qt_ui_strings.v1."),
    "zh-Hant": ("Qt 完整介面", "Qt 重構版完整介面翻譯；需要支援 qt_ui_strings.v1 的新版 Qt 用戶端。"),
    "ja": ("Qt 全画面翻訳", "Qt 再実装版の画面翻訳。qt_ui_strings.v1 に対応する新しい Qt クライアントが必要です。"),
    "de": ("Vollständige Qt-Oberfläche", "Vollständige Übersetzung der Qt-Oberfläche. Erfordert einen Qt-Client mit Unterstützung für qt_ui_strings.v1."),
    "fr": ("Interface Qt complète", "Traduction complète de l’interface Qt. Nécessite un client Qt prenant en charge qt_ui_strings.v1."),
    "ko": ("Qt 전체 인터페이스", "Qt 재작성 버전의 인터페이스 번역입니다. qt_ui_strings.v1을 지원하는 새 Qt 클라이언트가 필요합니다."),
}

def load_qt_reference(root=ROOT):
    reference = read_json(root / "reference/qt-strings.json")
    for key, entry in reference["strings"].items():
        if key != key_for(entry["zh"]):
            raise ValueError("Qt UI key does not match canonical source: " + key)
    return reference

def validate_qt_strings(strings, reference):
    entries = reference["strings"]
    if not isinstance(strings, dict) or set(strings) != set(entries):
        raise ValueError("Qt translation keys differ from the complete UI catalog")
    for key, value in strings.items():
        _text(value, "Qt strings." + key, 8192)
        if sorted(re.findall(r"%L?[1-9][0-9]?", value)) != entries[key]["placeholders"]:
            raise ValueError("Qt placeholders differ: " + key)
        if value.count("\n") != entries[key]["zh"].count("\n"):
            raise ValueError("Qt line breaks differ: " + key)
        # These braces document literal iteration syntax, rather than UI interpolation.
        if sorted(re.findall(r"\{[^{}]+\}", value)) != sorted(re.findall(r"\{[^{}]+\}", entries[key]["zh"])):
            raise ValueError("Qt documented variable syntax differs: " + key)

def assemble_qt(locale, root=ROOT):
    if locale not in LOCALES:
        raise ValueError("Unsupported locale")
    base = assemble(root)
    reference = load_qt_reference(root)
    strings = read_json(root / "qt-locales" / (locale + ".json"))
    validate_qt_strings(strings, reference)
    manifest = copy.deepcopy(base)
    manifest["id"] += ".qt." + locale.lower()
    manifest["languages"] = [locale]
    manifest["required_capabilities"].append(QT_CAPABILITY)
    basic = manifest["Basic_info"]
    name = LOCALES[locale][0]
    basic["Name"] = METADATA["zh"][0] + " · " + name
    basic["Summary"] = METADATA["zh"][1]
    for tag, metadata in basic["localizations"].items():
        metadata["Name"] = METADATA[tag][0] + " · " + name
        metadata["Summary"] = METADATA[tag][1]
    pack = next(pack for pack in manifest["language_packs"] if pack["locale"] == locale)
    pack["name"] = name + " · Qt"
    # This package requires the new Qt host, whose complete catalog uses hashed
    # keys. Keep legacy Flutter/Kotlin keys in the universal package; duplicating
    # them here would exhaust the unchanged per-language size budget.
    pack["strings"] = strings
    manifest["language_packs"] = [pack]
    if len(compact(pack["strings"]).encode("utf-8")) > STRINGS_BUDGET:
        raise ValueError("Complete Qt strings exceed the standard 192 KiB budget")
    if max(len(package_manifest_bytes(manifest)), len(pretty_bytes(manifest))) > MANIFEST_BUDGET:
        raise ValueError("Complete Qt manifest exceeds the standard 256 KiB budget")
    return manifest
