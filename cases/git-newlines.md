[Problem Desk](../README.md) / Developer tools

# Git says every line changed

**Reproduced with Git 2.55.0.windows.3.** Two files both read “red” then “blue”. The Unix copy uses LF line endings; the Windows copy uses CRLF. A third file changes blue to green too.

## Reproduce without changing your Git configuration

Clone the repository. The fixture paths are marked `-text` so Git preserves their bytes. From its root, run these commands separately. A difference returns status 1 by design.

```sh
git -c core.autocrlf=false diff --no-index --numstat -- fixtures/unix.txt fixtures/windows.txt
git -c core.autocrlf=false diff --no-index --ignore-cr-at-eol --numstat -- fixtures/unix.txt fixtures/windows.txt
git -c core.autocrlf=false diff --no-index --ignore-cr-at-eol --numstat -- fixtures/unix.txt fixtures/changed.txt
```

| Comparison | Observed insertions / deletions | Exit |
|---|---:|---:|
| Normal | 2 / 2 | 1 |
| Ignore only the carriage return at the end of a line | No output | 0 |
| Same check, genuine color change | 1 / 1 | 1 |

## Fix the review, then the policy

For a tracked file, compare the normal diff with `git diff --ignore-cr-at-eol -- path/to/file`. If the second is quiet, review whether the target tool actually requires a particular line ending. This flag changes the comparison, not the file.

For a recurring problem, agree on path-specific rules in `.gitattributes`, such as `*.sh text eol=lf` for shell scripts. Review any normalization separately from logic edits. Avoid a global configuration change or ignoring all whitespace just to quiet one diff.

**Control:** the third command must still show the changed word. If all three are silent, check your fixture bytes.

[Git diff](https://git-scm.com/docs/git-diff) · [Git attributes](https://git-scm.com/docs/gitattributes)
