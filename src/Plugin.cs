using System;
using System.Collections;
using System.IO;
using BepInEx;
using BepInEx.Logging;
using HarmonyLib;
using TMPro;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace RTLC.PeggysPost
{
    [BepInPlugin(Guid, "RTLC Peggy's Post: русский перевод", "0.1.1")]
    public sealed class Plugin : BaseUnityPlugin
    {
        public const string Guid = "rtlc.peggyspost.russiantranslate";
        internal static ManualLogSource Log;
        internal static string ContentPath;
        private Harmony harmony;
        private Coroutine sweep;

        private void Awake()
        {
            Log = Logger;
            ContentPath = Path.GetDirectoryName(Info.Location) ?? string.Empty;
            try
            {
                Localization.Load(Path.Combine(ContentPath, "translations", "ru.json"));
                Textures.Load(ContentPath);
                harmony = new Harmony(Guid);
                harmony.PatchAll(typeof(Plugin).Assembly);
                Localization.PatchTweenText(harmony);
                SceneManager.sceneLoaded += OnSceneLoaded;
                sweep = StartCoroutine(Sweep());
                Log.LogInfo("Russian translation loaded: " + Localization.Count + " entries");
            }
            catch (Exception ex) { Logger.LogError("Initialization error: " + ex); }
        }

        private void OnSceneLoaded(Scene scene, LoadSceneMode mode)
        {
            if (sweep != null) StopCoroutine(sweep);
            sweep = StartCoroutine(Sweep());
        }

        private IEnumerator Sweep()
        {
            yield return null;
            for (int i = 0; i < 4; i++)
            {
                RunSweep();
                yield return new WaitForSecondsRealtime(i == 0 ? 0.2f : 1f);
            }
            while (true)
            {
                RunSweep();
                yield return new WaitForSecondsRealtime(3f);
            }
        }

        private static void RunSweep()
        {
            try
            {
                foreach (TMP_Text text in Resources.FindObjectsOfTypeAll<TMP_Text>())
                {
                    if (!text || !text.gameObject.scene.IsValid()) continue;
                    Fonts.Ensure(text.font);
                    string source = text.text;
                    string translated = Localization.Translate(source);
                    if (!string.Equals(source, translated, StringComparison.Ordinal)) text.text = translated;
                }
                foreach (Text text in Resources.FindObjectsOfTypeAll<Text>())
                {
                    if (!text || !text.gameObject.scene.IsValid()) continue;
                    string source = text.text;
                    string translated = Localization.Translate(source);
                    if (!string.Equals(source, translated, StringComparison.Ordinal)) text.text = translated;
                    Fonts.EnsureLegacy(text);
                }
                Textures.Sweep();
            }
            catch (Exception ex) { Log.LogWarning("Translation sweep error: " + ex); }
        }

        private void OnDestroy()
        {
            SceneManager.sceneLoaded -= OnSceneLoaded;
            if (sweep != null) StopCoroutine(sweep);
            harmony?.UnpatchSelf();
        }
    }
}
