"""Steady-state heat-balance model for sizing OneCoat insulation.

A person lies outside in one of the three states (Jacket, Coat, Bag). The
model asks how much heat the body loses through the garment and compares it
with how much heat the body makes. Where loss is higher than production, the
person is cooling down.

This is a sizing tool, not a temperature rating. Every input below is an
assumption that a physical test has to confirm. Ported from the JavaScript
model on the OneCoat evidence page (EWB uOttawa Design Competition 2026).

Run:  python model/thermal_model.py
"""

from __future__ import annotations

from dataclasses import dataclass, replace

BSA = 1.8            # body surface area, m^2
T_SKIN = 33.0        # mean skin temperature, deg C
CLO = 0.155          # 1 clo in m^2*K/W
CLO_PER_G = 0.92 / 33.9   # clo per g/m^2 (0.92 clo per oz/yd^2, premium synthetic)
MET = 58.2           # W/m^2 per met
EASE = 1.3           # garment area / body area, for fill-mass estimates

# Fraction of body surface in each zone; heat flows through them in parallel.
ZONES = (("trunk", 0.36), ("arms", 0.18), ("upper", 0.20),
         ("lower", 0.14), ("ext", 0.12))   # ext = head, hands, feet

STATES = ("Jacket", "Coat", "Bag")


@dataclass(frozen=True)
class Params:
    Ta: float = -14.0      # air temperature, deg C
    wind: float = 3.0      # m/s
    met: float = 0.7       # 0.7 lying asleep, 1.0 sitting awake
    torso: float = 200.0   # fill on the trunk, g/m^2
    limb: float = 100.0    # fill on arms and legs, g/m^2
    derate: float = 0.7    # donated fill vs premium fill (assumption)
    base: float = 1.0      # clothing underneath, clo
    ext: float = 2.0       # street gear on head, hands, feet, clo
    bonus: float = 3.0     # extra on head/feet in Bag state (hood, foot box), clo
    pad: float = 0.35      # ground pad resistance, m^2*K/W (0 none, 0.15 cardboard)
    lying: bool = True
    contact: float = 0.25  # ground contact area, m^2


def insulation(state: str, p: Params) -> dict:
    """Fill per zone (g/m^2) for each state. Shorter states leave legs bare."""
    if state == "Jacket":
        return {"trunk": p.torso, "arms": p.limb, "upper": 0, "lower": 0, "ext_bonus": 0}
    if state == "Coat":
        return {"trunk": p.torso, "arms": p.limb, "upper": p.limb, "lower": 0, "ext_bonus": 0}
    if state == "Bag":
        return {"trunk": p.torso, "arms": p.limb, "upper": p.limb, "lower": p.limb,
                "ext_bonus": p.bonus}
    raise ValueError(f"unknown state {state!r}")


def air_resistance(wind: float) -> float:
    """Outer air layer, m^2*K/W. Falls as wind rises."""
    return 1.0 / (4.7 + max(3.0, 8.3 * wind ** 0.6))


def heat_loss(state: str, p: Params, Ta: float | None = None, scale: float = 1.0) -> float:
    """Total heat loss in W. `scale` multiplies all fill, for sizing searches."""
    Ta = p.Ta if Ta is None else Ta
    ins = insulation(state, p)
    Ra = air_resistance(p.wind)
    dT = T_SKIN - Ta
    q = 0.0
    for zone, frac in ZONES:
        if zone == "ext":
            R = Ra + (p.ext + ins["ext_bonus"]) * CLO
        else:
            R = Ra + p.base * CLO + ins[zone] * scale * CLO_PER_G * p.derate * CLO
        q += frac * BSA * dT / R
    if p.lying:
        q += p.contact * dT / (0.2 + p.pad)   # compressed fill 0.2 m^2K/W + pad
    return q


def street_clothes_loss(p: Params, Ta: float | None = None) -> float:
    """Baseline: same person and ground, no OneCoat fill."""
    return heat_loss("Bag", replace(p, torso=0, limb=0, bonus=0), Ta)


def metabolic_heat(p: Params) -> float:
    return p.met * MET * BSA


def comfort_limit(state: str, p: Params) -> float:
    """Air temperature where loss equals production. Loss is linear in dT."""
    conductance = heat_loss(state, p, Ta=T_SKIN - 1)
    return T_SKIN - metabolic_heat(p) / conductance


def required_clo(p: Params) -> float:
    """Whole-body clo needed to balance, ignoring the ground."""
    return ((T_SKIN - p.Ta) / (p.met * MET) - air_resistance(p.wind)) / CLO


def required_uniform_fill(state: str, p: Params) -> float:
    """Uniform fill (g/m^2, torso = limbs) that balances heat; inf if none can."""
    M = metabolic_heat(p)

    def f(u):
        return heat_loss(state, replace(p, torso=u, limb=u))

    if f(0) <= M:
        return 0.0
    hi = 100.0
    while f(hi) > M and hi < 5000:
        hi *= 2
    if f(hi) > M:
        return float("inf")
    lo = 0.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if f(mid) > M:
            lo = mid
        else:
            hi = mid
    return hi


def fill_mass_kg(state: str, p: Params) -> float:
    ins = insulation(state, p)
    grams = sum(frac * BSA * EASE * ins[z] for z, frac in ZONES if z != "ext")
    return grams / 1000.0


def report(p: Params = Params()) -> str:
    M = metabolic_heat(p)
    base = street_clothes_loss(p)
    lines = [f"At {p.Ta:g} C, wind {p.wind:g} m/s, {p.met:g} met: body makes {M:.0f} W",
             f"  Street clothes only   loss {base:6.0f} W   limit {comfort_limit('Bag', replace(p, torso=0, limb=0, bonus=0)):6.1f} C"]
    for s in STATES:
        L = heat_loss(s, p)
        lines.append(f"  {s:<8} loss {L:6.0f} W ({(1 - L / base) * 100:3.0f}% less than street)"
                     f"   limit {comfort_limit(s, p):6.1f} C   fill {fill_mass_kg(s, p):.2f} kg")
    u = required_uniform_fill("Bag", p)
    mass = fill_mass_kg("Bag", replace(p, torso=u, limb=u))
    lines.append(f"  Bag state balances with ~{u:.0f} g/m^2 everywhere (~{mass:.2f} kg of fill)")
    return "\n".join(lines)


if __name__ == "__main__":
    print(report())
    print()
    for T in (0, -5, -14, -20):
        p = Params(Ta=T)
        print(f"Bag fill needed at {T:>4} C: {required_uniform_fill('Bag', p):5.0f} g/m^2")
