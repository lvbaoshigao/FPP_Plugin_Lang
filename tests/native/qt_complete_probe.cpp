#include "app/extension_settings.h"
#include "app/general_settings.h"
#include "app/runtime_settings.h"
#include "property_panel.h"

#include <QAction>
#include <QApplication>
#include <QComboBox>
#include <QCryptographicHash>
#include <QDialogButtonBox>
#include <QDir>
#include <QEvent>
#include <QFile>
#include <QJsonArray>
#include <QJsonObject>
#include <QLabel>
#include <QLineEdit>
#include <QPushButton>
#include <QScrollArea>
#include <QSet>
#include <QSettings>
#include <QTabWidget>
#include <QTemporaryDir>
#include <QVBoxLayout>
#include <QWidget>
#include <iostream>
#include <atomic>
#include <stdexcept>
#include <thread>
#include <vector>

namespace {
void require(bool condition, const QString& message) {
    if (!condition) throw std::runtime_error(message.toStdString());
}

QString stableKey(const QString& source) {
    return QStringLiteral("qt") + QString::fromLatin1(
        QCryptographicHash::hash(source.toUtf8(), QCryptographicHash::Sha256).toHex().left(16));
}

struct InstalledLocale {
    QString id;
    QString locale;
    QString selection;
    QJsonObject strings;
};

QString expected(const InstalledLocale& pack, const QString& source) {
    const auto key = stableKey(source);
    require(pack.strings.contains(key) && pack.strings.value(key).isString(),
            pack.locale + " lacks a string for " + source + " (" + key + ')');
    const auto result = pack.strings.value(key).toString();
    require(!result.trimmed().isEmpty(), pack.locale + " contains an empty translation: " + key);
    return result;
}

void equal(const QString& actual, const QString& wanted, const QString& context) {
    if (actual == wanted) return;
    std::cerr << qPrintable(context) << "\nexpected: " << qPrintable(wanted)
              << "\nactual:   " << qPrintable(actual) << '\n';
    throw std::runtime_error("Qt complete language-pack assertion failed");
}

// These slots are replaced before any user arguments, so arguments containing
// %1, %2, markup, or other known UI words cannot become templates themselves.
QString expectedTemplate(const QString& text, const QStringList& arguments) {
    auto result = text;
    for (qsizetype i = 0; i < arguments.size(); ++i)
        result.replace('%' + QString::number(i + 1), QString(QChar(static_cast<char16_t>(0xe100 + i))));
    for (qsizetype i = 0; i < arguments.size(); ++i)
        result.replace(QString(QChar(static_cast<char16_t>(0xe100 + i))), arguments.at(i));
    return result;
}

QString withoutMnemonic(QString text) {
    // Qt styles may add button mnemonics independently of the language pack.
    return text.remove('&');
}

void deliverLanguageEvents() {
    // LanguageChange can invalidate nested height-for-width layouts, posting
    // further LayoutRequests. Let those requests settle before reading geometry.
    for (int pass = 0; pass < 3; ++pass) {
        QCoreApplication::sendPostedEvents(nullptr, QEvent::LanguageChange);
        QCoreApplication::sendPostedEvents(nullptr, QEvent::LayoutRequest);
        QCoreApplication::processEvents();
    }
}
} // namespace

