using HarmonyLib;

namespace RTLC.PeggysPost
{
    // The game replaces a literal D1 in Start. The translated label must
    // still display the actual game day even when its prefix is Cyrillic.
    [HarmonyPatch(typeof(MistakePreview), "Start")]
    internal static class MistakeTitlePatch
    {
        private static void Postfix(MistakePreview __instance)
        {
            if (!__instance || !__instance.mistake_title_ui) return;
            int day = SaveManager.Instance.GetCurrentData().day + 1;
            __instance.mistake_title_ui.text = "> ЖУРНАЛ НАРУШЕНИЙ KAN-POST (Д" + day + "-72)";
        }
    }
}
