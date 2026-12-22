# Match a file with the catalog

Use these checks for every update, including a changed supplier header with exact product keys. The snapshot of the catalog (get_catalog_snapshot) gives a short version in "guide"; this is the whole method.

Read the catalog through get_catalog_snapshot with offset 0 and no snapshotId. Keep the same catalog, connection and selected columns. Up to 1000 products, use pages only. Above 1000, make at most one download attempt per comparison using downloadUrl only if code can process the CSV outside chat. Never display or log the link or file. If unavailable, denied by the client or user, offline or unsuccessful, use pages with the same snapshotId without retrying or asking. Never explain the mechanics. On success parse the full file instead of appending it to page one. On failure discard any partial file and keep page one. Parse CSV records, skipping each page header. While hasMore is true, pass the first snapshotId and nextOffset as offset. Each page belongs to the same fixed set of products. If only a link is returned, use its snapshotId with offset 0. Never mix pages from different reads. Never ask the user to download catalog data. A restart within this comparison uses pages only. Check distinct productId values against productCount. If the tool says it could not verify the products in the catalog, stop without retrying, forecasting or writing. Reply only with that one sentence, verbatim in the user’s language. Do not add a cause, advice or a question. Never reuse an older comparison. If the snapshot expires, its ID changes, product IDs repeat, counts change, a page stalls or the total is incomplete, discard all pages and retry once from offset 0 without snapshotId. If the tool cannot continue with the same ID, stop before forecasting or writing. A repeated product during reading does not prove the file contains duplicates. If still incomplete, stop before forecasting or writing. Say you could not verify all products and did not start the import. For actual conflicting rows in the file, show their numbers, key and values and ask which to use in the user’s language. For example, "Rows 5 and 8 list different prices for A2, 100 and 120. Which price should I use?" Keep snapshots, links and paging details internal. This read never authorizes changes.

1. Read the whole source. For a native Excel update read the sheets and range chosen for import. Make one table: a row is a future product. Leave out the titles of sections, the totals, the empty rows and columns; a title above a group is the section of the rows under it. A cell with several properties written together (a model, a size, a color) goes to several columns. Keep one row per product variant (size, color, version), with its own name. Join multiple files by a shared identifier, never by row order. Resolve ambiguous joins before taking values from them.
2. Tell the user how you understood the columns ("Item No. is the supplier article, Net dealer price is the purchase price") and the rules they gave. Check for renamed supplier columns before proposing new ones.
   - Identify products independently by their keys. Compare candidate columns by role from get_catalog, compatible type and non-empty examples on the same products. Ignore row and column order. A header alone cannot establish the purpose of a column. Verify even exact matches. A supplier's "Title" may contain product names while the catalog's "Title" contains descriptions. Check the main name against unchanged examples before accepting the suggestion.
   - Keep an unambiguous approved field ID across reordering and repeat imports. If a saved target disappears or a name alone matches several fields, stop automatic selection. Recheck the evidence and ask only about unresolved assignments. Leave the saved profile intact.
   - Some values may have changed. Use unchanged examples on other matched products to distinguish similar columns, such as a full name and a short name. Explain which examples support the mapping. A difference in the value being updated does not by itself rule out the column.
   - If several targets fit, the role conflicts with the values or evidence is weak, show the alternatives or missing evidence and wait for a decision. Never create or merge columns to resolve uncertainty. For a clear match, reuse the existing field and follow the supplier header rules in references/columns.md.
