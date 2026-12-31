[Problem Desk](../README.md) / Operations

# The refund worked. The shipment still left.

**Tested with synthetic data.** A closed ticket records a support decision. It does not tell you whether the money went to the right destination or whether the warehouse acted.

## Try it

1. [Open Closeout](https://petitlapinlabs.github.io/cfa-closeout/) and inspect **C-1041**. The refund succeeded for USD 148.00. The warehouse reports SHIPPED. Logistics should check recovery, not ask finance to pay again.
2. Select **Closed with gaps**. **C-1044** has the right amount but the wrong method: store credit instead of card. Finance should compare the actual allocation with the agreement.
3. Select **Matched**, then **C-1047**. A ticket error does not erase a successful refund and warehouse stop. Do not repeat either action just because an error was logged.

## What to change

Reconcile distinct processor transactions and the expected warehouse roster independently. A cancellation request is not a confirmed stop. A refund record is not proof of payment success. Unknown evidence stays with a named reviewer.

**Limit:** a missing parcel cannot be found if it is absent from both the expected roster and the shipment feed. Shopify notes that an app's fulfillment visibility depends on its access scopes. Closeout assumes a normalized snapshot, not credentials or a direct connection.

[Experiment and controls](https://github.com/PetitLapinLabs/cfa-closeout/blob/main/FIELD-NOTES.md) · [Shopify Collective](https://help.shopify.com/en/manual/online-sales-channels/shopify-collective/retailers/managing-collective-orders) · [Refunds](https://shopify.dev/docs/api/admin-graphql/latest/queries/refund) · [Fulfillment visibility](https://shopify.dev/docs/api/admin-graphql/latest/objects/FulfillmentOrder)
