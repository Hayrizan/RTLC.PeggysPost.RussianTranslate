using System;
using System.Collections.Generic;
using System.Linq;
using TMPro;
using UnityEngine;
using UnityEngine.TextCore.LowLevel;

namespace RTLC.PeggysPost
{
    internal static class Fonts
    {
        internal const string Cyrillic = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯабвгдеёжзийклмнопрстуфхцчшщъыьэюя";
        private const string OptionalSymbols = "«»№";
        private static readonly Dictionary<TMP_FontAsset, TMP_FontAsset> Processed = new Dictionary<TMP_FontAsset, TMP_FontAsset>();
        private static readonly HashSet<string> Warned = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        private static bool making;
        private static Font fallbackSource;

        private static bool Covers(TMP_FontAsset font) => font && Cyrillic.All(c => font.HasCharacter(c, false, false));

        private static Font FindFallback()
        {
            if (fallbackSource) return fallbackSource;
            // "basis33" is part of the original game and already has Cyrillic glyphs.
            fallbackSource = Resources.FindObjectsOfTypeAll<Font>()
                .FirstOrDefault(f => f && f.name.IndexOf("basis33", StringComparison.OrdinalIgnoreCase) >= 0);
            if (fallbackSource) return fallbackSource;
            fallbackSource = Resources.FindObjectsOfTypeAll<Font>()
                .FirstOrDefault(f => f && f.name.IndexOf("LiberationSans", StringComparison.OrdinalIgnoreCase) >= 0);
            if (fallbackSource) return fallbackSource;
            fallbackSource = Font.CreateDynamicFontFromOSFont(new[] { "Consolas", "Arial", "Segoe UI" }, 20);
            return fallbackSource;
        }

        internal static void Ensure(TMP_FontAsset original)
        {
            if (!original || making || Processed.ContainsKey(original)) return;
            making = true;
            try
            {
                if (Covers(original)) { Processed[original] = original; return; }
                var source = FindFallback();
                if (!source) return;
                int size = Mathf.Clamp(Mathf.RoundToInt(original.faceInfo.pointSize), 12, 72);
                if (FontEngine.LoadFontFace(source, size) != FontEngineError.Success)
                {
                    source = Font.CreateDynamicFontFromOSFont("Arial", 20);
                    if (!source || FontEngine.LoadFontFace(source, size) != FontEngineError.Success) return;
                }
                var extension = TMP_FontAsset.CreateFontAsset(source, size, Math.Max(2, original.atlasPadding), original.atlasRenderMode,
                    1024, 1024, AtlasPopulationMode.Dynamic, true);
                if (!extension) return;
                extension.name = "RTLC_RU_" + original.name;
                extension.hideFlags = HideFlags.HideAndDontSave;
                extension.isMultiAtlasTexturesEnabled = true;
                if (!extension.TryAddCharacters(Cyrillic, out string missing) || !Covers(extension))
                {
                    if (Warned.Add(original.name)) Plugin.Log.LogWarning("Incomplete Cyrillic font " + original.name + ": " + missing);
                    UnityEngine.Object.Destroy(extension);
                    return;
                }
                extension.TryAddCharacters(OptionalSymbols, out _);
                if (original.atlasTexture)
                {
                    foreach (var texture in extension.atlasTextures)
                    {
                        if (!texture) continue;
                        texture.filterMode = original.atlasTexture.filterMode;
                        texture.wrapMode = original.atlasTexture.wrapMode;
                    }
                }
                extension.atlasPopulationMode = AtlasPopulationMode.Static;
                if (original.fallbackFontAssetTable == null) original.fallbackFontAssetTable = new List<TMP_FontAsset>();
                original.fallbackFontAssetTable.Insert(0, extension);
                Processed[original] = extension;
                Plugin.Log.LogInfo("Cyrillic fallback installed: " + original.name + " -> " + source.name);
            }
            catch (Exception ex) { if (Warned.Add(original.name)) Plugin.Log.LogWarning("Font " + original.name + ": " + ex); }
            finally { making = false; }
        }

        internal static void EnsureLegacy(UnityEngine.UI.Text text)
        {
            if (!text || !text.font) return;
            if (Cyrillic.All(text.font.HasCharacter)) return;
            var font = FindFallback();
            if (font && Cyrillic.All(font.HasCharacter)) text.font = font;
        }
    }
}
