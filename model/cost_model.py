"""Per-coat cost and public-edition price floor for OneCoat.

Planning estimates only. Material prices came from US retail listings in USD,
quantities were estimated (not measured on a prototype), and the donated tent
and sleeping bags are counted at zero. See docs/bom-and-cost.md.

The public edition funds the issued edition: each public coat sold must pay
for itself plus k issued coats, so  price >= unit_cost * (1 + k).

Run:  python model/cost_model.py
"""

from __future__ import annotations

MATERIALS = 62.19          # pitch figure, per coat, before tax
ONTARIO_MIN_WAGE = 17.95   # $/h, 2026 benchmark used in the pitch
SEW_HOURS = 5.0            # estimated sewing and assembly time per coat


def unit_cost(materials: float = MATERIALS, hours: float = SEW_HOURS,
              wage: float = ONTARIO_MIN_WAGE, volunteer: bool = False) -> float:
    labour = 0.0 if volunteer else hours * wage
    return materials + labour


def public_price_floor(cost: float, k: float) -> float:
    """Lowest public price that funds k issued coats per sale."""
    if k < 0:
        raise ValueError("k must be >= 0")
    return cost * (1 + k)


if __name__ == "__main__":
    paid = unit_cost()
    vol = unit_cost(volunteer=True)
    print(f"Materials           ${MATERIALS:7.2f}")
    print(f"Labour {SEW_HOURS:g} h x ${ONTARIO_MIN_WAGE}  ${SEW_HOURS * ONTARIO_MIN_WAGE:7.2f}")
    print(f"Unit cost (paid)    ${paid:7.2f}")
    print(f"Unit cost (volunteer sewing) ${vol:.2f}")
    for k in (0, 0.5, 1, 2):
        print(f"Public price floor, k={k:<3}: ${public_price_floor(paid, k):7.2f}")
