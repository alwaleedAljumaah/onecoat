# Intake standard v0.2

Every donated tent and sleeping bag passes the same pass/fail standard, whichever edition it is for. If it fails any line, it becomes offcuts or goes to recycling, never into a coat. How a donation looks only decides where its panels go.

**S** means the threshold is sourced: it sits inside published tent-fabric or insulation ranges. **P** means it is proposed: it is our starting value, and testing has to confirm it.

| Material | Test | Pass line | Tag |
|---|---|---|---|
| Shell (tent fly) | Hydrostatic head | ≥ 1500 mm (target 2000 mm) | S |
| Shell | Fabric weight | 60–150 g/m² | S |
| Ground panel (tent floor) | Hydrostatic head | ≥ 3000 mm | S |
| All fabric | Flame test | Meets the Textile Flammability Regulations (SOR/2016-194) | S |
| Coat-state insulation | Fill weight | Torso ≥ 200 g/m², limbs ≥ 100 g/m² | S (vendor guidance for premium fill) |
| Bag-state insulation | Fill weight | ≈ 570 g/m², about 1.2 kg in total ([thermal model](thermal-model.md)) | P |
| Fill | Kitchen-scale weigh-in | ≥ 1.2 kg to issue as Bag-capable; otherwise Coat state only | P |
| Fill | Loft recovery after compression | ≥ 90% | P |
| Zippers | Gloved open/close cycles | 200 cycles without failure | P |
| Liner | Wash cycles | Survives repeated washing | P |

## Process

```mermaid
flowchart LR
    D[Donated tent or bag] --> A[Gate A: visual check, ~2 min]
    A --> B[Gate B: measured tests]
    B -->|pass| L[Pattern layout and yield check]
    L --> S[Sew and tag]
    S --> I[Issued: free via outreach]
    S --> P[Public: sold, funds issued coats]
    B -->|fail any line| F[Offcuts or recycling]
```

## Still open

- Real hydrostatic-head and loft tests on donated stock.
- Measured donation supply in Ottawa (tents per month).
- A real value for how donated fill compares with premium fill, to replace the 0.7 assumption in the thermal model.
