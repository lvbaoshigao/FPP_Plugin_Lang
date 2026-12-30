#include "plugins/manifest_validation.h"
#include "plugins/host_version.h"
#include <fstream>
#include <iostream>
#include <set>

// Compile this probe together with the actual, unmodified Qt host validator.
int main(int argc, char** argv) {
    using namespace ffmpegpp::plugins;
    using detail::Json;
    try {
        if (argc != 3) throw std::runtime_error("Expected manifest and locale source directory");
        std::ifstream input(argv[1]);
        const auto manifest = Json::parse(input);
        detail::manifest(manifest, hostVersion);
        const std::set<std::string> expected{"zh-Hant", "ja", "de", "fr", "ko"};
        std::set<std::string> found;
        std::size_t total = 0;
        const std::pair<const char*, const char*> mappedKeys[]{
#include "app/language_keys.inc"
        };
        for (const auto& pack : manifest.at("language_packs")) {
            const auto locale = pack.at("locale").get<std::string>();
            if (!found.insert(locale).second) throw std::runtime_error("Duplicate locale");
            std::ifstream source(std::string(argv[2]) + "/" + locale + ".json");
            if (pack.at("strings") != Json::parse(source)) throw std::runtime_error("Translations differ: " + locale);
            for (const auto& [label, key] : mappedKeys) {
                (void)label;
                if (!pack.at("strings").contains(key)) throw std::runtime_error("Missing Qt hook: " + std::string(key));
            }
            total += pack.at("strings").size();
        }
        if (found != expected) throw std::runtime_error("Unexpected locale set");
        for (const auto* older : {"5.9.0", "6.0.0-beta2", "6.0.0"}) {
            bool rejected = false;
            try { detail::manifest(manifest, older); }
            catch (const detail::Error& error) { rejected = error.code == "app_incompatible"; }
            if (!rejected) throw std::runtime_error("Unexpected host compatibility");
        }
        if (!detail::versionMatches("6.0.0-beta3+2", manifest.at("app_version")))
            throw std::runtime_error("Build metadata should not affect SemVer precedence");
        auto invalid = manifest;
        invalid["language_packs"][0]["fallback"] = "ja";
        bool rejected = false;
        try { detail::manifest(invalid, hostVersion); }
        catch (const detail::Error&) { rejected = true; }
        if (!rejected) throw std::runtime_error("Host accepted invalid fallback");
        std::cout << "QT_HOST_PASS version=" << hostVersion << " locales=" << found.size()
                  << " translations=" << total << '\n';
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
