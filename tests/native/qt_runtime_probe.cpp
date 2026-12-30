#include "app/extension_settings.h"
#include "app/general_settings.h"
#include <QApplication>
#include <QDir>
#include <QFile>
#include <QJsonDocument>
#include <QJsonObject>
#include <QJsonArray>
#include <QSettings>
#include <QTemporaryDir>
#include <iostream>
#include <stdexcept>

namespace {
void require(bool ok, const char* reason) { if (!ok) throw std::runtime_error(reason); }
}

// This calls the actual Qt package installation and localization APIs.
int main(int argc, char** argv) {
    QApplication app(argc, argv);
    QCoreApplication::setOrganizationName("FPP-Language-Verification");
    QCoreApplication::setApplicationName("Five-Language-Package");
    try {
        using namespace ffmpegpp::app;
        using namespace ffmpegpp::app::extensions;
        require(argc == 2, "Expected plugin package path");
        QTemporaryDir isolated;
        require(isolated.isValid(), "Cannot create isolated settings directory");
        QSettings::setDefaultFormat(QSettings::IniFormat);
        QSettings::setPath(QSettings::IniFormat, QSettings::UserScope, isolated.path());
        const auto root = isolated.filePath("plugins");
        require(QDir().mkpath(root), "Cannot create plugin installation directory");
        QSettings().setValue("plugins/root", root);
        initializeGeneralSettings(nullptr);
        QFile package(QString::fromLocal8Bit(argv[1]));
        require(package.open(QIODevice::ReadOnly), "Cannot read actual package");
        const auto bytes = package.readAll();
        const auto inspected = inspectPluginPackage(bytes);
        const auto id = installPluginPackage(root, bytes);
        require(installedPlugins(root).size() == 1 && !installedPlugins(root).first().enabled, "Installation should start disabled");
        setPluginEnabled(root, id, true);
        require(setPluginsEnabledPreference(true), "Cannot enable plugin system");
        const std::pair<const char*, const char*> mappings[]{
#include "app/language_keys.inc"
        };
        int assertions = 0;
        for (const auto& entry : inspected.manifest.value("language_packs").toArray()) {
            const auto pack = entry.toObject();
            const auto locale = pack.value("locale").toString();
            require(applyApplicationLanguage("plugin:" + id + "/" + locale), "Cannot select installed locale");
            const auto strings = pack.value("strings").toObject();
            for (const auto& [label, key] : mappings) {
                const auto actual = localize(QString::fromUtf8(label));
                const auto expected = strings.value(QString::fromLatin1(key)).toString();
                if (actual != expected) {
                    std::cerr << qPrintable(locale) << '.' << key << " expected=" << qPrintable(expected)
                              << " actual=" << qPrintable(actual) << '\n';
                    throw std::runtime_error("Qt runtime translation differs from delivered package");
                }
                ++assertions;
            }
            require(effectivePluginLanguage() == locale, "Incorrect effective plugin locale");
        }
        setPluginEnabled(root, id, false);
        reloadPluginLanguages();
        require(!applyApplicationLanguage("plugin:" + id + "/ja"), "Disabled pack remains selectable");
        require(localize(QStringLiteral("插件")) != QStringLiteral("플러그인"), "Disabled Korean translation remains active");
        setPluginEnabled(root, id, true);
        reloadPluginLanguages();
        require(applyApplicationLanguage("plugin:" + id + "/ja"), "Cannot reselect reenabled package");
        require(localize(QStringLiteral("插件")) == QStringLiteral("プラグイン"), "Japanese translation not restored");
        removePlugin(root, id);
        reloadPluginLanguages();
        require(installedPlugins(root).isEmpty(), "Uninstall left installed package");
        require(!applyApplicationLanguage("plugin:" + id + "/ja"), "Removed pack remains selectable");
        std::cout << "QT_RUNTIME_PASS locales=5 mapped_label_checks=" << assertions
                  << " install_enable_select_disable_reenable_remove=pass\n";
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
