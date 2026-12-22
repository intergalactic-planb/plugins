# Hard sources: a PDF, a site, a text, a messy Excel, several files

The import takes only files: Excel (.xlsx, .xls), CSV (.csv) and XML (.xml, including existing YML feeds). Prepare one XML file for a PDF, any mapped price, or sections from a source you need to reshape. Other flat sources can use CSV. Many products for a new catalog always go through one file and one import, never by create_catalog, create_field and create_products one by one.

## Read the source

- Read it with your own tools: a PDF with your tool that reads files, as it is; a site in the browser, all its pages and sections. Do not look for, check or install programs for PDF.
- A PDF of up to 10 pages: read the whole file at once, without a range of pages: a range of pages needs a program that may be missing. A longer PDF: read it in ranges of up to 10 pages; if that fails, ask the user to paste the text or send an Excel file.
- A site whose products appear only after the page runs its scripts (the HTML has no products): open it in the browser and go through every category and product page. No browser: say so and ask for a browser, an export of the products or their text. Never guess addresses of the site.
- Take only the products. Leave out the header of the document, the titles of sections (they become sections), the totals, notes like "with VAT".
- For an original Excel update with sections, read the selected sheets and the data range yourself. Give the same selection for matching and the preview. Set `excel.sheets` to `first`, `all`, or `exceptFirst`. The default is all sheets, including for section changes. Show the choice before confirmation. For explicit bounds give inclusive, one-based `excel.range` and omit its last row to read to the end.
- The importer uses the keys and rows in the workbook. If the selected sheets and range contain excluded rows or need different keys or values, prepare a corrected workbook with its layout or prepare XML with the agreed paths, keys and values. Prepare XML for mapped prices. Use a fresh preview after any change.
- Several files with a common identifier (a price list and a list of descriptions): read every file, join them by the identifier, one row a product.

## One product at a time

