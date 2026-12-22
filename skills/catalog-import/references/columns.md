# Columns, roles and currency

## Which columns to take (a new catalog)

- Give the columns the names the user wants; otherwise the names of the file, in its language. Never translate them: the examples here are in English only for the example.
- A cell with several properties goes to several columns, one property each (a split column is named by the property: power, voltage, material, in the language of the file).
- The columns of a catalog are limited by the tariff (get_connection_info: limits.perCatalog.fields). From a file with many fields take the main ones and show the set before the import. Keep the code or id that finds the products again: the next updates need it.
- Kinds: money for prices, number for counts (stock), list for links to pictures, text for the rest.
- For a CSV or Excel update, a blank mapped numeric cell clears the value. An unmapped column stays unchanged. An explicit zero writes 0. Before the yes, name the products and columns and explain any cleared values and explicit zeros. If the price of a new product must remain unset, use XML and omit `<price>`.

## Roles

Set the agreed roles explicitly in the prepared XML of a new catalog, using references/sources.md. Existing catalogs keep their roles. When the source has several candidates for one role:

- name the main price plainly, in the language of the file ("Price" for an English file);
- name the other prices without the word "price" in any language: "Wholesale", "Purchase";
- make only one column look like the code, the name or another role;
- a price in another currency is the same price: after the import it gets the same name as that price (see below).

After the import read the columns with get_catalog. If the price, the code or the name has no role, or has it on another column, tell the user which column currently holds the role and which should get it. Ask separately and wait for a yes before changing a role with update_catalog.

## The key of an update

- Start with the column with the vendorCode role. If the file has no such column, try the column with the name role and tell the user the match is by exact name.
- Before writing, verify that the actual catalog key reaches only the approved products. If several products share a code or name, use an existing unique catalog key for each approved product. A shared key cannot update them. If no such key is usable, leave the row out and report why. See references/matching.md.

## Repeated text names

Use the exact labels from get_catalog for snapshot selection. Generated numbers start at (1), apply across the catalog and skip literal names. A section may show only "Title (3)". Never infer a role from the number or strip a number or currency. A displayed suffix alone gives no evidence of a supplier rename.

For two columns labelled "Title (1)" and "Title (2)", show the intended label, role and an example for a matching product. If the user chose the description, preserve that target even when the other column holds the main name. When the assignment is clear, keep both names without asking to rename. Send the chosen ID in the import mapping. Never put a generated label in a column name or change a saved profile to resolve a conflict.

## Changed supplier headers during an update

- When the same column has a new supplier header, show the original header, the current column label and why they match. Offer to keep the current name or rename the existing column, even if no product values need updating. Respect earlier decisions. Skip the offer if the names already agree.
- If another column uses the proposed name, explain its purpose. Offer to keep the existing name or choose a free one. Wait for a decision. Never move, rename or overwrite another column to free a name. Treat the proposed name as literal. Never derive it from a display label.
- Ask only about the unresolved header choice first. Mapping a column does not authorize renaming it or starting an import. Explain before asking that a rename takes effect immediately across the catalog and will remain if the import is cancelled. If the user keeps the name, retain the field ID and name. "Keep the name and use that column" settles this choice only. Show the final plan and wait for separate import approval if product or section changes remain.
- With explicit agreement, read get_catalog again. Verify the target ID, current label, role, type and name availability. For a free name, send only fieldId and the agreed name in one fields entry of update_catalog. Keep the role, currency and section assignments.
- Only for an explicit request to share a text name, explain the ambiguity. Show the target and every existing holder by label and role or example. Confirm the target and the entire set. All must be editable text columns. Read get_catalog again and verify the agreed IDs. Rename the target alone, adding sameNameFieldIds to that fields entry with every other agreed holder ID exactly once, excluding the target. If the set is unclear or has changed, stop and review it with the user. Recheck any refusal before retrying. Never silently extend consent.
- Read get_catalog and start get_catalog_snapshot again with offset 0 and no snapshotId. Verify the column count, agreed name, new labels by ID, types, roles, section availability and product values by key, including the other holders. If the result is uncertain, check the current state before any retry. Stop and explain unresolved or unexpected differences. Never undo a rename on import cancellation.
- Return to the update revision steps. A rename never approves an import. Never use an earlier confirmation. These steps do not change the agreed final naming of temporary price columns in a new catalog.

## The currency of a new catalog

