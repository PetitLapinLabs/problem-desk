[Problem Desk](../README.md) / Spreadsheets

# A copied chart shifted by four years and a day

**Microsoft-documented behavior.** Check this on copies of the source and destination workbooks. We verified the arithmetic, not an Excel installation.

A chart copied from a workbook using the 1904 system can carry dates into a workbook using the 1900 system without converting them. Ordinary pasted date cells can behave differently.

## Is this the right diagnosis?

1. In each copy, check the workbook's **Use 1904 date system** setting without changing it.
2. In an empty cell enter `=DATE(2011,7,5)` (adjust separators for your locale). Format just that cell as General.
3. Compare with Microsoft's example: **40729** for the 1900 system, **39267** for the 1904 system. The difference is **1,462 days**.
4. Check two source dates against the destination chart series, not only the visible axis labels.

## Repair and control

Rebuild the chart series from verified calendar dates in the destination workbook. Check the earliest and latest dates against the original. Confirm a numeric value such as sales volume is untouched.

Do not shift every number, change the date system on a live workbook, or apply a second offset to dates already converted. If the systems match or the displacement varies, look for another cause.

[Microsoft: date systems in Excel](https://support.microsoft.com/en-us/excel/date-systems-in-excel)
