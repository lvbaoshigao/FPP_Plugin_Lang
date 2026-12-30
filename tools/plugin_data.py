"""Local language-pack completeness checks; the FPP SDK owns package semantics."""
import copy
import hashlib
import io
import json
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PLUGIN_ID = "io.github.lvbaoshigao.fpp.language-zh-hant"
HOST_VERSION = "6.0.0-beta3"
LOCALES = {
    "zh-Hant": ("繁體中文", "zh"),
    "ja": ("日本語", "en"),
    "de": ("Deutsch", "en"),
    "fr": ("Français", "en"),
    "ko": ("한국어", "en"),
}
STRINGS_BUDGET = 192 * 1024
MANIFEST_BUDGET = 256 * 1024
CAPABILITIES = ["plugin_languages.v1", "language_packs.v1"]
MANIFEST_KEYS = {
    "format_version", "id", "api_version", "app_version", "Basic_info",
    "permissions", "dependencies", "languages", "required_capabilities", "language_packs",
}
METHODS = {
    "aiModelCount": ["n"], "aiSearchResultsCount": ["n"],
    "aiSearchingHint": ["q"], "aiNoSearchResultsHint": ["q"],
}


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def pretty_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8")


def package_manifest_bytes(manifest):
    return (compact(manifest) + "\n").encode("utf-8")


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key: " + key)
        result[key] = value
    return result


def _invalid_constant(value):
    raise ValueError("invalid JSON constant: " + value)


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"),
                      object_pairs_hook=_unique_object, parse_constant=_invalid_constant)


