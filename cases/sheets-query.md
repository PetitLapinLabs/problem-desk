[Problem Desk](../README.md) / Spreadsheets

# Google Sheets QUERY dropped an order

**[Check your IDs before and after import](https://petitlapinlabs.github.io/problem-desk/checks/ids/)** · No sign-in or upload. Use anonymized examples only.

**Google-documented behavior.** The following is a check to run in Sheets, not a measured result from the app.

## Reproduce in a blank sheet

Type these into A1:B4. Leave A2 and A3 as actual numbers; A4 is text. In a locale using commas between function arguments, put the first formula in D1 and the second in G1.

| order_id | units |
|---|---:|
| 101 | 1 |
| 102 | 2 |
| X103 | 3 |

```text
=QUERY(A1:B4,"select A,B where A is not null",1)
=FILTER(A2:B4,A2:A4<>"")
```

**Expected:** QUERY infers a numeric column from the two numeric values, treats the minority text as null and removes the X103 row. FILTER is a control for the narrow task of keeping nonblank IDs. All three rows should survive in that result. Compare data rows, not headers.

## Fix

When IDs represent names rather than quantities, format the entire ID column as plain text **before** entering or importing the original values. Confirm each type with `=ISTEXT(A2)` and fill down. Run the same query again. It should return three records totaling six units, including X103.

If your only requirement is a nonblank filter, the second formula is a simpler alternative. It is not a substitute for grouped queries or aggregation. Check headers and locale separators if you get a parse error rather than a missing row.

[Google: QUERY type inference](https://support.google.com/docs/answer/3093343?hl=en) · [Google: FILTER](https://support.google.com/docs/answer/3093197?hl=en)
