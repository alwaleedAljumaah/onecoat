# OneCoat

**One donated tent. One coat. One carry bag.**

OneCoat is a hooded winter coat for people sleeping outside in Ottawa. It is made from donated tents and sleeping bags, and it converts between a jacket, a full-length coat and a sleeping bag. It packs into a backpack that doubles as a pillow.

It was designed in one day for the **EWB uOttawa Design Competition 2026** (November 2026). The brief was to design a durable, portable, affordable item that improves daily life for Ottawa's unhoused community, with dignity and accessibility as top priorities.

> **Status:** design stage. The design is modelled, but no prototype has been built and nothing has been tested. This repository holds the design record and the engineering models behind the pitch.

## The problem

- Ottawa's demand for emergency shelter and transitional housing rose 58.2% from 2022 to 2024, from 2,134 to 3,377 people (figures from the competition brief).
- January averages about −10 °C, with an average daily low of −14 °C. Typical wind chill is −25 to −35 °C.
- Someone outside has to carry everything they own. A tent keeps you dry but you can't wear it, and a sleeping bag keeps you warm but you can't walk in it.

## The design

```mermaid
stateDiagram-v2
    direction LR
    Jacket: Jacket (skirt detached = blanket)
    Coat: Coat (full length)
    Bag: Bag (extension out, foot closed)
    Coat --> Bag: deploy Z3 (1 action)
    Bag --> Coat: stow Z3
    Coat --> Jacket: open Z1, belt off, detach Z2, close Z1
    Jacket --> Coat: open Z1, belt off, join Z2, close Z1
```

**Three states and four zippers.**
- **Z1** is the main two-way front zipper.
- **Z2** is the waist zipper. It detaches the skirt, which becomes a blanket.
- **Z3** is the rear hem zipper. It releases the extension.
- **Z4** attaches the hood.

The foot of the bag closes with a drawcord and cord lock. A storm flap, a belt and a back yoke hide the zippers, so in every state it reads as an ordinary trench coat and the wearer isn't marked out.

**The layer stack, from outside to the body:**
1. Coated shell, cut from the tent fly.
2. Zoned insulation, from donated sleeping bags.
3. Removable, washable wicking liner.
4. Ground panel on the lower back and under the extension, cut from the tent floor.

**Carry bag.** The coat rolls from hem to hood and packs inside the bag. At night the empty bag, stuffed with offcuts or clothes, becomes a pillow.

**Two editions.** The issued edition is free and handed out through outreach partners. The public edition is sold, and each sale funds more issued coats, the model Sheltersuit uses in the Netherlands.

Full description: [docs/design.md](docs/design.md)

## Engineering evidence

| Model | What it shows | Code |
|---|---|---|
| **Thermal sizing** | Steady-state heat balance for a person lying outside in each state. At −14 °C the draft insulation spec (200 g/m² torso, 100 g/m² limbs) still loses about 161 W against about 73 W of body heat. Balancing the Bag state needs about **570 g/m² of fill, roughly 1.2 kg**. | [model/thermal_model.py](model/thermal_model.py) · [docs](docs/thermal-model.md) |
| **Zipper state machine** | A finite state machine with guards over (z1, belt, z2, z3, z4). An exhaustive search finds 24 of 32 states reachable, 92 transitions, no dead ends, and Coat to Bag in **one gloved action**. | [model/zipper_model.py](model/zipper_model.py) · [docs](docs/zipper-state-machine.md) |
| **Intake standard v0.2** | Pass/fail thresholds that every donated tent and bag must meet before it becomes a coat. Each line is tagged as sourced or proposed. | [docs/intake-standard.md](docs/intake-standard.md) |
| **Cost model** | About $62 of materials per coat, and about $152 with paid labour at Ontario minimum wage. Public price floor = cost × (1 + k). | [model/cost_model.py](model/cost_model.py) · [docs](docs/bom-and-cost.md) |

```bash
python model/thermal_model.py               # heat loss, comfort limits, Bag-state sizing
python model/zipper_model.py                # reachability, connectivity, fewest-action table
python model/cost_model.py                  # unit cost and public price floor
python -m unittest discover -s tests -v     # 14 regression tests on the pitched numbers
```

These need Python 3.9+ and the standard library only.

### What the thermal model changed

The model contradicted our first insulation spec, so we changed the pitch instead of hiding it:
- **No temperature rating.** The Bag state extends how long and how cold someone can manage, paired with a shelter or a pad.
- **Donations are weighed.** If a donation doesn't reach about 1.2 kg of fill, the coat is issued in Coat state only.

## Honest limits

- No prototype exists, and no test has been run. Every threshold marked *proposed* is a starting point to validate.
- The thermal model uses assumed inputs: donated fill at 70% of premium fill, the pad values, and a windproof shell. It shows direction and sensitivity, not a rating.
- "One tent per coat" is conditional. The shell needs about 5.2 m². The fly alone is not enough, and fly plus floor only just works. Only a paper layout on a real tent can settle it.
- Material prices are rough US retail estimates, not Canadian wholesale quotes.
- Not yet checked: the OneCoat trademark, textile labelling rules, and liability for selling clothing.

## Next steps

1. Paper pattern layout on a real donated tent, to prove the yield.
2. Sprinkler test on the coated fly and the seams.
3. Pack-size test for the carry bag and pillow.
4. Blanket-mode test for the detached skirt.
5. Pilot with an Ottawa outreach partner.

## My role

OneCoat was a team effort over one competition day. My parts were:
- **Thermal model:** sized the insulation and showed that the first spec was too low for the Bag state.
- **Intake standard:** wrote quantified pass/fail thresholds for donated materials. These include shell water head, ground panel, fill weight, loft recovery and gloved zipper cycles.
- **Bill of materials and cost model:** built them on our GNG 1103 course template, along with the price floor for the public edition.
- **Pitch:** presented the problem-to-idea, three-states and two-editions sections.

My teammates co-designed the garment, led the opening and the technical sections of the pitch, and shaped the dignity framing: *survival is the threshold, dignity is the standard*. The models were developed with Claude (Anthropic) as an AI assistant. The Python files here are ports of the competition-day JavaScript, and the tests check that the ports reproduce the pitched numbers.

## Project history

Designed on November 15, 2026, at the EWB uOttawa Design Competition. That day the models ran as JavaScript on our
interactive evidence page. In December 2026 I ported them to Python, added tests and published this repository, so
commit dates show when it was published.

## Repository layout

```
model/   thermal_model.py · zipper_model.py · cost_model.py
tests/   test_models.py (14 tests)
docs/    design · thermal-model · zipper-state-machine · intake-standard · bom-and-cost
```

## Sources

- Ottawa shelter demand: figures quoted in the competition brief from Tran (2025), *Ottawa Citizen*.
- Ottawa January climate: Environment Canada 1991–2020 normals.
- Insulation warmth: 0.92 clo per oz/yd², the published figure for PrimaLoft Gold Eco.
- Tent water-head ranges: published tent-fabric ratings.
- Flammability: Canada's Textile Flammability Regulations (SOR/2016-194).
- Funding model: Sheltersuit Foundation (Netherlands).
