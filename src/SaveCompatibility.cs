using System.Collections.Generic;
using HarmonyLib;

namespace RTLC.PeggysPost
{
    // CollectionPage.GetData reads visible TextMeshPro text back into save data.
    // Persist the original string so English internal comparisons and original saves remain compatible.
    [HarmonyPatch(typeof(CollectionPage), "GetData")]
    internal static class CollectionPageGetDataPatch
    {
        private static void Postfix(ref CollectionPageData __result)
        {
            __result.title = Localization.OriginalForSave(__result.title);
            List<string> titles = __result.postage_titles;
            if (titles == null) return;
            // GetData returns the live list from CollectionPage; never mutate it.
            titles = new List<string>(titles);
            for (int i = 0; i < titles.Count; i++)
                titles[i] = Localization.OriginalForSave(titles[i]);
            __result.postage_titles = titles;
        }
    }
}
