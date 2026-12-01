# Groups, options and products

## Catalog and custom products

- A catalog product keeps its catalog identity. Find it first; adding it to a proposal does not change the catalog.
- When the same name or article exists in several catalogs, use the catalog named by the user. If none was named, ask which product they mean.
- A custom product lives only in the proposal. Use the name and unit price the user gives or that you verify on their product page. For a supplier link, complete the checks below before asking for missing details.
- A bad image link does not remove a product: report that the product was added without the picture.
- A picture the user attached to the chat is added to a product with add_offer_product_image, only when the file is really attached. If the assistant has no attached file, ask for a link to the picture and use the link instead. Add to the product the user names, after reading the proposal.
- To remove a picture, read the proposal first: the pictures of a product have ids there. Remove only the picture the user points at, by delete_offer_product_image, and say that it cannot be brought back. The order of pictures cannot be changed.
- A failed product does not cancel the other products. Report every item in `notAdded` with its reason.

## Read a supplier page

1. Use the exact source address, including variant parameters. For an addition check the product name and variant, full price per unit, currency, specifications and product pictures. For a refresh check the same variant and the fields being compared with the proposal.
2. If a text extract omits a needed field or leaves its meaning unclear, open the same page in a browser before asking the user or skipping that field. Inspect the selected variant's purchase panel, expand its specifications or open its gallery as needed. Check that the price belongs to that variant and unit. Exclude monthly payments, crossed-out prices, accessory prices and amounts marked "from".
3. For each needed field, use a value you verified, record an explicit supplier statement such as "price on request", or report that the field could not be verified and why. If you cannot open the full page, say which details you could not check. Never turn an unknown price into zero.

## Add a product from a supplier page

1. Complete the supplier page checks above. Ask for the missing detail before creating a line if its identity, variant, exact unit price or currency remains unclear or the supplier quotes on request. If currencies differ, ask for the price to enter in the proposal currency.
2. Include the original page address in `url`, with any variant parameters intact. Write a short summary in `description`. When the page provides verified details, also fill `longDescription` in the same addition. Include the relevant features, specifications, operating conditions and contents of the selected variant that the source supports. If the page provides only a name and a price, report the missing details. Include only pictures of the selected product in `imageUrls`. If optional details or pictures could not be verified, add the product using the confirmed details and tell the user what was omitted and why. The user can also add a manual product without a source link.
3. Add the custom product directly to the requested proposal group. The service checks the source on the new line before attaching pictures. If the source was not verified, read that line by its returned id and correct only what is missing using update_offer. Read back the exact source and check both descriptions you supplied on the same line before reporting success. If a supplied description is missing, correct that field on the existing line and check again. If there is no returned id and creation is uncertain, read the proposal; never recreate the line or identify it by name alone. Report any unresolved source and failed pictures; preserve pictures already attached.

## Groups

- One ordinary list: use one unnamed group, or name it only when the user gives a name.
- Several sections, rooms or stages: create ordered `groups`.
- Use a customer-visible group comment only when the user provides it.
- Do not send both `groups` and the top-level products or group name.
- Up to 20 groups and 50 products may be sent in one call. Do not silently drop the rest.

## Options

- `GENERAL`: all products count in the group total.
- `ALTERNATIVE`: the products are variants. Only the selected variant and its set count; when none is selected, the service uses its own default.
- Change `selectedItemId` only to a product of that same group.
- Use the total returned by the proposal. Products with `inTotal: false` do not count.
- To make a group of options, create or change a group with type `ALTERNATIVE`. To choose the variant, set `selectedItemId` to the product the user named (the main product of a set chooses the whole set). Tell the user which variant counts in the total.

## Sets

- Products with the same `bundleId` are one set; the first of them (`mainOfSet`) is its main product. A set is chosen and counted as a whole in a group of options.
- To take a set apart, give its `bundleId` in `disbandBundles`: the products stay in the offer as separate ones.
- To delete a set with all its products, give its `bundleId` in `removeBundles`. It cannot be undone: tell the user the main product and how many products go, and wait for a clear yes.
- A set to delete cannot have its products changed, removed or in a group to delete in the same call.
- To build a set, give the main product and the products to add in `makeSets`; they go right after the main one in the order given. A product that is the main one of another set brings its whole set. To change the main product of a set, give the product in `makeMain` (it must be in a set and not be the main one).
- After building or changing a set, read the offer again and check the order and the total.

## Order

- To move a product to another group or to a place in its group, use `moveProducts` with the group and a place counted from 1 among the other products of that group. The main product of a set moves the whole set; any other product of a set leaves its set: say so before moving it. Place 1 in a group of options makes that variant (or set) the main one.
- To change the order of groups, use `moveGroups` with the place among the groups, counted from 1; it is done after the other changes.
- Do not move a product in the same call in which it is changed, removed, or put in a set. After moving, read the offer again and check the order.

## Changes

- Read the proposal immediately before a change. Product and group ids are valid only inside that proposal.
- A new group is added after existing groups.
- New products go to the group the user named. Without one, use the first ordinary group, not an options group.
- An empty name or comment clears it. Omit a field to preserve it.
- Adding an image keeps existing images; it does not replace them.

## Refresh products from their sources

1. Read the proposal. For a named line, use only that line; resolve identical names by group or variant. For the whole proposal, omit the selection. Call preview_offer_product_refresh without findings first.
2. Follow the source assigned to each line. A live catalog product always uses its catalog. A line whose parent was removed, or a custom line, may have a supplier link. If the link is missing or the relationship is unknown, report the reason. Never substitute a website for a failed catalog read.
3. Read only the supplier pages requested in the preview. Follow the supplier page checks above, including the browser check for missing or ambiguous fields. Return each exact source link and revision. Return the verified unit price and currency even when they match the proposal. If either cannot be verified, include the field and reason in `skippedFields`. Send exact text corrections only for facts that changed. Preserve manager wording and formatting. A rewrite by the supplier or an omitted detail is insufficient evidence. For an inaccessible source or wrong model, report the reason in `unavailable`. When only individual fields remain uncertain or are on request, list them with reasons in `skippedFields`, keep their current values and continue with verified fields.
4. Call the preview again with the same selection and the verified findings. Show all supported differences and skipped fields. Explain catalog resets can overwrite local edits; show any uncertain price effect, including both currencies if available. When nothing would change, report it and stop.
5. Wait for explicit agreement to that itemized summary. On agreement call commit_offer_product_refresh once with the code. On changed terms or stale data make a new preview and obtain fresh agreement. Never replay a preview using update_offer. After a partial or uncertain outcome, read the proposal and report what is verified. Recheck remaining changes in a fresh preview.
6. Once all confirmed updates are verified, read the new total and offer to publish the updated proposal. If it was already published, tell the user that the customer still sees the previous version. Follow the publication workflow with a separate preview and confirmation.

## Deleting

- Delete only a group, set or product the user named. Use `removeProducts` for products, `removeBundles` for sets and `removeGroups` for groups.
- Deleting a group deletes all its products too, and it cannot be undone. Before it, tell the user the group name and how many products it holds, and wait for a clear yes.
- A group to delete cannot get products or changes in the same call. To add products and delete groups together, give `groupId` of a group that stays.
- After the change, read the returned proposal and report what is gone and the new total.
