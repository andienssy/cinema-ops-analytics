# Metrics tree

**North Star: reconciled revenue share**, the part of revenue that appears in both the transaction report and the cashier report.
Today (synthetic): **99.914%**.

```mermaid
flowchart TD
  NS["Reconciled revenue share"] --> A["Sales tied to a session"]
  NS --> B["Amounts that add up"]
  NS --> C["Seats that exist"]
  A --> A1["Orphan sales rate"]
  B --> B1["Negative paid amounts"]
  B --> B2["Reused vouchers"]
  C --> C1["Shows sold beyond capacity"]
  NS -. guardrail .-> G1["Time to complete a sale"]
  NS -. guardrail .-> G2["Cashier-reported errors"]
```

**Guardrails.** Extra validation must not slow the counter. If time to complete a sale rises, a fix is costing more than it saves.