- The file clearly states one currency (€, EUR, $, £, a currency word… at the prices or in the header): give it as "currency".
- It states none: the currency of the workspace (get_connection_info, read it always).
- Several currencies, or a doubt (the prices look like another currency): ask which one is the currency of the catalog.
- The user names another one: take it.
- Before the yes tell the user the currency of the catalog, and when it is not the one of the workspace, both ("the catalog will be in GBP, the workspace is in EUR").
- Not every currency is allowed. If the requested catalog currency is refused, tell the user, list the choices in the refusal, and ask which to use. Wait for the answer, call import_to_new_catalog again and show the revised table with its new summary for a separate yes (an earlier yes does not count). Do not choose the workspace currency or start an import while waiting. If the list is unavailable, explain that the catalog cannot be created now.
- The requested catalog currency can differ from the prices in the source. A chosen catalog currency is technical for amounts outside it. Use an explicit field definition for the main price, just as for any other price column. Keep amounts and supported source currencies as below. Change an unsupported currency only after the user has chosen its replacement.

## Check currencies before creating a catalog or price column

- Call list_supported_currencies before checking currencies. Use this list for the new catalog and every new price column, including columns from native exports. Compare the source currencies after normalizing old or alternative codes to the current code, such as BYB or BYR to BYN and RMB to CNY.
- If a new price column has an unsupported currency, name the column and its source currency. Ask which supported currency to use and say that the numbers in the column will stay the same. Wait for the choice before starting the import or creating the column. Do not assume the catalog or workspace currency is the choice. If the list is empty, tell the user the service has no configured currencies and wait.
- After the choice prepare the XML with the agreed currency in the field definition. Keep the numbers unchanged. Call the preview again (import_to_new_catalog or preview_import). If a new catalog plan already has a previewId, send it with replaceFile: true, the source and the complete revised settings. Show the affected columns, source and replacement currencies, and the same amounts with its new summary. Wait for a separate yes to it before writing (an earlier yes does not count).
- Do not look up currency pairs or recalculate amounts for this replacement.
- When adding a money column by hand in an existing catalog, its initial currency is the catalog currency. If the catalog currency is unavailable, explain that the column cannot be added this way and wait.

## Explicit currency conversion during an update

- Keep source amounts and currencies unless the user asks for conversion or agrees to a code replacement as described above. A replacement keeps the amount. For conversion, verify the source currency and a writable money column in the target currency. If either is unclear or unavailable, pause and ask only about that issue. Keep the other decisions. Do not create a calculated column.
- A calculated column and its base column alone do not reveal the formula. A matching currency pair or matching sample prices do not prove how it works. If the formula is unavailable, label any conversion as your own calculation. Do not promise that changing the base price will give that result. Leave the base price unchanged unless the user explicitly agrees to change it.
- For an existing catalog rate, read get_currency_rates. Check both directions. Use the positive effective rate for BANK or FIXED. For FIXED, show any bank reference separately. Report a missing pair only when the list is complete. If the pair is missing or the rate cannot be verified, explain why and wait. Never substitute a quote, create a pair or change a shared rate for the import.
- Convert each original amount once using decimal arithmetic. Multiply in the stored direction (1 USD = 0.90 EUR gives 100 USD × 0.90 = 90 EUR). Divide in the opposite direction (1 EUR = 1.25 USD gives 100 USD ÷ 1.25 = 80 EUR). Do not round an intermediate rate. Leave amounts already in the target currency unchanged.
- Round the converted result once to two decimal places before writing XML. At an exact tie choose the higher value (0.045 → 0.05, -0.045 → -0.04). Check every result and the field currency against the plan. Show the source amounts, rate, direction and results before approval.

## The currency of a money column

- Read the source currency from its header, cell format, or XML markers. Ask if it is unclear. Prepare XML with the chosen currency in the definition of each money field (references/sources.md). Use a separate field for each kind of price and currency. Put numbers in the offers and leave out missing prices.
- Keep names in the language of the file. A price in another currency can have the same final name, for example "Price" in EUR and "Price" in CHF. A different kind of price keeps its own name, for example "Wholesale". If the price kind or main currency is unclear, ask before the yes.
- Keep the plain name for the main source currency of a price kind. Give an additional currency of that same price a temporary distinct name, for example "Price CHF". Use a separate field ID and an explicit currency. After success rename it to the final name agreed in the preview, then check the amounts and currencies. Ask separately before correcting a role.
- When two columns have one name, the tools show them with the currency: "Price (GBP)", "Price (USD)" (a column in the catalog currency keeps the plain name). Use the exact returned labels, which may include extra numbers to avoid collisions. Check the currency property independently. To the user say "Price" in USD, never "Price (USD)" or "Price USD", and do not rename again.
- Before the yes the table shows the final names and currencies, not the temporary name: "Price" — GBP, "Price" — USD. Tell the user plainly which products have a price only in another currency and where it goes: "all prices are in pounds; these products have a price only in dollars, so it is in a separate column 'Price' in USD".
- For an update without conversion, put the price in the column of the same name in its currency (other tools show it as "Price (USD)"). The catalog has none: add it before the import (create_field, then update_catalog for its currency and name) after the user's yes.
- Import prices from CSV, Excel, XML, attachments or links through prepared XML. The prepared price must use the currency of its destination column. If they differ, resolve the destination or the replacement with the user before the preview.
