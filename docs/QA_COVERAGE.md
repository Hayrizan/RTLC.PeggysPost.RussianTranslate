# Translation coverage QA

Run `python scripts/check_translation_coverage.py --limit 40` (read-only). Classification uses type/name/offset, destination and route CSV fields and GUID recognition. Lookup approximates runtime exact/trim-alias/template precedence and component fallback. Static estimate, not runtime proof; date formatting and image lettering excluded. Unique values can overlap across categories. All 13 TextAsset resources now export successfully; the basis33 README's Windows-1252 apostrophe is decoded explicitly.

## Snapshot

6040 records / 2147 distinct raw strings; current catalog 995 unique entries, including 944 exact and 51 templates (1001 runtime exact keys including trim aliases). Earlier snapshot (322 entries) lacked long loan letters, rulebook instructions and dozens of newspaper articles, recipes, poems and disclaimers; these are now present. Another pass added display-only transliterations of all extracted recipient names and addresses.

| Category | Unique | Records | Covered (unique / records) |
|---|---:|---:|---:|
| UI/game (heuristic) | 358 | 963 | 349 / 935 (97.49% / 97.09%) |
| Shop CSV name/description (extra) | 36 | 38 | 36 / 38 |
| Place/route | 25 | 51 | 25 / 51 |
| Name/address | 331 | 736 | 331 / 736 |
| Data/identifier | 186 | 259 | excluded |
| Metadata | 1339 | 3994 | excluded |
| TextAsset containers | 13 | 13 | excluded |
| Numeric/symbol | 2 | 8 | excluded |
| Placeholder | 2 | 16 | excluded |

All 331 unique extracted recipient names and addresses are covered by exact Russian display translations; original CSV identifiers and save values remain unchanged. Classifier treats unnamed MonoBehaviour raw:88/raw:144 and CollectionRegistry titles as likely UI. Other offsets are mainly GUIDs, prefab names, button states and input axes; unusual UI types can still be missed. Do not equate 97.49% with full whole-game localization, since embedded image lettering is counted separately.

## Remaining UI review

* `INSECTS & PATTERNS`: already translated as «НАСЕКОМЫЕ И УЗОРЫ».
* `Hoppla20<sup>TM</sup>` (5) and `Hoppla20` (1 identity): brand, retain spelling and superscript unless localized deliberately.
* `R/R-Click` (4) and `E/R-Click` (1) are translated as `R/ПКМ`, `E/ПКМ`. `L-SHIFT` (5), `L-CTRL` (5), `TAB` (5), `W/E` (4) remain physical keyboard names.
* `\nx\nx\nx\nx` (1), `Button` (1), `vX.X.X` (1): accounting operator, likely placeholder/default UI label, version placeholder respectively; runtime check before adding translations.

## Templates and JSON

JSON parsed without duplicate object properties. No duplicate/conflicting source entries, trim-alias conflicts, placeholder count mismatches or changed tag sequences found on the current catalog. Earlier redundant `0{0}` identity template matched 22 leading-zero non-UI strings including recipient addresses; it has been removed. `Issued: {0}` still matches one date in serialized data, expected for display. Review `ERROR: {0}`, `PRICE: {0}` and unconstrained captures; they are anchored but accept empty or multiline values. Runtime now localizes exact-match captured values such as names, cities and calendar dates, avoiding partially English dialogue templates. Runtime uses RegexOptions.Singleline; exact match precedes templates. Full tagged sources are preferable for known composites. `CollectionPage.GetData()` also restores English source titles in serialized save data, preserving internal gameplay keys. Captured values containing `{n}` could be unintentionally replaced by later placeholder substitution; no concrete occurrence found in static corpus.
