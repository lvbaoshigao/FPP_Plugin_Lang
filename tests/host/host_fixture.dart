import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';

import 'package:crypto/crypto.dart';
import 'package:ffmpegpp_gui/plugins/plugin_language_pack.dart';
import 'package:ffmpegpp_gui/plugins/plugin_manifest.dart';
import 'package:ffmpegpp_gui/plugins/plugin_storage.dart';
import 'package:flutter_test/flutter_test.dart';

const packageName = 'traditional-chinese-1.0.0-preview.1.fppplugin';
const expectedPackageSha256 =
    '9a8b2b4d50f20db217c0e0b0162fa13349f49887bd5a5d377e096ad58a511075';
const hostVersion = '6.0.0-beta3+2';

class HostFixture {
  HostFixture._(
    this.bytes,
    this.contents,
    this.manifest,
    this.pack,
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
    final pack = PluginLanguagePack.fromJson(manifest.languagePacks.single);
    final source = jsonDecode(
      File('$root/locales/zh-Hant.json').readAsStringSync(),
    );
    expect(
      pack.strings,
      source,
      reason: 'ZIP translations must be the maintained source',
    );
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
    return HostFixture._(bytes, contents, manifest, pack, reference);
  }

  final Uint8List bytes;
  final PluginPackageContents contents;
  final PluginManifest manifest;
  final PluginLanguagePack pack;
  final Map<String, dynamic> reference;
}
