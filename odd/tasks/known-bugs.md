# Known bugs fix (post-TFM)

Fix the bugs found in the review of `main` @ e44fcb0. Bugs only: no refactors or logic
improvements (those come later). Branch: `fix/known-bugs`. Baseline: 12 tests pass.

## Specs

- S1: Limit-state checks must not crash with materials other than Hysteretic. Today `manager.py:766-776, 846-854` calls `get_yield_strain(sign)` / `get_sl_strain(sign)` / `get_nc_strain(sign)`, but `Material`, `Concrete01`, `Steel01` and `Steel02` don't accept `sign` → `TypeError`.
- S2: Every pushover run (monotonic or adaptive) must start from a clean model with the gravity load applied, never from the domain left by a previous run (ghost nodes, springs, frozen patterns, deformed state).
- S3: Freeze option "Load Pattern (Fuerzas Opuestas)": user decision "Remove the option for now (Recommended)". Remove it from the combo; `freeze_floor` must reject unknown methods with a clear error instead of silently doing nothing. An empty `floor_state` must not break the caller's unpacking.
- S4: Pushover pattern/timeSeries tags must not collide with user tags (today `200+round` plus `ops.remove`, with errors hidden by `except: pass`).
- S5: Modal analysis from the menu must build the model before `eigen` and show the result to the user.
- S6: Minor bugs:
  - typo `current_step_vale` (`main_window.py:279`);
  - eigen runs twice and `sqrt(lam)` has no guard (`load_generator.py:66-72`);
  - drift assumes `node_j` is the top node (`pushover_solver.py:313-319`);
  - `n_steps=0` causes a division by zero;
  - `analyze()` is duplicated (`pushover_solver.py:536-539`);
  - the debug file handle is never closed.
- S7: Tests that always pass (`test_engine.py:138` `assert True`, `test_error_handling.py:63` `or True`) must assert real behavior.

## Tasks

- [x] T1 — baseline: deps installed, 12/12 pass — inline — no commit
- [x] T2 — S1 — inline — 984f7dc
- [x] T3 — S2 — inline — 385d08d
- [x] T4 — S3 — inline — 3a3e0b5
- [x] T5 — S4 — inline — 0fec2e6
- [x] T6 — S5 — inline — b59ebff
- [x] T7 — S6 — inline — 2841c0c
- [x] T8 — S7 — inline — 64f58d1

## Log

- L1: "Si, adelante. Un poco de contexto. este fue mi trabajo de fin de master, ya está presentado y aprobado. ahora como proyecto personal quiero seguir creciendolo. pero antes quiero ir arreglando los problemas y bugs que no pude detectar en su momento. por ahora enfoquemosnos en corregir los bugs, luego tratamos de mejorar la logica del programa."
- L2: decision on S3: "Remove the option for now (Recommended)".
- L3: Engram mirror unavailable (no memory tools in this session).
- L4: T5 scope: pushover pattern/timeSeries tags moved to 1_000_000+, the 'fix' freeze pattern to 1_100_000+node, and cross trusses to a per-builder counter. Not changed, because the risk is low or they need a broader tag scheme (left for the logic phase): `Elastic 99999/999999`, `mat.tag+100000`, `sec.tag+10000/+20000`, and the spring ghosts `2000000/3000000+10*node`. Noted for later: the 'fix' freeze pattern uses timeSeries 1 (the user's), which does not exist when there is no pattern with tag 1.
- L5: all tasks done; final suite 34/34 passing. main_window slider sync (T7) has no automated test (it needs the MDI window); covered by reading the handler code.
