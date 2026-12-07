# Bill of materials and cost

Code: [`model/cost_model.py`](../model/cost_model.py)

The BOM was built on our GNG 1103 course template. It has four sections: Detailed Design, Focused Prototypes, Comprehensive Prototypes and Equipment List.

## Per-coat cost (pitch figures, before tax)

| Item | Cost |
|---|---|
| Purchased materials: zippers, snaps, cord lock, seam tape, thread, trim | ≈ $62.19 |
| Labour: about 5 h at $17.95/h (Ontario minimum wage) | ≈ $89.75 |
| **Total with paid labour** | **≈ $151.94** |
| Total with volunteer sewing | ≈ $62.19 |
| Donated tent and sleeping bags | $0 |

The later Detailed Design sheet itemised **$47.73 before tax ($53.94 with 13% HST)**. About $17 of that is sleeping-bag cleaning, estimated from Sheltersuit's cost rather than our own.

## Price floor for the public edition

Each public coat has to pay for itself and for *k* issued coats:

$$
P_{\text{public}} \ge C_{\text{unit}}\,(1 + k)
$$

| k (issued coats funded per sale) | Price floor (paid labour) |
|---|---|
| 0 | $151.94 |
| 0.5 | $227.91 |
| 1 | $303.88 |
| 2 | $455.82 |

## Confidence

These are low-confidence planning estimates:
- **Prices:** taken from US retail listings in USD. They are not Canadian wholesale quotes.
- **Quantities:** estimated, not measured on a prototype.
- **Labour:** the sewing time is an estimate.
- **Missing:** second-hand values for the donated tent and bags, most shipping, and overhead.
