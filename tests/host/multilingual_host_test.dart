import 'dart:io';

import 'package:ffmpegpp_gui/plugins/plugin_language_pack.dart';
import 'package:ffmpegpp_gui/plugins/plugin_manager.dart';
import 'package:ffmpegpp_gui/plugins/plugin_manifest.dart';
import 'package:ffmpegpp_gui/plugins/plugin_node_catalog.dart';
import 'package:ffmpegpp_gui/providers/app_state.dart';
import 'package:ffmpegpp_gui/services/multi_window.dart';
import 'package:ffmpegpp_gui/theme/app_locale.dart';
import 'package:ffmpegpp_gui/theme/app_strings.dart';
import 'package:flutter/widgets.dart';
import 'package:flutter_test/flutter_test.dart';

import 'app_strings_getters.dart';
import 'host_fixture.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  late HostFixture fixture;
  final registry = PluginLanguageRegistry.instance;
  setUpAll(() => fixture = HostFixture.load());
  tearDown(() => registry.replace([]));

  test('actual ZIP passes host manifest and language declarations', () {
    final manifest = fixture.manifest;
    expect(fixture.contents.files.keys, ['manifest.json']);
    expect(fixture.contents.compressedSize, fixture.bytes.length);
    expect(fixture.contents.expandedSize, lessThan(256 * 1024));
    expect(manifest.id, 'io.github.lvbaoshigao.fpp.language-zh-hant');
    expect(manifest.version, '1.1.0-preview.1');
    expect(manifest.isPreview, isTrue);
    expect(manifest.appVersion, '=6.0.0-beta3');
    expect(manifest.supportsAppVersion(hostVersion), isTrue);
    // AppState creates its manager with this version; SemVer ignores build metadata.
    expect(manifest.supportsAppVersion('6.0.0-beta3'), isTrue);
    expect(manifest.supportsAppVersion('5.9.0'), isFalse);
    expect(manifest.supportsAppVersion('6.0.0'), isFalse);
    expect(manifest.modulePath, isNull);
    expect(manifest.nodes, isEmpty);
    expect(manifest.permissions.grantKeys, isEmpty);
    expect(manifest.dependencies, isEmpty);
    expect(manifest.declaredLanguages, ['zh-Hant', 'ja', 'de', 'fr', 'ko']);
    expect(
      manifest.supportedLanguages,
      unorderedEquals(['zh-Hant', 'ja', 'de', 'fr', 'ko', 'zh', 'en']),
    );
    expect(
      manifest.requiredCapabilities,
      unorderedEquals(['plugin_languages.v1', 'language_packs.v1']),
    );
    expect(fixture.pack.locale, 'zh-Hant');
    expect(fixture.pack.name, '繁體中文');
    expect(fixture.pack.fallback, 'zh');
    expect(fixture.pack.direction, 'ltr');
    expect(fixture.pack.strings, hasLength(329));
    final copy = PluginManifest.fromJson(manifest.toJson());
    expect(copy.languagePacks, manifest.languagePacks);
    expect(copy.basicInfo.toJson(), manifest.basicInfo.toJson());
  });

  test('actual multilingual metadata uses host locale and parent fallback', () {
    final manifest = fixture.manifest;
    expect(manifest.displayName('zh'), '多语言包');
    expect(
      manifest.displaySummary('zh'),
      '为 PC 与 Android 客户端提供繁体中文、日语、德语、法语和韩语翻译。',
    );
    expect(manifest.displayName('en'), 'Multilingual Language Pack');
    expect(
      manifest.displaySummary('en'),
      'Traditional Chinese, Japanese, German, French and Korean translations for PC and Android clients.',
    );
    for (final locale in ['zh-Hant', 'ZH_hant_tw', 'zh-Hant-HK']) {
      expect(manifest.displayName(locale), '多語言包');
      expect(
        manifest.displaySummary(locale),
        '為 PC 與 Android 用戶端提供繁體中文、日文、德文、法文和韓文翻譯。',
      );
    }
    expect(manifest.displayName('en-US'), manifest.displayName('en'));
    expect(manifest.displayName('ja-JP'), '多言語パック');
    expect(manifest.displayName('de-DE'), 'Mehrsprachiges Sprachpaket');
    expect(manifest.displayName('fr-FR'), 'Pack multilingue');
    expect(manifest.displayName('ko-KR'), '다국어 언어 팩');
  });

  test(
    'all five packs resolve every public getter and parameterized method',
    () {
      registry.replace(fixture.packs);
      for (final pack in fixture.packs) {
        final regional = pack.locale == 'zh-Hant'
            ? 'zh-Hant-TW'
            : '${pack.locale}-ZZ';
        for (final locale in [pack.locale, regional]) {
          expect(registry.effectiveLocale(locale), pack.locale);
          final strings = AppStrings.of(locale);
          for (final entry in readAppStringGetters(strings).entries) {
            expect(
              entry.value,
              pack.strings[entry.key],
              reason: '$locale / ${entry.key}',
            );
          }
          for (final number in [0, 1, 27]) {
            expect(
              strings.aiModelCount(number),
              pack.strings['aiModelCount']!.replaceAll('{n}', '$number'),
            );
            expect(
              strings.aiSearchResultsCount(number),
              pack.strings['aiSearchResultsCount']!.replaceAll(
                '{n}',
                '$number',
              ),
            );
          }
          for (final query in [
            '日本語 / français / 한국어',
            '{n}/{q}',
            'line\n"quote"',
          ]) {
            expect(
              strings.aiSearchingHint(query),
              pack.strings['aiSearchingHint']!.replaceAll('{q}', query),
            );
            expect(
              strings.aiNoSearchResultsHint(query),
              pack.strings['aiNoSearchResultsHint']!.replaceAll('{q}', query),
            );
          }
        }
        expect(registry.options[pack.locale], pack.name);
        expect(registry.fallbackFor(pack.locale), pack.fallback);
      }
    },
  );

  test(
    'all 298 host getters render actual pack for canonical and regional tags',
    () {
      registry.replace([fixture.pack]);
      final getters = readAppStringGetters(AppStrings.of('zh-Hant'));
      expect(
        getters.keys.toSet(),
        (fixture.reference['getters'] as List).toSet(),
      );
      expect(getters, hasLength(298));
      expect(
        fixture.pack.strings.keys.toSet(),
        containsAll({
          ...getters.keys,
          ...(fixture.reference['methods'] as Map).keys.cast<String>(),
        }),
      );
      for (final locale in [
        'zh-Hant',
        'zh_hant',
        'ZH_hANT',
        'zh-Hant-TW',
        'zh_hant_hk',
        'zh-Hant-MO',
      ]) {
        expect(registry.effectiveLocale(locale), 'zh-Hant', reason: locale);
        expect(registry.packFor(locale), same(fixture.pack), reason: locale);
        final s = AppStrings.of(locale);
        expect(s.lang, 'zh');
        final rendered = readAppStringGetters(s);
        for (final entry in rendered.entries) {
          expect(
            entry.value,
            fixture.pack.strings[entry.key],
            reason: locale + ' / ' + entry.key,
          );
        }
      }
      expect(registry.options, {
        'zh': '简体中文',
        'en': 'English',
        'zh-Hant': '繁體中文',
      });
      expect(appWidgetLocale('zh-Hant').languageCode, 'zh');
      expect(appWidgetLocale('zh-Hant').scriptCode, 'Hant');
      expect(appTextDirection('zh-Hant'), TextDirection.ltr);
      // Region-only tags do not acquire a script that was not requested.
      expect(registry.effectiveLocale('zh-TW'), 'zh');
      expect(AppStrings.of('zh-TW').navProjects, AppStrings.zh.navProjects);
    },
  );

  test(
    'four host parameter methods preserve counts and literal query characters',
    () {
      registry.replace([fixture.pack]);
      final s = AppStrings.of('zh-Hant-TW');
      for (final n in [-1, 0, 1, 2, 27, 1000, 2147483647, 9007199254740991]) {
        expect(s.aiModelCount(n), '$n 個模型');
        expect(s.aiSearchResultsCount(n), '搜尋結果 ($n)');
      }
      for (final q in [
        '',
        '繁體中文',
        '"雙引號"',
        "'單引號'",
        r'C:\模型\test',
        '換行\n第二行',
        '😀🎞️',
        '{q}/{n}',
        r'$1 ${name}',
        'e\u0301',
        '/v1/chat/completions',
        ' 前後空白 ',
      ]) {
        expect(s.aiSearchingHint(q), '正在搜尋包含「$q」的模型\n請稍候...');
        expect(s.aiNoSearchResultsHint(q), '找不到包含「$q」的模型\n請嘗試其他關鍵字');
      }
    },
  );

  test(
    'derived missing translations use built-in zh and empty text stays empty',
    () {
      // The delivered pack is complete. Mutate an in-memory copy to test fallback only.
      final partial = PluginLanguagePack.fromJson({
        ...fixture.pack.toJson(),
        'strings': {'navProjects': fixture.pack.strings['navProjects']!},
      });
      registry.replace([partial]);
      final s = AppStrings.of('zh-Hant-HK');
      final builtin = readAppStringGetters(AppStrings.zh);
      final rendered = readAppStringGetters(s);
      for (final key in rendered.keys) {
        expect(
          rendered[key],
          key == 'navProjects' ? '專案' : builtin[key],
          reason: key,
        );
      }
      expect(s.aiModelCount(2), AppStrings.zh.aiModelCount(2));
      expect(s.aiSearchResultsCount(0), AppStrings.zh.aiSearchResultsCount(0));
      expect(
        s.aiSearchingHint('繁體{q}'),
        AppStrings.zh.aiSearchingHint('繁體{q}'),
      );
      expect(
        s.aiNoSearchResultsHint('繁體'),
        AppStrings.zh.aiNoSearchResultsHint('繁體'),
      );
      registry.replace([
        PluginLanguagePack.fromJson({
          ...partial.toJson(),
          'strings': {'settingsTitle': ''},
        }),
      ]);
      expect(AppStrings.of('zh-Hant').settingsTitle, '');
      expect(AppStrings.of('zh-Hant').navProjects, AppStrings.zh.navProjects);
    },
  );

  test('regional pack missing fields continue into the actual parent pack', () {
    registry.replace([
      fixture.pack,
      PluginLanguagePack.fromJson({
        ...fixture.pack.toJson(),
        'locale': 'zh-Hant-TW',
        'strings': {'settingsTitle': '地區測試'},
      }),
    ]);
    final s = AppStrings.of('zh-Hant-TW');
    expect(s.settingsTitle, '地區測試');
    expect(s.navProjects, '專案');
    expect(s.aiModelCount(3), '3 個模型');
    expect(registry.snapshotFor('zh-Hant-TW').map((json) => json['locale']), [
      'zh-Hant-TW',
      'zh-Hant',
    ]);
  });

  test(
    'detached state carries actual translations and clears removed snapshot',
    () {
      registry.replace([fixture.pack]);
      final state = AppState();
      addTearDown(state.dispose);
      state.config.language = 'zh-Hant-HK';
      final snapshot = state.activeLanguagePackSnapshots;
      expect(snapshot, [fixture.pack.toJson()]);
      final mirror = MirrorAppState(send: (method, [args]) async => null);
      addTearDown(mirror.dispose);
      registry.replace([]);
      mirror.hydrate({
        'config': state.config.toJson(),
        'languagePacks': snapshot,
      });
      expect(mirror.appLocale, 'zh-Hant');
      expect(AppStrings.of(mirror.config.language).navProjects, '專案');
      mirror.hydrate({'config': state.config.toJson(), 'languagePacks': []});
      expect(mirror.appLocale, 'zh');
      expect(AppStrings.of(mirror.config.language).settingsTitle, '设置');
    },
  );

  test('actual package installs, enables, restarts, disables and uninstalls without WASM', () async {
    final root = await Directory.systemTemp.createTemp('fpp-zh-hant-host-');
    addTearDown(() => root.delete(recursive: true));
    var runtimeCalls = 0;
    final runtime = CallbackPluginRuntime((
      module,
      entry,
      request,
      limits,
    ) async {
      runtimeCalls++;
      throw StateError('A pure data language package must not call WASM');
    });
    PluginManager makeManager() => PluginManager(
      root: root,
      appVersion: hostVersion,
      catalog: PluginNodeCatalog(),
      runtime: runtime,
    );
    var manager = makeManager();
    // Explicit test adapter: AppState's private initialization is not invoked here.
    // Feed actual active manager declarations to the real registry, in host order.
    void syncRegistry() {
      final active =
          manager.plugins.where((p) => manager.isActive(p.manifest.id)).toList()
            ..sort((a, b) => a.manifest.id.compareTo(b.manifest.id));
      registry.replace([
        for (final plugin in active)
          for (final json in plugin.manifest.languagePacks)
            PluginLanguagePack.fromJson(json),
      ]);
    }

    manager.addListener(syncRegistry);
    addTearDown(() {
      manager.removeListener(syncRegistry);
      manager.dispose();
    });
    await manager.initialize();
    await manager.setFeatureEnabled(true, runtimeAvailable: false);
    final inspection = await manager.inspectPackage(fixture.bytes);
    expect(inspection.hasModule, isFalse);
    expect(inspection.filePaths, ['manifest.json']);
    expect(inspection.compressedSize, fixture.bytes.length);
    final installed = await manager.installPackage(fixture.bytes);
    final id = installed.manifest.id;
    expect(installed.enabled, isFalse);
    expect(manager.isActive(id), isFalse);
    expect(registry.options.containsKey('zh-Hant'), isFalse);
    await expectLater(
      manager.setEnabled(id, true),
      throwsA(
        isA<PluginException>().having(
          (e) => e.code,
          'code',
          'preview_acknowledgement',
        ),
      ),
    );
    await manager.setEnabled(id, true, previewAcknowledged: true);
    expect(manager.isActive(id), isTrue);
    expect(registry.options['zh-Hant'], '繁體中文');
    expect(AppStrings.of('zh-Hant').navProjects, '專案');
    expect(runtimeCalls, 0);

    await manager.setEnabled(id, false);
    expect(manager.isActive(id), isFalse);
    expect(registry.options.containsKey('zh-Hant'), isFalse);
    expect(
      readAppStringGetters(AppStrings.of('zh-Hant-TW')),
      readAppStringGetters(AppStrings.zh),
    );
    await manager.setEnabled(id, true, previewAcknowledged: true);
    manager.removeListener(syncRegistry);
    manager.dispose();
    registry.replace([]);
    manager = makeManager();
    manager.addListener(syncRegistry);
    await manager.initialize();
    expect(manager.plugins.single.enabled, isTrue);
    await manager.setFeatureEnabled(true, runtimeAvailable: false);
    expect(manager.isActive(id), isTrue);
    expect(AppStrings.of('zh-Hant-HK').navProjects, '專案');
    await manager.setFeatureEnabled(false);
    expect(registry.options.containsKey('zh-Hant'), isFalse);
    expect(AppStrings.of('zh-Hant').settingsTitle, '设置');
    await manager.setFeatureEnabled(true, runtimeAvailable: false);
    expect(AppStrings.of('zh-Hant').navProjects, '專案');
    await manager.uninstall(id);
    expect(manager.plugins, isEmpty);
    expect(registry.options, {'zh': '简体中文', 'en': 'English'});
    expect(AppStrings.of('zh-Hant').settingsTitle, '设置');
    expect(AppStrings.of('en').settingsTitle, 'Settings');
    expect(runtimeCalls, 0);
  });

  test(
    'actual package is inspectable but cannot enable on an incompatible host',
    () async {
      final root = await Directory.systemTemp.createTemp(
        'fpp-zh-hant-version-',
      );
      addTearDown(() => root.delete(recursive: true));
      final manager = PluginManager(
        root: root,
        appVersion: '5.9.0',
        runtime: const UnavailablePluginRuntime(),
        catalog: PluginNodeCatalog(),
      );
      addTearDown(manager.dispose);
      // Inspection/installation validate the package; activation enforces app_version.
      expect(
        (await manager.inspectPackage(fixture.bytes)).manifest.id,
        fixture.manifest.id,
      );
      await manager.initialize();
      await manager.setFeatureEnabled(true, runtimeAvailable: false);
      final installed = await manager.installPackage(fixture.bytes);
      await expectLater(
        manager.setEnabled(
          installed.manifest.id,
          true,
          previewAcknowledged: true,
        ),
        throwsA(
          isA<PluginException>().having(
            (e) => e.code,
            'code',
            'app_incompatible',
          ),
        ),
      );
      expect(manager.isActive(installed.manifest.id), isFalse);
      expect(registry.options.containsKey('zh-Hant'), isFalse);
    },
  );
}
