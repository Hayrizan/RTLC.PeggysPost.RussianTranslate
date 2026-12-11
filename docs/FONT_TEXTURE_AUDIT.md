# Peggy's Post: fonts and texture audit

Read-only inspection of installed Unity Mono build with UnityPy 1.25.0 and fontTools. No game files or saves changed.

## Font coverage

17 font objects in resources.assets (#249–265), plus two in sharedassets0.assets (#124–125). Two bitmap fonts (#249–250) have no TTF data. The remaining 17 embedded TTF faces have the following Russian coverage (66 required letters, including Ё/ё):

| Source | ID | Font | Coverage |
|---|---:|---|---:|
| resources.assets | 251 | OldEnglishGothicPixelRegular-ow2Bo | 0/66 |
| resources.assets | 252 | MunroNarrow | 0/66 |
| resources.assets | 253 | ConsulateConsulateRegular-p7eZd | 0/66 |
| resources.assets | 254 | OldEnglishGothicPixelRegular-gx1jp | 0/66 |
| resources.assets | 255 | PixelTandysoft-0rJG | 0/66 |
| resources.assets | 256 | XTypewriter-z8oP4 | 0/66 |
| resources.assets | 257 | Munro-2LYe | 0/66 |
| resources.assets | 258 | MyTypeOfFont-A5Bg | 0/66 |
| resources.assets | 259 | Pixel-y14Y | 0/66 |
| resources.assets | 260 | basis33 | 66/66 |
| resources.assets | 261 | PixelCombat-Wajz | 0/66 |
| resources.assets | 262 | PixelAzureBonds-327Z | 0/66 |
| resources.assets | 263 | XTypewriterBold-jEBl0 | 0/66 |
| resources.assets | 264 | LiberationSans | 66/66 |
| resources.assets | 265 | tally_pixel | 0/66 |
| sharedassets0.assets | 124 | MunroSmall-wPZw | 0/66 |
| sharedassets0.assets | 125 | PixelColeco-4vJW | 0/66 |

basis33 is pixel-oriented, MIT/Expat, with complete license embedded in name table. Exported unchanged to assets/fonts/basis33.ttf (39,488 bytes) with basis33.LICENSE.txt. SHA256 C4355B2766D410C495A96C133347C5DEE6BD54A9FAE46DA7C3C78D16BC9F706B. LiberationSans is OFL 1.1 and visually less appropriate. Do not redistribute proprietary or unverified faces or modify them for release without permission. Original XTypewriter faces declare OFL 1.1, but no Cyrillic in embedded versions.

## Runtime integration

Raw MonoBehaviour header scan finds 19 TMP_FontAsset, approximately 1,413 TextMeshProUGUI and 72 legacy Text references (script IDs matched; not distinct live instances). No serialized type trees available to verify exact atlas character tables. basis33 SDF (#8637) has a 1024x1024 atlas (#58), but source coverage is not proof of atlas coverage. Create a fresh dynamic TMP_FontAsset from the loaded original Unity Font named basis33 (or local TTF via supported Font constructor); call TryAddCharacters for the 66 required letters, verify HasCharacters before attaching. Append to each existing TMP font asset's fallbackFontAssetTable and TMP_Settings.fallbackFontAssets. Preserve original primary font and material. Repeat on scene/prefab font discovery; deduplicate fallback references. Never change all fonts indiscriminately. Legacy uGUI Text has no TMP fallback; only for translated Cyrillic strings whose original Font lacks coverage, assign basis33 dynamically, then validate sizing. Preserve font size, material, alignment, wrapping, rich-text markup and numeric/symbol fonts. For pixel art, compare glyph size and baseline in game, especially narrow Munro labels and headings. Test Russian uppercase/lowercase including Ёё, punctuation and mixed Latin/numeric mail identifiers. No runtime test performed by this worker.

TMP asset IDs in resources.assets: #8637 basis33, #8638 Consulate, #8639 Munro, #8640 MunroNarrow, #8641 MyTypeOfFont, #8642–8643 OldEnglishGothic, #8644 Pixel, #8645 PixelAzureBonds, #8646 PixelCombat, #8647 PixelTandysoft, #8648 SAVING_TEXT_MunroSmall, #8649–8650 XTypewriter regular/bold, #8651 tally_pixel, #8652 LiberationSans fallback, #8653 LiberationSans. sharedassets0.assets #129 MunroSmall, #130 PixelColeco.

## Texture candidates

Text-bearing artwork must be reviewed separately from runtime strings. Candidate sprites identified from names, not all visually confirmed. Preview contact sheet generated at assets/fonts/texture-audit-preview.png for local inspection only; exclude from release (contains original game artwork).

| Serialized file | Sprite IDs and candidate names |
|---|---|
| resources.assets | 274 quit game2; 298 THIS_TOME IS_THE_PROPERTY_OF; 302 map_regions_overlay; 304 SQC_merged_title; 326 disco_note_1-800_sRuleBook; 328 POSTAGE_gilded_note_higher_contrast; 335 new!; 347 controls; 393 hoppla_20_autosorter_manual_algorithm_2_simple; 414 map_cities_overlay; 419 gilded_postage_note_notNew; 439 ISSUED TO; 441 straight_banner_sold_out; 447 printed_and_bound_by; 460 newspaper; 480 non-mailable_matter_circ; 489 postcard_front_bitten; 495 hoppla20_autosorter_manual; 513 KAN-POST_logo_1colour; 536 SQC_title_ribbon_filled; 583 disco_note_1-800; 592 beaver_built_title; 643 SQC_title_ribbon_filled_white_outline_front_dithered; 651 glue_b_gone_postage_remover_manual; 730 map_title_outline; 733 hoppla20_autosorter_manual_page1 |
| sharedassets0.assets | 126 disco_invite_note_long_flattened; 127 pp_postcard_title_noise |
| sharedassets1.assets | 7 completed |
| sharedassets3.assets | 3 PC_ver4; 4 postcard_front |
| sharedassets4.assets | 129 halp_1; 140 saving_outlined_text; 146 sign_end_day; 150 shelf_newspaper4; 165 help_bar_shipping_pull; 191 help_bar_cross_ref; 206 next_button_halp_bar; 207 help_bar_package label to map |
| sharedassets5.assets | 6 stamp_print_thisWayNotUp; 10 stamp_print_overpaid; 31 stamp_print_404Destination; 32 stamp_print_underpaid; 34 stamp_print_missingStamp |
| sharedassets7.assets | 2 PC_ver3 |
| sharedassets8.assets | 2 PC_ver5 |

Primary atlases in resources.assets: #45 pp_parchment, #46 pp_shipping_maps, #47 set_dressings, #48 postcards_choose_mode, #49 packages, #50 pp_rule_book_big, #51 postage_stamp-packs, #52 pp_package_sizes, #53 stamps, #54 new_book. Additional: sharedassets1 #2 shipping_blueprints; sharedassets3 #2 pp_story; sharedassets4 #3 pp_main_set and #8 halp_1. Prefer atlas-preserving masks or runtime Sprite overrides with original pivot, pixels-per-unit, rect, borders and point filtering. Avoid changing mail stamp numeric values or country/postal identifiers without checking game logic.

Run `python scripts/check_font_coverage.py` to verify exported font coverage. Runtime screenshots and visual texture classification remain required.
