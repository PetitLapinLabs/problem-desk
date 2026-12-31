# Did my IDs survive?

[Open the checker](https://petitlapinlabs.github.io/problem-desk/checks/ids/) · [Back to Problem Desk](../../README.md)

An order import can have the right number of rows and still contain the wrong orders. This tool checks **how many times each exact ID appears**, even if the file was sorted.

## Two checks you can run

1. Press **Try example**. The original has five rows; the result has four. Two occurrences are missing: `00123` and one copy of `A17`. There is one extra value, `123`. The checker does not assume the two similar-looking IDs are the same order.
2. Paste the following columns separately. Each has four rows. Do not include headings.

**Before**

```text
A-17
A-17
00123
X9
```

**After**

```text
X9
A-17
123
A-17
```

Press **Check IDs**. Expect one missing occurrence and one addition. Now change `123` back to `00123`. The values and counts should match, despite the new order. A leading-zero warning can remain: a warning is not a detected change.

## Scope

- Paste one plain-text column, not a CSV or workbook. Tabs are rejected. Spaces, case and duplicate counts matter. One final line break is ignored. To test a completely empty result, check **Compare After, even if empty**.
- With only **Before**, you get hints about formats that may change. The checker does not inspect spreadsheet cell types, determine which app caused a difference or restore data.
- Row order is ignored. A match **cannot** prove that IDs still belong to the correct customers, amounts or rows. For that, compare record pairs against a trusted key.
- Up to 10,000 rows, 200,000 characters per column and 500 per row. Totals include every difference; the view lists the first 30. First-row numbers identify the first appearance of each value, not necessarily the lost row.
- Use invented or anonymized samples. All comparison logic runs in the browser. Download just [index.html](index.html) and open it offline to avoid a network connection. No dependencies or accounts.

## Reproduce

From the repository root, run `node checks/ids/test.js` with modern Node. It extracts the comparison function from the delivered HTML and checks it directly. The test does not automate Excel or Google Sheets.

[Excel import guide](../../cases/excel-import.md) · [Sheets QUERY guide](../../cases/sheets-query.md) · [JSON precision guide](../../cases/json-ids.md)