// Link against the actual Qt host. Arguments are the five delivered, complete
// per-language .fppplugin archives, in any order. No source JSON is substituted.
int main(int argc, char** argv) {
    QApplication app(argc, argv);
    QCoreApplication::setOrganizationName("FPP-Language-Verification");
    QCoreApplication::setApplicationName("Complete-Qt-Language-Packages");
    try {
        using namespace ffmpegpp::app;
        using namespace ffmpegpp::app::extensions;
        require(argc == 6, "Expected five complete Qt .fppplugin package paths");
        QTemporaryDir isolated;
        require(isolated.isValid(), "Cannot create isolated settings directory");
        QSettings::setDefaultFormat(QSettings::IniFormat);
        QSettings::setPath(QSettings::IniFormat, QSettings::UserScope, isolated.path());
        const auto pluginRoot = isolated.filePath("plugins");
        require(QDir().mkpath(pluginRoot), "Cannot create plugin installation directory");
        QSettings().setValue("plugins/root", pluginRoot);
        initializeGeneralSettings(nullptr);

        const auto catalog = languagePackCatalog();
        require(catalog.size() > 1700, "Host catalog does not contain the complete Qt UI vocabulary");
        QSet<QString> catalogKeys;
        for (auto entry = catalog.cbegin(); entry != catalog.cend(); ++entry) {
            const auto key = stableKey(entry.key());
            equal(languagePackKey(entry.key()), key, "Canonical Qt source hash");
            require(!catalogKeys.contains(key), "Duplicate canonical Qt source hash: " + key);
            catalogKeys.insert(key);
        }

        std::vector<InstalledLocale> packs;
        QSet<QString> ids;
        QSet<QString> locales;
        for (int index = 1; index < argc; ++index) {
            QFile archive(QString::fromLocal8Bit(argv[index]));
            require(archive.open(QIODevice::ReadOnly), "Cannot read actual package: " + archive.fileName());
            const auto bytes = archive.readAll();
            const auto inspected = inspectPluginPackage(bytes);
            const auto declarations = inspected.manifest.value("language_packs").toArray();
            require(declarations.size() == 1, "Expected one complete locale per Qt package");
            const auto declaration = declarations.first().toObject();
            const auto locale = declaration.value("locale").toString();
            const auto localeTag = QString(locale).replace('_', '-').toLower();
            require(!locales.contains(localeTag), "Duplicate delivered locale: " + locale);
            locales.insert(localeTag);
            const auto id = installPluginPackage(pluginRoot, bytes);
            require(!ids.contains(id), "Complete Qt packages must have distinct plugin IDs");
            ids.insert(id);
            bool startsDisabled = false;
            for (const auto& installed : installedPlugins(pluginRoot))
                if (installed.id == id) startsDisabled = !installed.enabled;
            require(startsDisabled, "Installation did not start disabled: " + id);
            const auto strings = declaration.value("strings").toObject();
            require(strings.size() == catalogKeys.size(),
                    locale + " package size differs from the actual host catalog");
            for (const auto& key : catalogKeys)
                require(strings.contains(key), locale + " lacks a complete Qt hash: " + key);
            packs.push_back({id, locale, "plugin:" + id + '/' + localeTag, strings});
            setPluginEnabled(pluginRoot, id, true);
        }
        require(locales == QSet<QString>{"zh-hant", "ja", "de", "fr", "ko"},
                "Unexpected delivered locale set");
        require(installedPlugins(pluginRoot).size() == 5, "Not all five packages were installed");
        require(setPluginsEnabledPreference(true), "Cannot enable the plugin system");
        for (const auto& installed : installedPlugins(pluginRoot))
            require(installed.enabled, "A complete language package was not enabled");

        // Construct once while Chinese is active. All subsequent assertions use
        // this same live tree, including a second pass through the packs in reverse.
        QWidget window;
        window.setObjectName(QStringLiteral("complete_language_probe"));
        window.setWindowTitle(QStringLiteral("节点编辑器"));
        auto* layout = new QVBoxLayout(&window);
        // Match the settings page's scroll container so its full vertical form
        // is never compressed by the unrelated property/translation fixtures.
        QScrollArea runtimeScroll;
        runtimeScroll.setFixedSize(510, 720);
        runtimeScroll.setWidgetResizable(true);
        auto* runtime = createRuntimeSettingsPanel(nullptr, &runtimeScroll);
        runtime->setFixedWidth(470);
        runtimeScroll.setWidget(runtime);
        const auto invalidDirectory = isolated.filePath(QStringLiteral("路径 %1 插件.bin"));
        QFile occupiedDirectory(invalidDirectory);
        require(occupiedDirectory.open(QIODevice::WriteOnly), "Cannot create directory-validation fixture");
        occupiedDirectory.write("fixture");
        occupiedDirectory.close();
        auto* outputDirectory = runtime->findChild<QLineEdit*>("settings_default_output_dir");
        require(outputDirectory, "Runtime output directory is missing");
        outputDirectory->setText(invalidDirectory);
        runtime->findChild<QPushButton*>("settings_runtime_save")->click();
        ffmpegpp::model::PipelineGraph graph({ffmpegpp::model::PipelineNode("output", ffmpegpp::model::PipelineStepType::output)});
        graph.nodes.front().params["node_name"] = "User %1 output";
        const auto originalGraph = graph.toJson();
        auto* properties = new ffmpegpp::widgets::PropertyPanel(&window);
        properties->setGraph(&graph);
        properties->setSelectedNodeIds({"output"});
        layout->addWidget(properties);
        auto* label = new QLabel(QStringLiteral("插件"), &window);
        label->setAccessibleName(QStringLiteral("设置"));
        layout->addWidget(label);
        const auto templateSource = QStringLiteral("%1 同时分配给了「%2」和「%3」。");
        const auto userPath = QStringLiteral("C:/用户/插件/设置 %1 & <source>.mp4");
        const QStringList templateArguments{userPath, QStringLiteral("保存"), QStringLiteral("Model %2 <draft>")};
        auto* formatted = new QLabel(&window);
        setLocalizedText(formatted, templateSource, templateArguments);
        layout->addWidget(formatted);
        auto* pathLabel = new QLabel(userPath, &window);
        pathLabel->setTextFormat(Qt::PlainText);
        pathLabel->setProperty(general_settings::translationDataProperty, true);
        layout->addWidget(pathLabel);
        auto* pathInput = new QLineEdit(userPath, &window);
        pathInput->setPlaceholderText(QStringLiteral("请输入"));
        pathInput->setAccessibleName(QStringLiteral("输出文件"));
        pathInput->setCursorPosition(7);
        layout->addWidget(pathInput);

        const QStringList optionSources{QStringLiteral("插件"), QStringLiteral("节点编辑器"), QStringLiteral("队列任务")};
        auto* options = new QComboBox(&window);
        options->setProperty(general_settings::translationItemsProperty, true);
        for (qsizetype index = 0; index < optionSources.size(); ++index)
            options->addItem(optionSources.at(index), QStringLiteral("route-%1").arg(index));
        options->setCurrentIndex(1);
        layout->addWidget(options);
        auto* dataOptions = new QComboBox(&window);
        dataOptions->setProperty(general_settings::translationItemsProperty, true);
        dataOptions->setProperty(general_settings::translationDataProperty, true);
        dataOptions->addItems({QStringLiteral("插件"), userPath});
        dataOptions->setCurrentIndex(1);
        layout->addWidget(dataOptions);
        auto* editable = new QComboBox(&window);
        editable->setEditable(true);
        editable->setProperty(general_settings::translationItemsProperty, true);
        editable->addItem(QStringLiteral("插件"));
        editable->setEditText(userPath);
        layout->addWidget(editable);

        auto* tabs = new QTabWidget(&window);
        const QStringList tabSources{QStringLiteral("通用"), QStringLiteral("高级")};
        for (const auto& source : tabSources) {
            const auto index = tabs->addTab(new QWidget(tabs), source);
            tabs->setTabToolTip(index, QStringLiteral("设置"));
        }
        tabs->setCurrentIndex(1);
        layout->addWidget(tabs);
        auto* buttons = new QDialogButtonBox(
            QDialogButtonBox::Save | QDialogButtonBox::Cancel | QDialogButtonBox::Apply, &window);
        layout->addWidget(buttons);
        auto* saveAction = new QAction(QStringLiteral("保存"), &window);
        window.addAction(saveAction);
        int selectionChanges = 0;
        QObject::connect(options, &QComboBox::currentIndexChanged, &window, [&] { ++selectionChanges; });
        QObject::connect(tabs, &QTabWidget::currentChanged, &window, [&] { ++selectionChanges; });
        runtimeScroll.show();
        window.show();
        deliverLanguageEvents();
        const auto workerSource = QStringLiteral("操作已取消；原有工具保持可用。");
        QSet<QString> workerTranslations{workerSource, catalog.value(workerSource)};
        for (const auto& pack : packs) workerTranslations.insert(expected(pack, workerSource));
        std::atomic_bool workerValid{true};
        std::atomic_size_t workerChecks{0};
        std::jthread worker([&](std::stop_token stop) {
            while (!stop.stop_requested()) {
                const auto translated = QCoreApplication::translate("FppUi", "操作已取消；原有工具保持可用。");
                if (!workerTranslations.contains(translated) || !workerTranslations.contains(localize(workerSource)))
                    workerValid = false;
                ++workerChecks;
                std::this_thread::yield();
            }
        });

        qsizetype catalogAssertions = 0;
        qsizetype switches = 0;
        const auto check = [&](const InstalledLocale& pack) {
            require(applyApplicationLanguage(pack.selection), "Cannot select installed locale: " + pack.selection);
            deliverLanguageEvents();
            equal(effectivePluginLanguage(), pack.locale, "Effective locale");
            auto* runtimeHeading = runtime->findChild<QLabel*>("panel_heading");
            require(runtimeHeading, "Runtime settings heading is missing");
            equal(runtimeHeading->text(), expected(pack, QStringLiteral("FFmpeg 与文件路径")), pack.locale + " runtime heading");
            auto* ffmpegPath = runtime->findChild<QLineEdit*>("settings_ffmpeg_path");
            auto* browseFfmpeg = runtime->findChild<QPushButton*>("settings_ffmpeg_path_browse");
            require(ffmpegPath && browseFfmpeg, "Runtime settings path controls are missing");
            equal(ffmpegPath->accessibleName(), expected(pack, QStringLiteral("FFmpeg 路径")), pack.locale + " runtime path accessibility");
            equal(browseFfmpeg->accessibleName(), expectedTemplate(expected(pack, QStringLiteral("选择%1")),
                {expected(pack, QStringLiteral("FFmpeg 路径"))}), pack.locale + " runtime browse accessibility");
            auto* runtimeStatus = runtime->findChild<QLabel*>("settings_runtime_status");
            equal(runtimeStatus->text(), expectedTemplate(expected(pack, QStringLiteral("所选目录是文件，请选择文件夹：%1")),
                {invalidDirectory}), pack.locale + " runtime formatted status across switches");
            for (auto* button : runtime->findChildren<QPushButton*>()) {
                if (!button->isVisible()) continue;
                require(button->width() <= runtime->width(), pack.locale + " runtime action exceeds panel width");
                if (button->hasHeightForWidth())
                    require(button->height() >= button->heightForWidth(button->width()), pack.locale +
                        QStringLiteral(" wrapped action text is clipped: %1 [%2] width=%3 height=%4 required=%5 hint=%6 minimumHint=%7")
                            .arg(button->objectName(), button->text()).arg(button->width()).arg(button->height())
                            .arg(button->heightForWidth(button->width())).arg(button->sizeHint().height())
                            .arg(button->minimumSizeHint().height()));
            }
            RuntimeSettings invalidSettings;
            invalidSettings.ffmpegPath = QStringLiteral("invalid\npath");
            QSettings settings; QString runtimeError;
            require(!saveRuntimeSettings(invalidSettings, settings, &runtimeError), "Invalid tool path was accepted");
            equal(runtimeError, expected(pack, QStringLiteral("路径不能包含换行符或空字符。")), pack.locale + " runtime validation error");
            auto* formatLabel = properties->findChild<QLabel*>("label_format");
            require(formatLabel, "Output format label is missing");
            equal(formatLabel->text(), expected(pack, QStringLiteral("输出格式")), pack.locale + " property field caption");
            auto* naming = properties->findChild<QComboBox*>("field_naming_mode");
            require(naming, "Naming mode control is missing");
            equal(naming->itemText(naming->findData("keep")), expected(pack, QStringLiteral("保持原样")), pack.locale + " property option");
            require(graph.toJson() == originalGraph, "Language switching changed graph parameters");
            for (auto entry = catalog.cbegin(); entry != catalog.cend(); ++entry) {
                // Compare exact delivered values. Technical labels legitimately
                // shared with English are accepted without a language heuristic.
                equal(localize(entry.key()), expected(pack, entry.key()),
                      pack.locale + '/' + stableKey(entry.key()) + " source=" + entry.key());
                ++catalogAssertions;
            }
            equal(window.windowTitle(), expected(pack, QStringLiteral("节点编辑器")), pack.locale + " live window title");
            equal(label->text(), expected(pack, QStringLiteral("插件")), pack.locale + " live label");
            equal(label->accessibleName(), expected(pack, QStringLiteral("设置")), pack.locale + " accessibility");
            const auto rendered = expectedTemplate(expected(pack, templateSource), templateArguments);
            equal(formatted->text(), rendered, pack.locale + " opaque template arguments");
            equal(localizedText(templateSource, templateArguments), rendered, pack.locale + " localizedText");
            require(formatted->textFormat() == Qt::PlainText, "Template label did not remain plain text");
            equal(pathLabel->text(), userPath, pack.locale + " user path label");
            equal(pathInput->text(), userPath, pack.locale + " user path input");
            require(pathInput->cursorPosition() == 7, "Language switching changed the input cursor");
            equal(pathInput->placeholderText(), expected(pack, QStringLiteral("请输入")), pack.locale + " input placeholder");
            equal(pathInput->accessibleName(), expected(pack, QStringLiteral("输出文件")), pack.locale + " input accessibility");
            for (qsizetype index = 0; index < optionSources.size(); ++index) {
                equal(options->itemText(index), expected(pack, optionSources.at(index)), pack.locale + " combo option");
                equal(options->itemData(index).toString(), QStringLiteral("route-%1").arg(index), "Combo route data");
            }
            require(options->currentIndex() == 1, "Language switching changed the combo selection");
            equal(dataOptions->itemText(0), QStringLiteral("插件"), "User-owned combo item");
            equal(dataOptions->itemText(1), userPath, "User-owned combo path");
            require(dataOptions->currentIndex() == 1, "Language switching changed the data combo selection");
            equal(editable->currentText(), userPath, "Editable combo input");
            equal(editable->itemText(0), QStringLiteral("插件"), "Editable combo model data");
            for (qsizetype index = 0; index < tabSources.size(); ++index) {
                equal(tabs->tabText(index), expected(pack, tabSources.at(index)), pack.locale + " live tab");
                equal(tabs->tabToolTip(index), expected(pack, QStringLiteral("设置")), pack.locale + " tab tooltip");
            }
            require(tabs->currentIndex() == 1 && selectionChanges == 0, "Language switching emitted a selection change");
            const std::pair<QDialogButtonBox::StandardButton, QString> standardButtons[]{
                {QDialogButtonBox::Save, QStringLiteral("保存")},
                {QDialogButtonBox::Cancel, QStringLiteral("取消")},
                {QDialogButtonBox::Apply, QStringLiteral("应用")}};
            for (const auto& [button, source] : standardButtons)
                equal(withoutMnemonic(buttons->button(button)->text()), withoutMnemonic(expected(pack, source)),
                      pack.locale + " standard dialog button " + source);
            equal(saveAction->text(), expected(pack, QStringLiteral("保存")), pack.locale + " live action");
            equal(window.objectName(), QStringLiteral("complete_language_probe"), "Stable widget identity");
            ++switches;
        };
        for (const auto& pack : packs) check(pack);
        for (auto pack = packs.crbegin(); pack != packs.crend(); ++pack) check(*pack);
        worker.request_stop();
        worker.join();
        require(workerChecks > 0 && workerValid, "Concurrent worker translation was invalid during language switches");
        std::cout << "QT_COMPLETE_PASS locales=" << packs.size() << " catalog_entries=" << catalog.size()
                  << " actual_hash_checks=" << catalogAssertions << " live_tree_switches=" << switches
                  << " templates_paths_combos_tabs_standard_buttons=pass\n";
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