def load_reference(root=ROOT):
    path = root / "reference" / "language-strings.json"
    lock = read_json(root / "sdk.lock.json")
    if sha256(path.read_bytes()) != lock["files"]["reference/language-strings.json"]:
        raise ValueError("local SDK reference fingerprint differs from sdk.lock.json")
    reference = read_json(path)
    getters = reference.get("getters")
    if (not isinstance(getters, list) or len(getters) != 298 or
            any(not isinstance(key, str) for key in getters) or
            len(set(getters)) != 298 or reference.get("methods") != METHODS or
            set(getters) & set(METHODS)):
        raise ValueError("expected the reviewed 298 getters and four methods")
    # Preserve the official SDK snapshot; native clients expose additional keys.
    extra = read_json(root / "reference" / "client-strings.json")
    if not isinstance(extra.get("strings"), dict) or len(extra["strings"]) != 27:
        raise ValueError("expected the reviewed 27 supplemental client keys")
    keys = list(extra["strings"])
    if (len(set(keys)) != len(keys) or set(keys) & (set(getters) | set(METHODS)) or
            any(not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_]*", key) for key in keys)):
        raise ValueError("invalid supplemental client keys")
    reference["getters"] = getters + keys
    return reference


def _text(value, label, maximum):
    if not isinstance(value, str) or not value.strip() or "\0" in value:
        raise ValueError(label + " must be non-empty text without NUL")
    if len(value.encode("utf-16-le")) // 2 > maximum:
        raise ValueError(label + " exceeds UTF-16 code unit budget")


def validate_strings(strings, reference):
    if not isinstance(strings, dict):
        raise ValueError("locale source must be a key-to-string JSON object")
    expected = set(reference["getters"]) | set(reference["methods"])
    missing, unknown = expected - set(strings), set(strings) - expected
    if missing or unknown:
        raise ValueError("language key mismatch; missing=" + ",".join(sorted(missing)) +
                         "; unknown=" + ",".join(sorted(unknown)))
    for key, text in strings.items():
        _text(text, "strings." + key, 8192)
        required = set(reference["methods"].get(key, []))
        found = set(re.findall(r"\{([^{}]*)\}", text))
        remaining = re.sub(r"\{[^{}]*\}", "", text)
        if found != required or "{" in remaining or "}" in remaining:
            raise ValueError("invalid placeholders for " + key + "; required=" + ",".join(sorted(required)))
    if len(compact(strings).encode("utf-8")) > STRINGS_BUDGET:
        raise ValueError("strings exceed 192 KiB UTF-8 JSON budget")


def validate_manifest(manifest, reference):
    """Enforce this plugin's narrow data-only profile, not a general host parser."""
    if not isinstance(manifest, dict) or set(manifest) != MANIFEST_KEYS:
        raise ValueError("unexpected manifest fields; this plugin is language data only")
    for field in ("format_version", "api_version"):
        if type(manifest[field]) is not int or manifest[field] != 1:
            raise ValueError(field + " must be integer 1")
    if manifest["id"] != PLUGIN_ID or manifest["app_version"] != "=" + HOST_VERSION:
        raise ValueError("plugin ID or conservative host version differs from reviewed contract")
    if manifest["languages"] != list(LOCALES) or manifest["dependencies"] != []:
        raise ValueError("declare all five locales and no dependencies")
    capabilities = manifest["required_capabilities"]
    if not isinstance(capabilities, list) or sorted(capabilities) != sorted(CAPABILITIES):
        raise ValueError("both language capabilities are required, with no extra capabilities")
    expected_permissions = {"files": {"read": False, "write": False}, "network": []}
    permissions = manifest["permissions"]
    if permissions != expected_permissions or any(permissions["files"][key] is not False for key in ("read", "write")):
        raise ValueError("language-only plugin cannot request file or network permissions")
    basic = manifest["Basic_info"]
    if not isinstance(basic, dict) or set(basic) != {"Name", "Version", "IsPreview", "Summary", "Author", "localizations"}:
        raise ValueError("unexpected Basic_info fields")
    if type(basic["IsPreview"]) is not bool or basic["IsPreview"] is not True:
        raise ValueError("this candidate must retain IsPreview=true")
    for field, maximum in (("Name", 120), ("Summary", 4096), ("Author", 120), ("Version", 256)):
        _text(basic[field], "Basic_info." + field, maximum)
    if not re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?", basic["Version"]):
        raise ValueError("Version must be SemVer")
    localized = basic["localizations"]
    if not isinstance(localized, dict) or not {"zh", "en", *LOCALES} <= set(localized) or len(localized) > 32:
        raise ValueError("provide Chinese, English and all five locale display metadata")
    for locale, texts in localized.items():
        if not isinstance(texts, dict) or set(texts) != {"Name", "Summary"}:
            raise ValueError("localized display metadata requires Name and Summary: " + locale)
        _text(texts["Name"], "localized Name", 120)
        _text(texts["Summary"], "localized Summary", 4096)
    packs = manifest["language_packs"]
    if not isinstance(packs, list) or len(packs) != len(LOCALES):
        raise ValueError("exactly five language envelopes are required")
    for pack, (locale, (name, fallback)) in zip(packs, LOCALES.items()):
        if not isinstance(pack, dict):
            raise ValueError("unexpected language envelope")
        envelope = {key: value for key, value in pack.items() if key != "strings"}
        expected_envelope = {"kind": "ffmpegpp.language", "schema_version": 1,
                             "locale": locale, "name": name, "fallback": fallback, "direction": "ltr"}
        if envelope != expected_envelope or type(pack.get("schema_version")) is not int:
            raise ValueError("unexpected language envelope: " + locale)
        validate_strings(pack.get("strings"), reference)
    if len(package_manifest_bytes(manifest)) > MANIFEST_BUDGET or len(pretty_bytes(manifest)) > MANIFEST_BUDGET:
        raise ValueError("manifest exceeds 256 KiB UTF-8 budget including final LF")


def assemble(root=ROOT):
    reference = load_reference(root)
    template = read_json(root / "manifest.template.json")
    packs = template.get("language_packs", [])
    if (not isinstance(packs, list) or len(packs) != len(LOCALES) or
            any(not isinstance(pack, dict) or pack.get("strings") != {} for pack in packs)):
        raise ValueError("template must contain five empty packs; maintain translations only in locales/*.json")
    manifest = copy.deepcopy(template)
    ordered_keys = reference["getters"] + list(reference["methods"])
    for pack in manifest["language_packs"]:
        locale = pack.get("locale")
        if locale not in LOCALES:
            raise ValueError("unexpected template locale")
        strings = read_json(root / "locales" / (locale + ".json"))
        validate_strings(strings, reference)
        pack["strings"] = {key: strings[key] for key in ordered_keys}
    validate_manifest(manifest, reference)
    compatibility = read_json(root / "compatibility.json")
    if (compatibility.get("plugin_version") != manifest["Basic_info"]["Version"] or
            compatibility.get("app_version") != manifest["app_version"] or
            compatibility.get("locales") != manifest["languages"] or
            compatibility.get("required_capabilities") != manifest["required_capabilities"] or
            compatibility.get("keys_per_locale") != len(ordered_keys) or
            {client.get("id") for client in compatibility.get("clients", [])} !=
            {"flutter-desktop", "qt-desktop", "android-native"}):
        raise ValueError("compatibility declaration differs from manifest")
    return manifest


def check_generated_manifest(path, manifest):
    path = Path(path)
    if path.stat().st_size > MANIFEST_BUDGET:
        raise ValueError("generated manifest exceeds 256 KiB")
    read_json(path)  # Reject duplicate keys as well as stale content.
    if path.read_bytes() != pretty_bytes(manifest):
        raise ValueError("generated manifest is stale; run tools/build.py to regenerate it")


def verify_package(path, manifest):
    path = Path(path)
    if path.stat().st_size > 16 * 1024 * 1024:
        raise ValueError("package exceeds 16 MiB")
    with zipfile.ZipFile(io.BytesIO(path.read_bytes())) as archive:
        entries = archive.infolist()
        if len(entries) != 1 or entries[0].filename != "manifest.json":
            raise ValueError("data-only package must contain only root manifest.json")
        entry = entries[0]
        if entry.file_size > MANIFEST_BUDGET or entry.flag_bits & 1 or entry.is_dir():
            raise ValueError("invalid packaged manifest size or flags")
        if (entry.external_attr >> 16) != 0o100644:
            raise ValueError("packaged manifest must be a regular file with SDK permissions")
        if archive.read(entry) != package_manifest_bytes(manifest):
            raise ValueError("package manifest differs from maintained locale source and template")
    return sha256(path.read_bytes())