3. Match the rows with this snapshot with a script on the CSV, not by reading it in the chat. A matching key creates a group of candidates, not a final pair. The snapshot uses catalog labels. Read its actual CSV header, including any marks for reserved names such as productId, section and imageCount. Read roles with get_catalog (role vendorCode is the code of the product, name — the name, description and longDescription — the texts). Follow the user's matching order and conditions using original values. For example, if the user asks to compare brand, model and description only when the article is missing, use that fallback only for rows without an article. By default, find candidates by the exact code; the same code without case, spaces, dashes and look-alike Cyrillic and Latin letters; then the name, the texts and other common columns.
   - For every candidate compare all shared non-empty data from the file and catalog, including explicit facts in the name and texts. Exclude the value being updated when deciding product identity. Compare it only after establishing the pair. A missing value is unknown, not a match or a contradiction. Any contradiction makes the pair doubtful. Do not assume that any kind of difference is irrelevant; only the user can say that it does not change the imported value.
   - Accept a pair without a question only when one exact candidate remains, the source key is not repeated, and no data contradicts the pair. Ask if several candidates remain, even if they look identical.
   - Several products of the catalog may take the value of one row only if they differ by an attribute that the file does not state and the user said that this attribute does not change the value; otherwise ask, once for an attribute and not for each product.
   - When several rows of the file have the same key, the key does not choose the row: compare every attribute that each row states with each product, and propose the row that fits each product and ask the user to confirm the choice.
   - If no existing catalog key can target only the approved products, skip the affected rows and explain why. You can offer a separate task to add and fill a unique key (create_field). Do not do that without the user agreeing to the separate change.
4. Ask about likeness, contradictory data, several candidates and repeated source keys. Show the source row, candidate products, the matching and differing attributes, and the current and proposed values. Group cases only when the same decision applies. The user can confirm the pair or ask to skip it. Report an explicit skip without asking again. Use a threshold only if the user specifies one. Label percentages as agent estimates. Show all matches strictly below the requested threshold and all ambiguous or contradictory matches at any score. A high score never resolves ambiguity.
5. Before preview_import tell the user in simple words: which products change and from what to what (all of them for a short file, examples for a long one); how many rows matched by the exact key, by likeness (confirmed, not confirmed), how many are new, how many are skipped and why, the duplicates inside the file, the products of the catalog that are not in the file; and the problems of the file with an offer ("rows 384–400 have no currency, the others look like USD: apply USD?"), never an error text. When the full comparison fits comfortably in chat, show it as a table. Include the product key, affected column, old and proposed values and decision for every row. Mark unchanged rows. No attachment is needed unless requested. For large files, show totals and examples in chat and attach a full CSV. Include the source row, product, matching method, old and proposed values, decision and shared question number for grouped cases. Parse the CSV before sharing and verify every row has the same width as the header, including trailing empty cells. Count source rows for the matching report. Send matchReport for each forecast and for a full preview that changes sections. Count rows in the original selection before filtering or expanding them. If the key or selection changes, redo the comparison. Also list every row used for several products and every key repeated in the file, with the difference or chosen row and whether the user confirmed it.
6. Prepare the import file. Reuse the original Excel only if the selected sheets and range contain exactly the agreed rows, keys and final values. When only names or units change, prepare a corrected copy even if the keys and rows stay the same. If selection cannot express the plan, prepare an Excel file that preserves the layout or use XML for section paths. Use XML with field currencies for prices, XML for a PDF, and CSV for other flat data. Use current catalog key values and only the values that change. The service skips rows whose key matches several catalog products. Even if the user approves several products for one row, prepare a separate entry with a unique key for each approved product. If this is impossible, skip the row and explain why. Distinguish these cases from repeated rows in the source file. Get separate approval for the final preview before writing. Before asking to add new products, verify the mapping of their names to the catalog column with the name role. Leave out unnamed new rows, report them as skipped, and ask about adding only the eligible rows (addNew). Never make up a value. Omit a missing price from the XML.

## Forecast mapping

Compare each requested change with the actual mapping on every forecast, including after a replacement or a decision to add products. For two price columns with the same name, use the destination ID with the agreed currency. An unassigned suggestion can have a clear destination. If the choice is unique, map it yourself. Confirm that the summary shows the intended key, source, destination label, role, type and currency. Use matching product keys from the snapshot for examples. A sample in the summary can be outside the file. Counts alone cannot confirm a price change. For a missing or wrong mapping, correct the settings on the same preview and forecast again. Ask only if the destination remains ambiguous. Leave prices out when the user wants to change other fields only.