- Keep product names exactly as written unless the user requests a format. Preserve mixed Latin and Cyrillic letters, spaces and dashes in unchanged parts. Build formatted names from known source values. Ask if a required part is missing or ambiguous.
- Keep source units unless the user requests a conversion. Convert from a known unit to a compatible one just once. For example, 1500 W becomes 1.5 kW. Keep values already in kW unchanged when kW is the target. Ask about unknown or incompatible units.
- The price is the number only, with a dot (12,50 → 12.50). Never make it up.
- For a new catalog, ask which currency to use if the choice is unclear. If the requested currency is refused, list the available choices from the refusal and wait for the user to pick one. Call import_to_new_catalog again, show the revised table with its new summary and wait for a separate yes to it before commit_import. Keep every amount and its supported source currency. For an unsupported price column currency, follow references/columns.md before preparing the preview.
- The characteristics that most products have are columns of the kind text (a size, a material, a weight…); the ones of one product go into the description.
- Pictures: a site gives them — a column of the kind list with the full addresses of the pictures of the product (https://…, as the page shows them, not made up); several in one cell are separated by ; (put such a cell in double quotes). A PDF gives none.
- Never add a column that no source has.

## Prepared XML for prices

Use UTF-8 and put the XML declaration at the start. Use the chosen catalog currency in the import request and the currency of each money column on its own field. The example has an EUR catalog with an EUR main price and a separate CHF column.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<export>
  <name>Supplier catalog</name>
  <categories>
    <category id="1">Gates</category>
    <category id="2" parentId="1">Sliding</category>
  </categories>
  <fields>
    <field id="col-name" name="Name" type="string"/>
    <field id="col-sku" name="SKU" type="string"/>
    <field id="col-price" name="Price" type="money" currencyId="EUR"/>
    <field id="col-wholesale" name="Wholesale" type="money" currencyId="CHF"/>
  </fields>
  <tags>
    <tag id="col-name">name</tag>
    <tag id="col-sku">vendorCode</tag>
    <tag id="col-price">price</tag>
  </tags>
  <offers>
    <offer id="G-100">
      <categoryId>2</categoryId>
      <param name="col-name">Sliding gate 4 m</param>
      <param name="col-sku">G-100</param>
      <param name="col-price">1250.00</param>
      <param name="col-wholesale">125.50</param>
    </offer>
  </offers>
</export>
```

- Put the catalog name first. For an update use the current catalog name and omit `<tags>` so existing roles are kept.
- Define every mapped column before the offers. Use a distinct ID starting with `col-` followed by lowercase letters, digits or hyphens. For updates use the exact sourceKey returned by setup for each field (for example, param[col-sku]). For a new catalog use the field ID. Types in the XML are string, money, number and list. For a new catalog, add tags for the agreed roles of the name, main price, code and image fields when present.
- Write currency codes only on the money field definitions. Write only decimal amounts in the price params.
- If the user asks to exclude rows without a price, omit the entire row before matching. This prevents both updating any part of an existing product and adding a new one. Report the reason. Otherwise keep the row and omit the missing price param. An empty numeric param clears the current value on update. Never send an empty param for an unknown price.
- An explicit zero passes the missing-price filter. Show new products priced at zero and any changes from a nonzero price to zero before approval. Ask about unreadable prices instead of treating them as missing or zero.
- For pictures, use a list field and one param with the complete link per picture. A PDF gives no pictures. Escape XML characters in names and values.
- A flat file omits the categories and category IDs. With sections, use numeric category IDs and reference only listed categories in the offers.

## Section changes in an existing catalog

- Compare the full paths from the file with the catalog before preparing XML. Use exact section names under the same parent, as in the snapshot (for example, "Gates / Sliding"). Check differences in spelling, spaces and case so they do not create a second section by mistake.
- Send snapshotId on every forecast, including keep. Use keep to retain existing memberships. For a change send the selected mode and sectionReport on the same forecast as the values. Give moved as the count of existing products changing sections and newSections as the full missing paths. Plain is only for an explicit request to import XML or Excel without sections. Imported products go to the root and lose all previous memberships. Give an empty list of new paths. Move for XML or sheets for original Excel replace the old memberships with the confirmed paths. Products without a section go to the root. Add for XML can add a membership to a section that exists.
- For XML move without adding products, missing paths can prevent the move. Ask whether to create them separately or exclude those rows. Never enable additions just to create sections. In add mode without new products the import skips missing assignments. With new products it may create those paths, so resolve the paths separately or exclude the affected rows. Removing the last assignment would add the product to the root. Only use the root if the user approves it. Show the missing full paths and affected products in the preview summary. Count each product gaining an existing section once. If the user explicitly asks to create missing sections, do so and prepare a fresh preview.
- When Import reads tables from several selected Excel sheets, their names are top-level sections. When it reads one such sheet, use an existing top-level section with that name if present. Otherwise start at the root. A prepared forecast can lose section headings. For merged cells or grouped rows in the selected data, verify the paths, make XML with explicit categories and replace the file on the same previewId before forecasting with move. Show the interpreted paths. When the import only updates existing products and a target path is missing, ask whether to create the section separately or leave the affected rows out of the section import. After a decision, take a fresh snapshot and preview. Add products only if the user separately agreed to that.
- Before approval show the selected Excel sheets and range, affected products, section changes, new paths, skipped assignments and products that go to the root. Give the count and missing paths with move, add, plain and sheets.

## Then

1. Use the latest prepared XML or CSV for the preview. Keep the original source intact. For a correction before approval, rebuild the file with all active decisions. Reuse the same previewId with replaceFile: true for the revised source. Follow section 2 for a new catalog or step 6 of section 3 for an update. If the original is unavailable, ask for it before reconstructing missing values. For a native Excel update, use the workbook and the sheet selection that you showed in the preview.
2. Show the user the rows (all of them up to 30, else the first ones) with their sections, what is missing (no price…) and the currency (of the catalog, and of the workspace when it is another one). If the user corrects something, show the rows again.
3. A new catalog from PDF: import_to_new_catalog with the name of the source and .xml as fileName (supplier-catalog.xml) and the whole XML in fileText. It changes nothing and gives a summary and a code. Show the summary with the rows and wait for a yes; then commit_import with the code starts the import at once.
4. An update from PDF: match the rows with the catalog first, then make XML for the import with the key of the catalog and only the values that change. Use the disk or text path in section 4 of the import skill.

## A link from the user

- A link to a file: download and read it first. For price imports, send the prepared XML in fileText or by the upload command. For CSV, Excel or XML updates, including changes to sections, pass fileUrl only if the file needs no edits and no prices are mapped. The service downloads it before confirmation. Keep previewId for the forecast. For a new catalog, use a direct link only for an unmodified file without mapped prices. The preview checks the type. Explain that the service fetches the current file at launch. A change of URL requires a revised preview of the same plan and a new yes.
- If a PHP link returns an XML or YML feed, use an `.xml` filename and keep the original source URL.
- Wait for a running download to finish. If it times out, tell the user that the file did not finish downloading in time and offer to use the file as an attachment.
- For a page or site, read the pages and prepare XML for prices or sections, or CSV for other flat data. Send the prepared file as described in section 4 of the import skill.
- You can not download it (no network): ask the user to attach the file.
