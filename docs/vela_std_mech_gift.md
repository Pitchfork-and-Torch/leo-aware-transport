# VELA `std.mech` gift surface (LeoAware)

**Date:** 2026-09-22  
**Package:** 0.3.23 (observe + declaration export)  
**Current CCA:** v3.17 FillGap on `starlink_v1` (82.45 / 76.26)  
**Decision:** gift docs + export + observe-only hop/flicker labels. **No CCA change. No Current bump.**

## Why

VELA builds **onto** LeoAware. Composers name `Detect`, `SoftReprobe`, `OCE`,
`DualGateGuard`, and hop vs flicker (`RttHop` / `Flicker`) in `use std.mech`.
This tree exports those names as a stable declaration so VELA does not invent
forks or retune SoftReprobe 0.58 to look good.

## Dump

```bash
python3 -m leo_cc.mech_decl
python3 -m leo_cc.mech_decl --names
```

Schema: `leoaware.vela_std_mech/v1` in `leo_cc/mech_decl.py`.

## Named surfaces

| VELA name | LeoAware symbol / hook | Posture |
|-----------|------------------------|---------|
| Detect | `_detect_reconfig` + `obs_detect_events` | observe |
| SoftReprobe | `_enter_reprobe` house cut **0.58** | observe |
| OCE | `_oce_until` / `_oce_commit` (v3.7 era) | review |
| DualGateGuard | `dual_gate_bars` gp>=75 / p95<=138.8 | observe |
| SoftFlicker | none live; `handover_flicker_hook` labels | review |
| TypedLoss | `on_loss` + loss taxonomy hooks | observe |

## Handover vs flicker (observe only)

`classify_handover_flicker` / `handover_flicker_hook` label detect events:

- **RttHop** — near a real path HO (window 1.4s)
- **Flicker** — far from path HO (cruise / pacemaker on_loss leftover)
- **Unknown** — no path-HO ground truth in the snapshot

Path HO stays fail-closed (never a live detect input). SoftReprobe 0.58
stays load-bearing on both kinds. SoftFlicker 0.85 remains review-only
(seed-7 45s dump vs house SoftReprobe).

## Laws

1. Do not retune Detect threshold 1.65 / cooldown 0.42 / SoftReprobe 0.58.
2. Observe hooks never mark Current / paid.
3. Do not mix `ope_v36` OCE means with FillGap Current.
4. Means only. No dish / PHY Mbps.
5. Constructor defaults stay `use_fill_gap=False` / `use_openslot=False`.

## Related

- `docs/leoaware_v320_detect_overfire.md` — detect over-fire measure
- `docs/leoaware_v321_loss_tax.md` — on_loss hop vs cruise taxonomy
- `docs/leoaware_v317_fillgap.md` — Current product dual-gate lock
- OrbitStack landing: https://orbitstack.jonbailey.xyz/
- VELA teaser: https://vela.jonbailey.xyz/
