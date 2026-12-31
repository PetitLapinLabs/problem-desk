[Problem Desk](../README.md) / Spreadsheets

# Excel changed an order code

**[Check your IDs before and after import](https://petitlapinlabs.github.io/problem-desk/checks/ids/)** · No sign-in or upload. Use anonymized examples only.

**Microsoft-documented behavior.** Not independently run in Excel. Conversion depends on the version, locale and import settings.

1. Download the [synthetic CSV](../fixtures/order-codes.csv). Keep one unchanged copy in a text editor.
2. Open a second copy in Excel using your usual workflow. Compare the four identifiers, not just the row count.
3. Watch for `00123` becoming `123`, a long ID losing digits, `123E5` becoming a number or `JAN1` becoming a date. None is a quantity in this example.

## Preserve the original field

Import again **from the unmodified source** via **Data → From Text/CSV**. Choose the transform or edit option and set the identifier column to Text **before** any numeric or date conversion. In Power Query inspect Applied Steps: remove or replace an earlier automatic type change if it already converted the IDs. Leave the quantity column numeric.

Recent Excel versions also offer Automatic Data Conversion preferences. A custom display mask cannot recover digits already lost.

**Check:** export a copy and compare each identifier in a plain-text editor. There should be exactly four matching IDs, and the quantity column should still sum to 10. If the source itself was overwritten, recover the original from the sender or a previous version.

[Microsoft: preserving zeros and large numbers](https://support.microsoft.com/en-us/excel/keeping-leading-zeros-and-large-numbers) · [Conversion options](https://support.microsoft.com/en-us/excel/data-import-and-analysis-options-in-excel)
