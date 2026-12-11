# Managed-code localization audit

## Runtime and source

UnityPlayer version is 2021.3.15f1 (e8e88683f834), Windows Mono x64; `Peggy's Post_Data/Managed/Assembly-CSharp.dll` is 293888 bytes, SHA256 `7F9FBA8564C3982758728F53901DB3B68502618481A3DC198FD1F0BDC2B1C3A4`. BepInEx 5.4.23.5 x64 Mono with Harmony is suitable; no IL2CPP tooling is needed. Runtime integration has not been tested here. Build against the shipped UnityEngine modules, Unity.TextMeshPro, UnityEngine.UI and (if typed legacy tween hook) Assembly-CSharp-firstpass/DOTween. Use reflection for game methods where practical.

No dedicated localization framework, Ink or Yarn appears in the managed assemblies. Text comes from serialized Unity scene/prefab UI, direct C# literals, constructed strings, and CSV TextAssets. Art text requires separate asset inspection. `docs/code_strings.json` contains 1261 attributed ldstr instructions (561 distinct literals, zero parsing failures), including internal identifiers and debug strings; it is not a safe global substitution dictionary.

Reproduce: `python scripts/extract_code_strings.py <Assembly-CSharp.dll> --output docs/code_strings.json` (ILSpy CLI 11.1.0 tested).

## Critical hooks

* TMP UI: translate scene/prefab content and dynamic display. `Util.DOText(TextMeshProUGUI tmp, string text, float time)` assigns full `tmp.text`, sets `maxVisibleCharacters=0`, forces mesh update, then animates visible character count. Prefix complete string before character count is calculated. No scrambled partial TMP strings on this path.
* Legacy UI: `DG.Tweening.DOTweenModuleUI.DOText(UnityEngine.UI.Text,string,float,bool,DG.Tweening.ScrambleMode,string)` lives in Assembly-CSharp-firstpass. NightManager and UpgradeManager call this overload and may use ScrambleMode.All. Translate full endValue once, before tween generation. Both legacy Text and TMP require Cyrillic font support. Do not translate scrambled intermediate values.
* For TMP, preserve rich tags, especially `<font="Custom/MunroNarrow">`, color, size, underline and bold. Keep fallback font compatible with inline font overrides. Avoid wholesale global culture changes because CSV float parsing uses invariant culture.
* `CollectionPage` reads text into `titles`, and serializes title/postage_titles in CollectionPageData. A rendering-only translation or original-value tracking is safer than eagerly changing logical UI strings; avoid mutating save state or changing collection IDs. `MistakePreview` replaces D1 in existing title with current day token, so preserve the literal D1 until replacement. `RuleBook` constructs stats by repeatedly reading/appending text; translating exact fragments or rendering-only avoids missed composite texts.

## Source map

| Source | User-visible text / caveat |
|---|---|
| MainMenuManager | Save slots, REMARKS, dates using invariant MMM dd, mode labels 7Day/Endless. Preserve actual mode identifiers in data. |
| GameManager | Calendar month MMM, save animation, shipment notifications, error popup. |
| GameData | GetFormattedDate, GetWeeklyRegionStampDate (Issued: ...), GetCollectionTitle fallback Unknown Collection. Region keys must stay original. |
| Notice | Collection title, date, weekly region or bold NONE. |
| News | VOL. n, NO.n; date; PRICE: currency. Newspaper prefab text and graphics independently. |
| RuleBook | TODAY'S STATS, Parcels Received/Rejected, Current Funds, Marketing Level; N/A; formatted weight brackets. |
| NightManager | Loan warnings, BOOKKEEPING: date, multiline accounting item labels, bonus labels, package warnings and total savings. Translate the full legacy tween endValue; retain line count alignment across columns. |
| MistakePreview | Package weight, Expected/Applied postage, Damaged, Missing, Returned to sender, destination/route sentence, day token D1, weight g/Kg. |
| UpgradeManager | Shop title = name + (price), description, animated TOTAL SAVINGS. |
| Package | Destination.ToString() used for address slip/label; full TMP reveal. |
| CollectionPage | Titles copied from TMP, displayed/revealed when matching stamps; serialization caution above. |
| DialogueManager | Awake initializes 6 greetings, 4 goodbyes, 2 thanks, 4 request templates ($GREETINGS/$NAME/$ADDRESS/$REGION/$CITY). WriteGreeting substitutes fields, WriteReturnResponse and WriteThanks select text; **WriteText(string) is empty in shipped code**, so do not enable this dormant feature. |

## CSV and gameplay keys

`RunGenerator` loads `Resources.LoadAll<TextAsset>("Data/")`, splits lines (skips header), then splits on commas. Recognized names contain destinations, pricing_basic, pricing_intermediate, pricing_complicated, shipping_route_stops, days, shop_upgrades. Destination CSV columns: name,address,city,region. `Destination.ToString()` returns these four fields separated by newlines. Display translation should retain line breaks; do not mutate region/city data used for route checks. Regions include New Simcoe, Tator Isles, Verbois, Gardonia, Urowice (pricing keys). Routes include Green/Red; keep keys internal, translate rendered labels consistently with map and stamp art. Shop upgrade fields: ID,name,description,price,permanent,parent_ID,color. Translate displayed name/description only. Pricing tables are numeric. GameData validates region membership and uses game_mode == "7Day" / "Endless". Never translate resource paths, scene identifiers, GUIDs, enum-like strings or internal keys globally.

## Scene flow

GameData dispatches Main_Menu, Choose_Mode, PostCard_Intro, Intro, Desk, Night, Upgrade, PostCard_success, PostCard_fail. Static UI should be scanned at scene load and on spawned prefabs; include inactive objects if safe. Desk includes books, maps, newspaper, packages, notices and stamp collections; late-generated text requires setters or display hooks. Runtime QA should cover mode selection, intro, daily desk, shipping mistakes, Night accounting, Upgrade shop, collections, and success/fail postcards.

## Validation and limits

Decompiled with ILSpy; exact DOText signatures checked in IL callsites rather than inferred from C# extension syntax. Extraction run succeeded; no game files or saves changed. No runtime tests performed by this worker. Serialized UI, CSV actual row coverage, fonts, and graphic lettering are separate audits. Avoid declaring all 561 literals translatable: many are internal paths/keys, debug output and formatting fragments.
