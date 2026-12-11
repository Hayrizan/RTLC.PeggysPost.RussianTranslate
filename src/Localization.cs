using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Runtime.Serialization;
using System.Runtime.Serialization.Json;
using System.Text;
using System.Text.RegularExpressions;
using HarmonyLib;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace RTLC.PeggysPost
{
    [DataContract]
    public sealed class TranslationDocument
    {
        [DataMember(Name = "entries")] public TranslationEntry[] entries;
    }
    [DataContract]
    public sealed class TranslationEntry
    {
        [DataMember(Name = "source")] public string source;
        [DataMember(Name = "target")] public string target;
        [DataMember(Name = "mode", EmitDefaultValue = false)] public string mode;
    }

    internal static class Localization
    {
        private sealed class Pattern
        {
            public Regex Regex;
            public string Target;
        }
        private static readonly Dictionary<string, string> Exact = new Dictionary<string, string>(StringComparer.Ordinal);
        private static readonly Dictionary<string, string> OriginalByTranslated = new Dictionary<string, string>(StringComparer.Ordinal);
        private static readonly List<Pattern> Patterns = new List<Pattern>();
        private static readonly HashSet<string> Unknown = new HashSet<string>(StringComparer.Ordinal);
        private static readonly Regex TemplateHole = new Regex(@"\{(\d+)\}", RegexOptions.Compiled);
        private static readonly Regex WeightDisplay = new Regex(@"^(?<amount>[0-9]+(?:[.,][0-9]+)?)(?<unit>g|Kg)$", RegexOptions.Compiled | RegexOptions.CultureInvariant);
        internal static int Count => Exact.Count + Patterns.Count;

        internal static void Load(string path)
        {
            if (!File.Exists(path)) throw new FileNotFoundException("Russian translation catalog is missing", path);
            TranslationDocument catalog;
            using (var stream = File.OpenRead(path))
            {
                var serializer = new DataContractJsonSerializer(typeof(TranslationDocument));
                catalog = (TranslationDocument)serializer.ReadObject(stream);
            }
            if (catalog?.entries == null) throw new InvalidDataException("Invalid translation entries in " + path);
            foreach (var entry in catalog.entries)
            {
                if (entry == null || string.IsNullOrEmpty(entry.source) || string.IsNullOrEmpty(entry.target)) continue;
                if (entry.mode == "template")
                {
                    var source = entry.source.Replace("\r\n", "\n");
                    var expression = new StringBuilder("^");
                    int previous = 0;
                    var seen = new HashSet<string>();
                    foreach (Match hole in TemplateHole.Matches(source))
                    {
                        expression.Append(Regex.Escape(source.Substring(previous, hole.Index - previous)));
                        string name = "v" + hole.Groups[1].Value;
                        expression.Append(seen.Add(name) ? "(?<" + name + ">.*?)" : @"\k<" + name + ">");
                        previous = hole.Index + hole.Length;
                    }
                    expression.Append(Regex.Escape(source.Substring(previous))).Append('$');
                    Patterns.Add(new Pattern { Regex = new Regex(expression.ToString(), RegexOptions.Singleline | RegexOptions.Compiled), Target = entry.target });
                }
                else
                {
                    string key = entry.source.Replace("\r\n", "\n");
                    Exact[key] = entry.target;
                    // This is needed when a game API saves its TMP title as a data field.
                    // Reverse only complete exact phrases; computed templates have no unique inverse.
                    if (!OriginalByTranslated.ContainsKey(entry.target))
                        OriginalByTranslated[entry.target] = key;
                    if (key.IndexOf('\n') >= 0 || key != key.Trim())
                    {
                        string trimmedKey = key.Trim();
                        if (!Exact.ContainsKey(trimmedKey) && trimmedKey.Length > 2)
                            Exact[trimmedKey] = entry.target.Trim();
                    }
                }
            }
            Plugin.Log.LogInfo("Translation catalog loaded: " + Exact.Count + " exact, " + Patterns.Count + " templates");
        }

        internal static string Translate(string value)
        {
            if (string.IsNullOrEmpty(value)) return value;
            string normalized = value.Replace("\r\n", "\n");
            var translated = TryTranslate(normalized);
            if (translated != null) return translated;
            var date = DateText.Translate(normalized);
            if (date != null) return date;
            var weight = TranslateWeight(normalized);
            if (weight != null) return weight;

            // Text composed of independently translated lines: addresses, stats, notices.
            if (normalized.IndexOf('\n') >= 0)
            {
                var lines = normalized.Split('\n');
                bool changed = false;
                for (int i = 0; i < lines.Length; i++)
                {
                    string line = TranslateSingleLine(lines[i]);
                    if (line != lines[i]) { lines[i] = line; changed = true; }
                }
                if (changed) return string.Join("\n", lines);
            }
            // TextMeshPro rich-text tags can wrap otherwise independent labels.
            if (normalized.IndexOf('<') >= 0 && normalized.IndexOf('>') > normalized.IndexOf('<'))
            {
                string[] fragments = Regex.Split(normalized, @"(<[^<>]+>)");
                bool changed = false;
                for (int i = 0; i < fragments.Length; i += 2)
                {
                    string original = fragments[i];
                    if (original.Length == 0) continue;
                    string translatedFragment = TranslateSingleLine(original);
                    if (original != translatedFragment) { fragments[i] = translatedFragment; changed = true; }
                }
                if (changed) return string.Concat(fragments);
            }
            return value;
        }

        internal static string OriginalForSave(string value)
        {
            if (value != null && OriginalByTranslated.TryGetValue(value, out var original)) return original;
            return value;
        }

        private static string TranslateSingleLine(string value)
        {
            var direct = TryTranslate(value);
            if (direct != null) return direct;
            var date = DateText.Translate(value);
            if (date != null) return date;
            var weight = TranslateWeight(value);
            if (weight != null) return weight;
            int begin = 0, end = value.Length;
            while (begin < end && char.IsWhiteSpace(value[begin])) begin++;
            while (end > begin && char.IsWhiteSpace(value[end - 1])) end--;
            if (begin == end) return value;
            string core = value.Substring(begin, end - begin);
            direct = TryTranslate(core);
            if (direct == null) direct = DateText.Translate(core);
            if (direct == null) direct = TranslateWeight(core);
            if (direct == null) direct = TranslateMarkup(core);
            return direct == null ? value : value.Substring(0, begin) + direct + value.Substring(end);
        }

        // Scale.displayWeight and MistakePreview append these exact English
        // unit suffixes. Keep the compact display width and original digits.
        private static string TranslateWeight(string value)
        {
            if (!value.EndsWith("g", StringComparison.Ordinal)) return null;
            var match = WeightDisplay.Match(value);
            if (!match.Success) return null;
            return match.Groups["amount"].Value + (match.Groups["unit"].Value == "g" ? "г" : "кг");
        }

        // A multiline report can contain an independently coloured row.
        // Translate only its visible text, keeping the exact markup and whitespace.
        private static string TranslateMarkup(string value)
        {
            if (value.IndexOf('<') < 0 || value.IndexOf('>') < 0) return null;
            string[] parts = Regex.Split(value, @"(<[^<>]+>)");
            bool changed = false;
            for (int i = 0; i < parts.Length; i += 2)
            {
                string part = parts[i];
                if (string.IsNullOrWhiteSpace(part)) continue;
                string core = part.Trim();
                string result = TryTranslate(core) ?? DateText.Translate(core);
                if (result == null || result == core) continue;
                int start = part.IndexOf(core, StringComparison.Ordinal);
                parts[i] = part.Substring(0, start) + result + part.Substring(start + core.Length);
                changed = true;
            }
            return changed ? string.Concat(parts) : null;
        }

        private static string TryTranslate(string source)
        {
            if (Exact.TryGetValue(source, out string translated)) return translated;
            foreach (var pattern in Patterns)
            {
                Match match = pattern.Regex.Match(source);
                if (!match.Success) continue;
                return TemplateHole.Replace(pattern.Target, hole =>
                {
                    string captured = match.Groups["v" + hole.Groups[1].Value].Value;
                    if (!Exact.TryGetValue(captured, out string translatedCaptured))
                        translatedCaptured = DateText.Translate(captured) ?? captured;
                    return translatedCaptured;
                });
            }
            return null;
        }

        internal static void PatchTweenText(Harmony harmony)
        {
            try
            {
                var prefix = new HarmonyMethod(typeof(Localization).GetMethod(nameof(TweenPrefix), BindingFlags.Static | BindingFlags.NonPublic));
                int count = 0;
                foreach (var assembly in AppDomain.CurrentDomain.GetAssemblies())
                {
                    string name = assembly.GetName().Name;
                    if (!name.StartsWith("DOTween", StringComparison.OrdinalIgnoreCase)
                        && name != "Assembly-CSharp" && name != "Assembly-CSharp-firstpass") continue;
                    foreach (var type in assembly.GetTypes())
                    {
                        foreach (var method in type.GetMethods(BindingFlags.Public | BindingFlags.Static))
                        {
                            if (method.Name != "DOText") continue;
                            var parameters = method.GetParameters();
                            if (parameters.Length < 2 || parameters[1].ParameterType != typeof(string)) continue;
                            if (!typeof(TMP_Text).IsAssignableFrom(parameters[0].ParameterType) && !typeof(Text).IsAssignableFrom(parameters[0].ParameterType)) continue;
                            harmony.Patch(method, prefix: prefix);
                            count++;
                        }
                    }
                }
                Plugin.Log.LogInfo("DOTween text hooks: " + count);
            }
            catch (Exception ex) { Plugin.Log.LogWarning("DOTween hook: " + ex); }
        }

        // __1 binds the second original parameter regardless of its source name.
        private static void TweenPrefix(ref string __1) { __1 = Translate(__1); }

        [HarmonyPatch(typeof(TMP_Text), "set_text")]
        private static class TmpTextSetter
        {
            private static void Prefix(ref string value) { value = Translate(value); }
        }

        [HarmonyPatch(typeof(TMP_Text), "SetText", new[] { typeof(string), typeof(bool) })]
        private static class TmpSetText
        {
            private static void Prefix(ref string sourceText) { sourceText = Translate(sourceText); }
        }

        [HarmonyPatch(typeof(Text), "set_text")]
        private static class LegacyTextSetter
        {
            private static void Prefix(ref string value) { value = Translate(value); }
        }
    }
}
