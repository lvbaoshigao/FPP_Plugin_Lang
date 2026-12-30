import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';

import 'package:crypto/crypto.dart';
import 'package:ffmpegpp_gui/plugins/plugin_language_pack.dart';
import 'package:ffmpegpp_gui/plugins/plugin_manifest.dart';
import 'package:ffmpegpp_gui/plugins/plugin_storage.dart';
import 'package:flutter_test/flutter_test.dart';

const packageName = 'multilingual-1.1.0-preview.2.fppplugin';
const expectedPackageSha256 =
    '0717ea514e5019ffb789255b2cbef07d59d62f0a45a081cd8d6d8ad4c231233b';
const hostVersion = '6.0.0-beta3';

class HostFixture {
  HostFixture._(
    this.bytes,
    this.contents,
    this.manifest,
    this.packs,
    this.reference,
  );

  factory HostFixture.load() {
    const root = String.fromEnvironment('FPP_PLUGIN_ROOT');
    if (root.isEmpty) {
      throw StateError(
        'Pass --dart-define=FPP_PLUGIN_ROOT=<plugin directory>.',
      );
    }
    final bytes = File('$root/dist/$packageName').readAsBytesSync();
    expect(sha256.convert(bytes).toString(), expectedPackageSha256);
    // Decode the delivered ZIP with the host's strict ZIP/CRC/path validator.
    final contents = decodePluginPackage(bytes);
    final manifest = PluginManifest.fromJson(contents.manifest);
    final packs = manifest.languagePacks
        .map(PluginLanguagePack.fromJson)
        .toList();
    expect(packs.map((p) => p.locale), ['zh-Hant', 'ja', 'de', 'fr', 'ko']);
    for (final pack in packs) {
      final source = jsonDecode(
        File('$root/locales/${pack.locale}.json').readAsStringSync(),
      );
      expect(
        pack.strings,
        source,
        reason:
            'ZIP translations must be the maintained source: ${pack.locale}',
      );
    }
    final reference = Map<String, dynamic>.from(
      jsonDecode(
        File('$root/reference/language-strings.json').readAsStringSync(),
      ) as Map,
    );
    // Visible in expanded Flutter output so the tested artifact is identifiable.
    print(
      'ACTUAL_PACKAGE $packageName SHA256=$expectedPackageSha256 bytes=' +
          bytes.length.toString(),
    );
    return HostFixture._(bytes, contents, manifest, packs, reference);
  }

  final Uint8List bytes;
  final PluginPackageContents contents;
  final PluginManifest manifest;
  final List<PluginLanguagePack> packs;
  PluginLanguagePack get pack => packs.first;
  final Map<String, dynamic> reference;
}
