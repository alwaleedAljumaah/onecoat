# Thermal sizing model

Code: [`model/thermal_model.py`](../model/thermal_model.py)

## Question

How much insulation does each state need so that someone lying outside loses no more heat than their body makes?

## Model

The model is a steady-state heat balance. Heat flows from the skin through parallel body zones to the air, plus conduction into the ground:

$$
Q = \sum_{z} \frac{f_z \, A \, (T_s - T_a)}{R_a + R_{\text{clothes}} + R_{\text{fill},z}} \;+\; \frac{A_c \,(T_s - T_a)}{0.2 + R_{\text{pad}}}
$$

$$
M = 58.2 \cdot \text{met} \cdot A
$$

A state is in balance when $Q \le M$.

| Symbol | Value | Note |
|---|---|---|
| $A$ | 1.8 m² | Body surface |
| $T_s$ | 33 °C | Mean skin temperature |
| $f_z$ | trunk 0.36, arms 0.18, upper legs 0.20, lower legs 0.14, head/hands/feet 0.12 | Zone fractions |
| $R_a$ | $1/(4.7 + \max(3,\, 8.3\,v^{0.6}))$ | Outer air layer; falls as wind speed $v$ rises |
| $R_{\text{fill}}$ | $g \cdot (0.92/33.9) \cdot d \cdot 0.155$ | $g$ in g/m². Uses 0.92 clo per oz/yd² for premium synthetic fill. $d$ is the donated-fill derating, assumed to be 0.7 |
| $A_c$ | 0.25 m² | Ground contact; compressed fill counted as 0.2 m²K/W |
| met | 0.7 | Lying asleep |

The states differ in which zones get fill:
- Jacket: trunk and arms.
- Coat: also the upper legs.
- Bag: all four zones, plus +3 clo on the head and feet from the hood and foot box.

## Results (−14 °C, 3 m/s wind, closed-cell pad, draft spec 200/100 g/m²)

| | Heat loss | vs street clothes | Comfort limit |
|---|---|---|---|
| Street clothes only | 416 W | | 24.7 °C |
| Jacket | 260 W | 37% less | 19.8 °C |
| Coat | 211 W | 49% less | 16.7 °C |
| Bag | 161 W | 61% less | 11.5 °C |
| Body heat production | 73 W | | |

Uniform fill needed for the Bag state to balance:

| Air temperature | Fill needed | Fill mass |
|---|---|---|
| 0 °C | ~290 g/m² | |
| −5 °C | ~375 g/m² | |
| −14 °C | **~570 g/m²** | **~1.2 kg** |
| −20 °C | ~740 g/m² | |

## What it changed

- **The insulation spec was too low.** The draft spec cuts heat loss a lot, but it does not balance. So we claim no temperature rating: the Bag state "extends how long and how cold", with a shelter or a pad.
- **Intake now weighs the fill.** A donation needs about 1.2 kg of fill to be issued as a Bag-capable coat. Otherwise it is issued in Coat state only.
- **Ground protection matters.** Removing the pad raises loss noticeably, which is why the tent floor goes under the body.

## What it leaves out

- Time, wetness and the person: hypothermia risk depends on all three, and they are not modelled.
- Wind through the shell: the shell is assumed windproof, but no wind test has been done.
- The value of 0.7 for donated fill is a guess. A loft-recovery test would measure the real value.