Use the source key from setup for the current file and the destination field ID from the catalog. For example, if the XML source key is `param[col-sku]` and the catalog's SKU field ID is `sku`, include the key alongside the value being updated:

```json
{
  "keyFieldId": "sku",
  "mapping": [
    {"column": "param[col-sku]", "fieldId": "sku"},
    {"column": "param[col-stock]", "fieldId": "stock"}
  ]
}
```

## matchReport

Every number of the side of the file is counted in rows of the file of the user, not in products of the catalog and not in rows of the prepared import file. Each row of the file of the user is in exactly one of exact, fuzzyConfirmed, fuzzySkipped, newRows, skippedRows, so they add up to sourceRows. Count unmatched rows eligible to add in newRows and rows that cannot be added for lack of a name in skippedRows. catalogOnly is counted in products of the catalog.

Example: the file of the user has 234 rows with a product; 150 have the key of a product (one of them gives its value to three products, 60 do not change the value: all count), 8 were matched by likeness and confirmed, 10 look alike and are not decided, 22 have no product in the catalog, 44 have no value or are discontinued: sourceRows 234, exact 150, fuzzyConfirmed 8, fuzzySkipped 10, newRows 22, skippedRows 44.

For every file forecast include `matchReport.exclusions` if fuzzySkipped or skippedRows is positive. Give one entry per excluded source row. Each `row` label must be unique across both groups. Keep the original key or name. For repeats append the original row number and, for Excel, the sheet name. Preserve these labels when filtering, sorting or converting the file. Set `group` to `fuzzySkipped` or `skippedRows` and give a short factual `reason` in the user's language. Omit the list or send [] if both counts are zero. A new row awaiting permission to add stays in newRows. Do not report it as an exclusion.

If the user skips both conflicting rows for D, record D once in `manyRowsOneKey` with `rows: 2` and the decision to skip both. Count two rows in `fuzzySkipped`. Include two exclusions even if their reasons match:

```json
[
  {"row":"D (row 199)","group":"fuzzySkipped","reason":"Conflicting prices for D"},
  {"row":"D (row 200)","group":"fuzzySkipped","reason":"Conflicting prices for D"}
]
```

For example, original rows A, B, C, B? and X give this report if the user chose both A1 and A2 for A, B matches exactly, C is new, B? is ambiguous and X was excluded on request.

```json
{
  "sourceRows": 5, "exact": 2, "fuzzyConfirmed": 0, "fuzzySkipped": 1,
  "newRows": 1, "skippedRows": 1, "catalogOnly": 2,
  "oneRowManyProducts": [{"row":"A","products":2,"differ":"SKU","userSaid":true}],
  "manyRowsOneKey": [],
  "exclusions": [
    {"row":"B?","group":"fuzzySkipped","reason":"Ambiguous match"},
    {"row":"X","group":"skippedRows","reason":"Excluded at your request"}
  ]
}
```

Explain that three original rows produced four entries A1, A2, B and C. Keep both explanations when C changes from a candidate to a planned addition. The service sees only the prepared file. Never add pre-filtered exclusions to its skipped row count.

Always give the following two lists, `[]` when there are none:

- `oneRowManyProducts`: each row whose value goes to more than one product; the row, number of products, every difference found in the file and catalog data, and whether the user confirmed applying the row to all of them. Use an empty difference only when none was found; no kind of attribute is harmless by default. Several candidates still need confirmation when the difference is empty.
- `manyRowsOneKey`: each key that occurs in more than one row; the key, number of rows, which row was chosen for which product and why, and whether the user confirmed the choice.

Leave out unresolved, declined and unaddressable choices, including one source row for several products and repeated keys. Show why each affected row was left out and count those rows in `fuzzySkipped`. If the user already asked to skip a row, do not ask again. Preview the file again when the set of changes changes.
