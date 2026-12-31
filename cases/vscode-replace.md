[Problem Desk](../README.md) / Developer tools

# VS Code replaced the same pattern two different ways

**Upstream report, not independently reproduced here.** At review, [microsoft/vscode#299365](https://github.com/microsoft/vscode/issues/299365) was open. Check your installed version. This is a reported difference between two replacement interfaces, not a general statement about regex engines.

## A safe comparison

Create two disposable files with one line each: `some_line`. Enable regular expressions. Keep search text `some_line` and replacement text `$$0` identical.

- In the first file, use **Replace** in the editor.
- In the second file, use **Replace in Files**, restricted to that one file. Inspect the preview before applying.

The reporter wanted literal `$0`. They saw that in the editor, but `$$0` in the workspace result. If both produce the intended text on your version, do not apply a workaround. Record the version instead.

## Workaround

Use the editor on a copy, verify the exact characters, and inspect the diff before repeating. Do not run a workspace-wide replacement to find out how escaping works.

Two existing proposals address the same behavior: [#326451](https://github.com/microsoft/vscode/pull/326451) and [#341892](https://github.com/microsoft/vscode/pull/341892). They are not our patches. A proposed change is not a released fix.
