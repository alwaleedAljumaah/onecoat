# Zipper system: finite state machine with guards

Code: [`model/zipper_model.py`](../model/zipper_model.py)

## Classification

This is a **discrete-event system**: a finite state machine with guard conditions, operated open-loop by the wearer. It is **not** a feedback control system. There is no sensor, no reference and no regulated variable. The guards play the role of a supervisor in the Ramadge–Wonham sense: they disable events in states where those events must not happen.

## Definition

The state is $x = (z_1, \text{belt}, z_2, z_3, z_4) \in \{0,1\}^5$, which gives 32 combinations.

| Variable | 1 | 0 |
|---|---|---|
| z1 main zipper | closed | open |
| belt | on | off |
| z2 waist zipper | joined | detached (jacket plus skirt blanket) |
| z3 rear hem zipper | extension stowed | extension deployed |
| z4 hood | attached | detached |

Each event toggles one variable.

| Event | Allowed only when | Why |
|---|---|---|
| toggle z2 | belt off, z1 open, z3 stowed | The belt covers the waist zipper, the front must be open to reach it, and a deployed extension would drag |
| toggle z3 | z2 joined | With the skirt detached there is no extension to release |
| toggle z1, belt, z4 | always | |

The output function maps each state to a mode:
- If z2 is detached, the mode is **Jacket plus skirt blanket**.
- With z3 deployed, the mode is **Bag** when z1 is closed and **Open blanket** when z1 is open. Open blanket is not a rated state.
- With z3 stowed, the mode is **Coat** when z1 is closed and **Open coat** when z1 is open.

## Properties (exhaustive search from Coat)

- 24 of the 32 states are reachable. The 8 unreachable states all have z2 detached and z3 deployed.
- There are 92 directed transitions. The graph is strongly connected, so there are no dead ends.
- The longest shortest path between any two states is 7 actions.
- 28 of the 120 (state, toggle) pairs are blocked by a guard.

| From \ To | Coat | Jacket | Bag |
|---|---|---|---|
| Coat | – | 4 | **1** |
| Jacket | 4 | – | 5 |
| Bag | 1 | 5 | – |

Coat to Bag takes one action (deploy Z3). It can be done with gloves on and needs no training.

## Failure modes (FMEA-lite; the severities are our judgement)

| Part | Failure | Consequence | Severity | Backup |
|---|---|---|---|---|
| Z1 | Jams or splits | Coat won't close | Critical | Snaps on the storm flap, plus the belt |
| Z2 | Jams | Stuck as a coat | Minor | Not needed for warmth |
| Z3 | Jams | No Bag state | Moderate | Snap tab holds the stowed extension |
| Z4 | Fails | Hood stuck on or off | Moderate | Two snaps carry the load |

**Wear-out:** days to rated life = rated cycles ÷ uses per day. With placeholder values (1,000 rated cycles; Z1 used 8 times a day, Z3 once a day), Z1 lasts about 125 days and Z3 about 1,000 days. The rating should come from the chosen zipper's datasheet, and the uses per day from a pilot.

## Limits

- Z1 is modelled as simply open or closed. The real two-way zipper has partial positions.
- The model leaves out operator error, jams, cold hands and the time each action takes. Adding a time to each event would turn it into a timed automaton, which could back a "time to get into the Bag" claim.
