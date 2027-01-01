# The page that vanished and the request that never finished

Two Python regression reports from Petit Lapin Labs. Both use the actual library code at a fixed commit, small synthetic inputs, and the same tests before and after a local patch.

| Reproduction | Original | Patched | Inspect |
| :--- | :--- | :--- | :--- |
| Palantir Foundry · last page missing | 6 of 7 test methods failed | 7 passed | [Tests](palantir/test_page_iterator.py) · [Diff](palantir/fix.patch) |
| NVIDIA NeMo Guardrails · shared cache cancellation | 3 of 5 failed | 5 passed | [Tests](nvidia/test_lfu_cancellation.py) · [Diff](nvidia/fix.patch) |

These are independent patch candidates. Neither vendor has accepted them. No client data, GPU, model calls or vendor accounts are needed for the replay.

## Palantir · the data is there, but the loop never sees it

A one-page response contains `[1, 2]` and no next token. Its public `PageIterator.data` contains the two records. Iterating that same object produces **zero pages** instead of `[[1, 2]]`.

[Foundry's synchronous iterator](https://github.com/palantir/foundry-platform-python/blob/00689d4ef4b067438694b2f273ed33927012b357/foundry_sdk/_core/page_iterator.py#L36-L79) fetches a page in its constructor. It uses the absence of a *following* page as a reason not to yield the *current* one. With three pages, `[[1, 2], [], [3]]` becomes `[[1, 2], []]`. The asynchronous iterator returns all three.

The patch separates exhaustion from the presence of a continuation token. The [record-by-record iterator](https://github.com/palantir/foundry-platform-python/blob/00689d4ef4b067438694b2f273ed33927012b357/foundry_sdk/_core/resource_iterator.py) already reads the prefetched data correctly. It now stops before advancing past its final record. This preserves the final data property and avoids repeating the last page. The tests include retry after an interrupted fetch, empty pages, initial tokens and repeated exhaustion.

**Scope:** direct iteration over the exported synchronous class. This does not show that ordinary Foundry queries lose records. The SDK is generated; a lasting change belongs in the generator or its shared runtime.

## NVIDIA · cancelling one caller should not cancel everyone

Three tasks ask for the same cache key. One starts the computation. The other two wait. Cancel just one waiter, then let the computation finish. On the [original cache](https://github.com/NVIDIA-NeMo/Guardrails/blob/2d427deaf1c4edb832fc853f61556d0ab761d2e3/nemoguardrails/llm/cache/lfu.py#L339-L449), the surviving caller also gets `CancelledError`. Cancel the producer instead and a follower or fresh retry times out.

The patch shields the shared future from individual waiters. When the producer is cancelled, it removes the in-flight entry, wakes waiting callers with cancellation and permits a fresh attempt. Tests also check that callers keep their own fallback values on ordinary exceptions and that an explicit cache write wins during an outstanding computation.

**Scope:** one asyncio event loop, testing the actual cache and its interface in isolation. The test deadline is one second, not a production latency measurement. No claim about cross-loop calls or deployed NeMo services.

## Reproduce

Use Git and a fresh directory. Run each group independently. The source downloads need internet access. After setup, [replay.py](replay.py) uses local Git objects and temporary directories. It checks the exact commit, expected failing test names and test count, then applies the diff only to the temporary copy. It returns an error on an unexpected result, including a wrong commit.

```sh
git clone --single-branch --branch repros/sdk-boundaries-01 https://github.com/PetitLapinLabs/problem-desk.git
cd problem-desk/checks/sdk-boundaries
```

**NVIDIA** · Python 3.13 standard library. Only the two cache modules are loaded, without the rest of NeMo.

```sh
git init nemo-src
git -C nemo-src fetch --depth=1 https://github.com/NVIDIA-NeMo/Guardrails.git 2d427deaf1c4edb832fc853f61556d0ab761d2e3
git -C nemo-src checkout --detach FETCH_HEAD
python replay.py nvidia nemo-src
```

**Palantir** · use a fresh Python 3.13 virtual environment. The test imports the public package from the pinned source, not an installed Foundry SDK.

```sh
git init foundry-src
git -C foundry-src fetch --depth=1 https://github.com/palantir/foundry-platform-python.git 00689d4ef4b067438694b2f273ed33927012b357
git -C foundry-src checkout --detach FETCH_HEAD
python -m pip install -r requirements-palantir.txt
python replay.py palantir foundry-src
```

[Observed replay output](results.txt) · Windows, CPython 3.13.14, Git 2.55.0.windows.3. The replay also rejected a deliberately mismatched checkout.

### Additional checks outside the replay

- Foundry: 153 passed including the 7 new tests and upstream resource-import tests. Pytest also reported 1,197 deprecation warnings from the SDK's use of `typing._eval_type`.
- NeMo: 43 passed including the 5 new tests and upstream LFU tests. Six configuration tests were excluded because they require the wider application.
- These were focused runs with pytest 9.1.1, plugin autoload and repository conftests disabled. They do not represent full upstream CI, benchmarks, or production verification.

## Provenance

Research direction: Kenneth Shank, Petit Lapin Labs. OpenAI Codex (GPT-6.3 Astra) generated the implementation changes, tests and replay tool with AI-assisted review and execution. No affiliation with either vendor.

The patches modify excerpts from [Palantir Foundry Platform Python](https://github.com/palantir/foundry-platform-python/tree/00689d4ef4b067438694b2f273ed33927012b357) (Copyright 2024 Palantir Technologies, Inc.) and [NVIDIA NeMo Guardrails](https://github.com/NVIDIA-NeMo/Guardrails/tree/2d427deaf1c4edb832fc853f61556d0ab761d2e3) (Copyright 2023-2026 NVIDIA CORPORATION & AFFILIATES). Changes are identified in the unified diffs above. This directory is distributed under the [Apache License 2.0](LICENSE-APACHE-2.0). For upstream reporting, see [Palantir's contribution rules](https://github.com/palantir/foundry-platform-python/tree/00689d4ef4b067438694b2f273ed33927012b357#contributions) and [NVIDIA's AI policy](https://github.com/NVIDIA-NeMo/Guardrails/blob/2d427deaf1c4edb832fc853f61556d0ab761d2e3/AI_POLICY.md).
