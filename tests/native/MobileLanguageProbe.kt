package com.ffmpegpp.ffmpegpp_gui

import java.io.File
import org.json.JSONObject

// The runner compiles this with the original Android host's pure JVM sources.
fun main(args: Array<String>) {
    require(args.size == 3) { "Expected package, SDK assets, locale sources" }
    val archive = File(args[0]).readBytes()
    val files = readPluginZip(archive)
    check(files.keys == setOf("manifest.json"))
    val schemas = PluginSchemas { name -> File(args[1], name).readText() }
    val manifest = PluginManifest(pluginJson(files.getValue("manifest.json")) as JSONObject, schemas)
    manifest.checkInstall("6.0.0-beta3", false)
    manifest.checkFiles(files) { _, _, _ -> error("Language package must not load images") }
    check(manifest.module == null && manifest.nodes.isEmpty() && manifest.grants.isEmpty())
    val packs = manifest.json.pluginItems("language_packs")
    check(packs.map { it.getString("locale") }.toSet() == setOf("zh-Hant", "ja", "de", "fr", "ko"))
    val installed = mapOf(manifest.id to packs)
    var total = 0
    for (pack in packs) {
        val locale = pack.getString("locale")
        val source = JSONObject(File(args[2], "$locale.json").readText())
        check(pluginEqual(source, pack.getJSONObject("strings")))
        check(languageKeys.values.all(source::has)) { "Missing Android translation hook" }
        val selection = "plugin:${manifest.id}/$locale"
        val registry = pluginLanguages(installed, selection)
        check(registry.key == selection)
        for (key in source.keys()) {
            check(registry.translation(key, "MISSING") == source.getString(key)) { "$locale.$key" }
            total++
        }
        check(registry.translation("missingProbeKey", "fallback") == "fallback")
        for (key in listOf("aiModelCount", "aiSearchResultsCount")) {
            for (n in listOf(0, 1, 27)) {
                check(registry.translation(key, "MISSING", mapOf("n" to n)) ==
                    source.getString(key).replace("{n}", n.toString()))
            }
        }
        for (key in listOf("aiSearchingHint", "aiNoSearchResultsHint")) {
            val query = "{n} \n日本語 한글 é"
            check(registry.translation(key, "MISSING", mapOf("q" to query, "n" to 9)) ==
                source.getString(key).replace("{q}", query))
        }
        val child = pluginLanguages(installed, selection + "-XX")
        check(child.key == selection)
        check(child.translation("navSettings", "MISSING") == source.getString("navSettings"))
        val bare = pluginLanguages(installed, locale.replace('-', '_'))
        check(bare.key == selection)
        check(bare.translation("navSettings", "MISSING") == source.getString("navSettings"))
        val metadata = manifest.info.getJSONObject("localizations").getJSONObject(locale)
        for (field in listOf("Name", "Summary")) {
            check(manifest.info.pluginLabel(field, locale) == metadata.getString(field))
            check(manifest.info.pluginLabel(field, locale + "-XX") == metadata.getString(field))
        }
        // The app chooses its built-in fallback from this declaration.
        check(pack.getString("fallback") == if (locale == "zh-Hant") "zh" else "en")
    }
    for (unsupported in listOf("5.9.0", "6.0.0-beta2", "6.0.0")) {
        check(!manifest.compatible(unsupported))
    }
    check(manifest.compatible("6.0.0-beta3+2"))
    check(pluginLanguages(emptyMap(), "plugin:${manifest.id}/ja").primary == null)
    check(pluginLanguages(installed, "plugin:io.example.missing/ja").primary == null)
    for (selection in listOf("en", "zh", "system", "auto", "", "not a locale")) {
        val fallback = pluginLanguages(installed, selection)
        check(fallback.key == null && fallback.primary == null)
        check(fallback.translation("navSettings", "built-in fallback") == "built-in fallback")
    }
    check(runCatching { readPluginZip(archive.copyOf(archive.size - 1)) }.isFailure)
    val invalid = JSONObject(manifest.json.toString())
    invalid.getJSONArray("language_packs").getJSONObject(0).put("fallback", "ja")
    check(runCatching { PluginManifest(invalid, schemas) }.isFailure)
    println("ANDROID_JVM_HOST_PASS version=6.0.0-beta3 locales=${packs.size} translations=$total sha256=${archive.pluginDigest()}")
}
