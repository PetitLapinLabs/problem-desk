# Problem Desk

**Find the symptom. Try the smallest example. Verify the fix.**

A field guide from [Kenneth Shank · Petit Lapin Labs](https://github.com/PetitLapinLabs). These are ordinary ways good data goes wrong between tools. Some are documented behavior, not bugs.

[Report a reproducible problem](https://github.com/PetitLapinLabs/problem-desk/issues/new?template=problem.md) · [What counts as evidence](#evidence-standard)

**[Did my IDs survive? →](https://petitlapinlabs.github.io/problem-desk/checks/ids/)** Paste a column before and after importing. Check missing IDs, duplicates and lost zeros right in your browser. [Two test cases](checks/ids/README.md)

**[Reproduce two Python SDK bugs](https://github.com/PetitLapinLabs/problem-desk/tree/260a32fdd1e31339166e89f90c96e51d47acfca6/checks/sdk-boundaries)** · A Foundry iterator skips its last page. In NeMo, cancelling one caller can interrupt another. Run the same 12 tests before and after the proposed fixes.

## What went wrong?

| Symptom | Start here | Evidence |
| :--- | :--- | :--- |
| Two different IDs became one | [JavaScript and JSON](cases/json-ids.md) | Reproduced · Node 24 |
| A customer was refunded but the parcel shipped | [Shopify and warehouse handoff](cases/cancellation.md) · [Try Closeout](https://petitlapinlabs.github.io/cfa-closeout/) | Tested · synthetic |
| My spreadsheet stripped zeros or changed a code | [Excel and CSV](cases/excel-import.md) | Microsoft docs |
| A query dropped one order | [Google Sheets](cases/sheets-query.md) | Google docs |
| A chart moved dates by four years | [Excel date systems](cases/excel-chart.md) | Microsoft docs |
| Git says nearly every line changed | [Windows and Unix text files](cases/git-newlines.md) | Reproduced · Git for Windows |
| Replace works in one file but not the whole project | [VS Code](cases/vscode-replace.md) | Upstream report |
| An agent scores 8/9 but makes a costly mistake | [The ninth case](https://github.com/PetitLapinLabs/PetitLapinLabs/blob/main/case-studies/the-ninth-case.md) · [Try Blindspot](https://petitlapinlabs.github.io/cfa-blindspot/) | Tested · scripted |

## Try one in 30 seconds

In a Node REPL, paste the following expressions separately.

```js
JSON.parse('[9007199254740992,9007199254740993]')
JSON.parse('["9007199254740992","9007199254740993"]')
```

The first pair collapses. The second stays distinct. If those were invoice IDs, a reconciliation could match the wrong customer. **Changing the display format after the parse is too late.** [Run the file-based check](cases/json-ids.md).

## Evidence standard

- **Reproduced:** we ran the example and a control. Each note says where.
- **Tested · synthetic:** the experiment ran against made-up data. It says nothing about real failure rates.
- **Vendor docs:** there is an official explanation and a check you can try. We have not run it in that application.
- **Upstream report:** linked to a public issue. Not our discovery, and the current version may behave differently.

A working fix should preserve the right cases too. Hiding every difference or holding every order does not pass.

## Bring a counterexample

Include the software version, a tiny invented example, expected and actual results, and the workaround that failed. Show how to tell when the problem is fixed. A correction to an existing case is just as useful as a new one.

**Public threads only.** Never upload workbooks from work, customer records, real order IDs, access tokens or private screenshots. For security-sensitive reports use the software vendor's private disclosure route instead.

Independent project. No affiliation with the vendors listed here.
