[Problem Desk](../README.md) / Data integrity

# Two IDs become one in JavaScript

**[Check your IDs before and after import](https://petitlapinlabs.github.io/problem-desk/checks/ids/)** · No sign-in or upload. Use anonymized examples only.

**Reproduced on Node 24.24.0.** You have two different values in the source but one unique key after a JSON import. This is not a random collision.

## Reproduce

From the repository root, run:

```sh
node -p "require('./fixtures/numeric-ids.json')"
node -p "require('./fixtures/text-ids.json')"
```

| Source | Observed result |
|---|---|
| [Unquoted numbers](../fixtures/numeric-ids.json) | Both become 9007199254740992 |
| [Quoted identifiers](../fixtures/text-ids.json) | One ends in 992, the other in 993 |

JavaScript's usual number type cannot distinguish every neighboring integer at that size. The JSON text itself can contain both. The loss happens when the reader turns the digits into numbers.

## Fix at the boundary

For identifiers, agree with the sender on a **string field** and keep it as text through the database, export and client. If you must ingest numeric JSON beyond the safe range, use a reader designed to preserve raw integer tokens. Do not cast an already rounded value to a string or BigInt and assume the original digits came back.

**Check:** both original IDs must be present exactly once, even after changing row order. Then add an intentional duplicate and check that it really is counted twice. Keep quantities and amounts in their agreed numeric types; not every number is an ID.

[JSON interoperability limits, RFC 8259 §6](https://www.rfc-editor.org/rfc/rfc8259#section-6) · [JavaScript's safe integer limit](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Number/MAX_SAFE_INTEGER)
