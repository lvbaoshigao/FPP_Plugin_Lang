import 'package:ffmpegpp_gui/app.dart';
import 'package:ffmpegpp_gui/models/models.dart';
import 'package:ffmpegpp_gui/pages/settings_page.dart';
import 'package:ffmpegpp_gui/platform/app_platform.dart';
import 'package:ffmpegpp_gui/plugins/plugin_language_pack.dart';
import 'package:ffmpegpp_gui/providers/app_state.dart';
import 'package:ffmpegpp_gui/theme/app_strings.dart';
import 'package:ffmpegpp_gui/theme/app_theme.dart';
import 'package:ffmpegpp_gui/widgets/option_menu_bar.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';
import 'package:provider/provider.dart';

import 'host_fixture.dart';

// Match the host's existing settings test seam: persist nothing to user config.
// Locale resolution and the entire SettingsPage/menus remain the real host code.
class SettingsState extends AppState {
  @override
  Future<void> updateConfig(AppConfig Function(AppConfig) transform) async {
    transform(config);
    notifyListeners();
  }
}

void main() {
  late HostFixture fixture;
  final registry = PluginLanguageRegistry.instance;
  setUpAll(() => fixture = HostFixture.load());
  tearDown(() {
    debugIsMobilePlatformOverride = null;
    registry.replace([]);
  });

  Future<void> select(WidgetTester tester, String menu, String label) async {
    final trigger = find.byKey(ValueKey(menu));
    await tester.ensureVisible(trigger);
    await tester.tap(trigger);
    await tester.pumpAndSettle();
    // The menu can retain non-interactive morph labels; use its public choice key.
    final item = tester
        .widget<OptionMenuBar<String>>(trigger)
        .items
        .where((item) => item.label == label)
        .single;
    final choice = find
        .byKey(ValueKey('app-menu-choice-${item.value}'))
        .hitTestable();
    expect(choice, findsOneWidget);
    await tester.tap(choice);
    await tester.pumpAndSettle();
  }

  testWidgets(
    'desktop settings select actual pack and keep independent plugin locale',
    (tester) async {
      debugIsMobilePlatformOverride = false;
      registry.replace(fixture.packs);
      final state = SettingsState();
      state.config
        ..language = 'en'
        ..themePreset = AppThemePreset.miuix
        ..disableAnimations = true;
      addTearDown(state.dispose);
      await tester.pumpWidget(
        ChangeNotifierProvider<AppState>.value(
          value: state,
          child: const FfmpegppApp(),
        ),
      );
      await tester.pumpAndSettle();
      // Mount the real settings page under the actual application's locale watcher.
      // The native application startup/backend remains outside this widget test.
      tester
          .state<NavigatorState>(find.byType(Navigator).first)
          .push<void>(
            MaterialPageRoute(
              builder: (_) => const Scaffold(body: SettingsPage()),
            ),
          );
      await tester.pumpAndSettle();
      await tester.enterText(find.byType(TextField).first, 'language');
      await tester.pumpAndSettle();
      final appMenu = find.byKey(const ValueKey('settings_language_menu'));
      final pluginMenu = find.byKey(
        const ValueKey('settings_plugin_language_menu'),
      );
      for (final pack in fixture.packs) {
        expect(
          tester
              .widget<OptionMenuBar<String>>(appMenu)
              .items
              .where((item) => item.value == pack.locale)
              .single
              .label,
          pack.name,
        );
      }
      expect(
        tester
            .widget<OptionMenuBar<String>>(appMenu)
            .items
            .where((item) => item.value == 'zh-Hant')
            .single
            .label,
        '繁體中文',
      );
      await select(tester, 'settings_language_menu', '繁體中文');
      expect(state.config.language, 'zh-Hant');
      expect(state.appLocale, 'zh-Hant');
      expect(state.pluginLocale, 'zh-Hant');
      expect(AppStrings.of(state.config.language).navProjects, '專案');
      expect(
        tester.widget<OptionMenuBar<String>>(appMenu).semanticLabel,
        '介面語言',
      );
      expect(
        tester.widget<OptionMenuBar<String>>(pluginMenu).semanticLabel,
        '外掛語言',
      );
      await select(tester, 'settings_plugin_language_menu', '繁體中文');
      expect(state.config.pluginLanguage, 'zh-Hant');
      await select(tester, 'settings_language_menu', 'English');
      expect(state.config.language, 'en');
      expect(state.pluginLocale, 'zh-Hant');
      expect(fixture.manifest.displayName(state.pluginLocale), '多語言包');
      await select(
        tester,
        'settings_plugin_language_menu',
        'Follow app language',
      );
      expect(state.config.pluginLanguage, isEmpty);
      expect(state.pluginLocale, 'en');
      expect(
        fixture.manifest.displayName(state.pluginLocale),
        'Multilingual Language Pack',
      );
      await select(tester, 'settings_language_menu', '繁體中文');
      final saved = AppConfig.fromJson(state.config.toJson());
      expect(saved.language, 'zh-Hant');
      expect(saved.pluginLanguage, isEmpty);
      registry.replace([]);
      state.notifyListeners();
      await tester.pumpAndSettle();
      expect(state.config.language, 'zh-Hant');
      expect(state.appLocale, 'zh');
      expect(state.pluginLocale, 'zh');
      expect(AppStrings.of(state.config.language).settingsTitle, '设置');
      expect(tester.widget<OptionMenuBar<String>>(appMenu).value, 'zh');
      expect(
        tester
            .widget<OptionMenuBar<String>>(appMenu)
            .items
            .any((item) => item.value == 'zh-Hant'),
        isFalse,
      );
      expect(tester.takeException(), isNull);
      await tester.pumpWidget(const SizedBox.shrink());
    },
  );

  testWidgets(
    'mobile language page renders actual pack at 2x text and selects English',
    (tester) async {
      debugIsMobilePlatformOverride = true;
      tester.view.physicalSize = const Size(360, 760);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);
      registry.replace(fixture.packs);
      final state = SettingsState();
      state.config
        ..language = 'zh-Hant'
        ..themePreset = AppThemePreset.miuix
        ..disableAnimations = true;
      addTearDown(state.dispose);
      await tester.pumpWidget(
        ChangeNotifierProvider<AppState>.value(
          value: state,
          child: MaterialApp(
            theme: AppTheme.light(themePreset: AppThemePreset.miuix),
            builder: (context, child) => MediaQuery(
              data: MediaQuery.of(context)
                  .copyWith(textScaler: const TextScaler.linear(2)),
              child: child!,
            ),
            home: const Scaffold(body: SettingsPage()),
          ),
        ),
      );
      final options = find.byKey(
        const ValueKey('settings_language_pack_options'),
      );
      await tester.ensureVisible(options);
      await tester.tap(options);
      await tester.pumpAndSettle();
      final appMenu = find.byKey(const ValueKey('settings_language_menu'));
      expect(tester.widget<OptionMenuBar<String>>(appMenu).value, 'zh-Hant');
      expect(
        tester
            .widget<OptionMenuBar<String>>(appMenu)
            .items
            .where((item) => item.value == 'zh-Hant')
            .single
            .label,
        '繁體中文',
      );
      expect(
        find.byKey(const ValueKey('settings_plugin_language_menu')),
        findsOneWidget,
      );
      expect(tester.takeException(), isNull);
      for (final pack in fixture.packs) {
        await select(tester, 'settings_language_menu', pack.name);
        expect(state.config.language, pack.locale);
        expect(state.appLocale, pack.locale);
        expect(
          AppStrings.of(pack.locale).settingsTitle,
          pack.strings['settingsTitle'],
        );
        expect(tester.takeException(), isNull);
      }
      await select(tester, 'settings_language_menu', 'English');
      expect(state.config.language, 'en');
      expect(state.appLocale, 'en');
      expect(tester.takeException(), isNull);
      await tester.pumpWidget(const SizedBox.shrink());
    },
  );
}
