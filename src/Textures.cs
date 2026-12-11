using System;
using System.Collections.Generic;
using System.IO;
using System.Runtime.Serialization;
using System.Runtime.Serialization.Json;
using HarmonyLib;
using UnityEngine;
using UnityEngine.UI;

namespace RTLC.PeggysPost
{
    [DataContract]
    public sealed class SpriteManifest
    {
        [DataMember(Name = "entries")] public SpriteManifestEntry[] entries;
    }

    [DataContract]
    public sealed class SpriteManifestEntry
    {
        [DataMember(Name = "name")] public string name;
        [DataMember(Name = "file")] public string file;
        [DataMember(Name = "width")] public int width;
        [DataMember(Name = "height")] public int height;
    }

    internal static class Textures
    {
        private static readonly Dictionary<string, SpriteManifestEntry> Entries = new Dictionary<string, SpriteManifestEntry>(StringComparer.Ordinal);
        private static readonly Dictionary<string, Sprite> Cached = new Dictionary<string, Sprite>(StringComparer.Ordinal);
        private static readonly HashSet<string> Failed = new HashSet<string>(StringComparer.Ordinal);
        private static string folder;

        internal static void Load(string dataPath)
        {
            folder = Path.Combine(dataPath, "textures");
            string manifestPath = Path.Combine(folder, "manifest.json");
            if (!File.Exists(manifestPath)) { Plugin.Log.LogInfo("No localized textures available"); return; }
            using (var stream = File.OpenRead(manifestPath))
            {
                var serializer = new DataContractJsonSerializer(typeof(SpriteManifest));
                var data = (SpriteManifest)serializer.ReadObject(stream);
                if (data?.entries == null) return;
                foreach (var item in data.entries)
                {
                    if (item == null || string.IsNullOrEmpty(item.name) || string.IsNullOrEmpty(item.file)) continue;
                    // File names are controlled by our packaging manifest. Never access outside textures.
                    if (item.file.IndexOf('/') >= 0 || item.file.IndexOf('\\') >= 0 || item.file.Contains("..")) continue;
                    if (File.Exists(Path.Combine(folder, item.file))) Entries[item.name] = item;
                }
            }
            Plugin.Log.LogInfo("Localized texture candidates: " + Entries.Count);
        }

        private static Sprite Localize(Sprite original)
        {
            if (!original || original.name.StartsWith("RTLC_RU_", StringComparison.Ordinal)) return original;
            string name = original.name;
            if (!Entries.TryGetValue(name, out var item)) return original;
            if (Cached.TryGetValue(name, out var replacement) && replacement) return replacement;
            if (Failed.Contains(name)) return original;
            try
            {
                var image = new Texture2D(2, 2, TextureFormat.RGBA32, false);
                if (!ImageConversion.LoadImage(image, File.ReadAllBytes(Path.Combine(folder, item.file)), true))
                    throw new InvalidDataException("Invalid PNG " + item.file);
                if (image.width != (int)original.rect.width || image.height != (int)original.rect.height)
                    throw new InvalidDataException("Sprite geometry differs: " + name);
                image.name = "RTLC_RU_" + name;
                image.filterMode = original.texture ? original.texture.filterMode : FilterMode.Point;
                image.wrapMode = TextureWrapMode.Clamp;
                image.hideFlags = HideFlags.HideAndDontSave;
                Vector2 pivot = new Vector2(original.pivot.x / original.rect.width, original.pivot.y / original.rect.height);
                replacement = Sprite.Create(image, new Rect(0, 0, image.width, image.height), pivot,
                    original.pixelsPerUnit, 0, SpriteMeshType.FullRect, original.border);
                if (!replacement) throw new InvalidOperationException("Sprite.Create failed");
                replacement.name = "RTLC_RU_" + name;
                replacement.hideFlags = HideFlags.HideAndDontSave;
                Cached[name] = replacement;
                Plugin.Log.LogInfo("Localized sprite " + name + " (" + image.width + "x" + image.height + ")");
                return replacement;
            }
            catch (Exception ex)
            {
                Failed.Add(name);
                Plugin.Log.LogWarning("Sprite replacement skipped for " + name + ": " + ex.Message);
                return original;
            }
        }

        internal static void Sweep()
        {
            if (Entries.Count == 0) return;
            foreach (Image element in Resources.FindObjectsOfTypeAll<Image>())
            {
                if (!element || !element.gameObject.scene.IsValid()) continue;
                var original = element.sprite;
                if (!original) continue;
                var replacement = Localize(original);
                if (replacement != original) element.sprite = replacement;
            }
            foreach (SpriteRenderer renderer in Resources.FindObjectsOfTypeAll<SpriteRenderer>())
            {
                if (!renderer || !renderer.gameObject.scene.IsValid()) continue;
                var original = renderer.sprite;
                if (!original) continue;
                var replacement = Localize(original);
                if (replacement != original) renderer.sprite = replacement;
            }
        }

        [HarmonyPatch(typeof(Image), "set_sprite")]
        private static class ImageSpriteSetter
        {
            private static void Prefix(ref Sprite value) { value = Localize(value); }
        }

        [HarmonyPatch(typeof(Image), "set_overrideSprite")]
        private static class ImageOverrideSetter
        {
            private static void Prefix(ref Sprite value) { value = Localize(value); }
        }

        [HarmonyPatch(typeof(SpriteRenderer), "set_sprite")]
        private static class RendererSpriteSetter
        {
            private static void Prefix(ref Sprite value) { value = Localize(value); }
        }
    }
}
