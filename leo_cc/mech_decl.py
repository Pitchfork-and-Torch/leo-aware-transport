"""VELA std.mech declaration export (gift surface; no CCA change).

Maps names VELA composers use (`use std.mech` / `compose Detect + SoftReprobe`)
onto LeoAware symbols, house cuts, and observe-only hooks. Does not retune
Detect / SoftReprobe / OCE / FillGap. Current stays v3.17 FillGap.

Dump JSON::

    python3 -m leo_cc.mech_decl

ASCII only. No dish / PHY Mbps claims.
"""
from __future__ import annotations

import json
import sys
from typing import Any

from leo_cc import __version__
from leo_cc.harness import (
    PRODUCT_DURATION_S,
    PRODUCT_GP_BAR,
    PRODUCT_P95_BAR,
    PRODUCT_PATH_PROFILE,
    PRODUCT_SEEDS,
    PRODUCT_TERR_GP_BAR,
)
from leo_cc.observability import (
    FILLGAP_GP_LOCK,
    FILLGAP_P95_LOCK,
    NEAR_HO_WINDOW_S,
    RECONFIG_KINDS,
)

# House SoftReprobe endpoint cut. SoftFlicker 0.85 is review-only (VELA).
HOUSE_ENDPOINT_CUT = 0.58
HOUSE_DETECT_SCORE = 1.65
HOUSE_DETECT_COOLDOWN_S = 0.42
# SER family cuts (not SoftReprobe RTT-jump path).
SER_LOSS_BURST_CUT = 0.85
SER_LITE_CUT = 0.80
UNKNOWN_DELAY_RATIO = 1.35

# Mechanisms VELA std.mech names that gift onto this engine.
# posture: observe = flagship-safe compose; review = writes cwnd (ablation).
STDLIB_MECHANISMS: dict[str, dict[str, Any]] = {
    "Detect": {
        "reads": ["rtt", "epoch"],
        "writes": ["reconfig"],
        "cuts": "none",
        "phase": "ack",
        "posture": "observe",
        "leoaware": {
            "symbol": "LeoAwareCCA._detect_reconfig",
            "score_threshold": HOUSE_DETECT_SCORE,
            "cooldown_s": HOUSE_DETECT_COOLDOWN_S,
            "observe_log": "LeoAwareCCA.obs_detect_events",
            "hooks": [
                "classify_detect_overfire",
                "detect_overfire_hook",
            ],
            "note": (
                "Endpoint fusion + on_loss ep:loss_burst. Path HO is "
                "fail-closed (never a live detect input)."
            ),
        },
    },
    "SoftReprobe": {
        "reads": ["reconfig", "prior"],
        "writes": ["cwnd", "min_rtt", "bw", "epoch"],
        "cuts": "hard",
        "phase": "epoch",
        "posture": "observe",
        "leoaware": {
            "symbol": "LeoAwareCCA._enter_reprobe",
            "house_endpoint_cut": HOUSE_ENDPOINT_CUT,
            "explore_rtt_mult": 1.15,
            "fill_rtt_mult": 1.85,
            "ser_loss_burst_cut": SER_LOSS_BURST_CUT,
            "ser_lite_cut": SER_LITE_CUT,
            "note": (
                "Load-bearing on RttHop and Flicker. SoftFlicker 0.85 cannot "
                "undo SoftReprobe 0.58. Do not retune the house cut."
            ),
        },
    },
    "OCE": {
        "reads": ["bw", "delay_ratio"],
        "writes": ["cwnd"],
        "cuts": "soft",
        "phase": "ack",
        "posture": "review",
        "leoaware": {
            "symbol": "LeoAwareCCA._oce_until / _oce_commit",
            "era": "v3.7 ope_v36 (not Current)",
            "note": (
                "Transactional capacity echo after SER family. Review-only "
                "for VELA flagships. Current product lock is FillGap v3.17."
            ),
        },
    },
    "DualGateGuard": {
        "reads": ["goodput", "p95"],
        "writes": ["chase_gain"],
        "cuts": "none",
        "phase": "both",
        "posture": "observe",
        "leoaware": {
            "symbol": "leo_cc.observability.dual_gate_bars",
            "bars": {
                "gp_mean": PRODUCT_GP_BAR,
                "p95_mean": PRODUCT_P95_BAR,
                "terr_gp": PRODUCT_TERR_GP_BAR,
            },
            "path_profile": PRODUCT_PATH_PROFILE,
            "seeds": list(PRODUCT_SEEDS),
            "duration_s": PRODUCT_DURATION_S,
            "current_lock": {
                "name": "v3.17 FillGap",
                "gp": FILLGAP_GP_LOCK,
                "p95": FILLGAP_P95_LOCK,
            },
            "note": (
                "Absolute dual-gate on starlink_v1. --fast is not this gate. "
                "Means only; no dish Mbps."
            ),
        },
    },
    "SoftFlicker": {
        "reads": ["reconfig", "delay_ratio"],
        "writes": ["cwnd"],
        "cuts": "soft",
        "phase": "epoch",
        "posture": "review",
        "leoaware": {
            "symbol": None,
            "proposed_cut": 0.85,
            "hooks": [
                "classify_handover_flicker",
                "handover_flicker_hook",
            ],
            "note": (
                "Review-only. Seed-7 45s dump vs SoftReprobe 0.58. Use "
                "handover_flicker_hook to label Flicker vs RttHop; do not "
                "ship SoftFlicker as flagship."
            ),
        },
    },
    "IntervalBw": {
        "reads": ["delivery", "epoch"],
        "writes": ["bw"],
        "cuts": "none",
        "phase": "ack",
        "posture": "observe",
        "leoaware": {
            "symbol": "LeoAwareCCA.bw_est / delivered_marks",
            "note": "Endpoint delivery samples; invalidated on SoftReprobe.",
        },
    },
    "TypedLoss": {
        "reads": ["loss", "delay_ratio"],
        "writes": ["cwnd"],
        "cuts": "hard",
        "phase": "ack",
        "posture": "observe",
        "leoaware": {
            "symbol": "LeoAwareCCA.on_loss",
            "unknown_delay_ratio": UNKNOWN_DELAY_RATIO,
            "hooks": ["classify_loss_taxonomy", "loss_taxonomy_hook"],
            "note": (
                "Mobility hold / Congestive cut / Unknown requires "
                f"delay_ratio > {UNKNOWN_DELAY_RATIO}."
            ),
        },
    },
}

# Gift compose lists VELA already names against this engine.
GIFT_COMPOSE = {
    "Reach_flagship": {
        "compose": ["Detect", "SoftReprobe"],
        "posture": "observe",
        "note": "Observe-only passthrough onto LeoAware house path.",
    },
    "LeoAwareOCE_ablation": {
        "compose": ["Detect", "SoftReprobe", "OCE", "DualGateGuard"],
        "posture": "review",
        "note": "Review-only. OCE writes cwnd. Not Current.",
    },
    "ReachSoftFlicker_archive": {
        "compose": [
            "Detect",
            "SoftReprobe",
            "Calendar",
            "IntervalBw",
            "WriteBudget",
            "SoftFlicker",
            "DualGateGuard",
        ],
        "posture": "review",
        "note": "Archived SoftFlicker 0.85 search point. Not flagship.",
    },
}


def mechanism_declaration() -> dict[str, Any]:
    """Stable JSON schema VELA / OrbitStack can import or diff."""
    return {
        "schema": "leoaware.vela_std_mech/v1",
        "package_version": __version__,
        "current_cca": "v3.17 FillGap",
        "current_means": {"gp": FILLGAP_GP_LOCK, "p95": FILLGAP_P95_LOCK},
        "house": {
            "endpoint_cut": HOUSE_ENDPOINT_CUT,
            "detect_score": HOUSE_DETECT_SCORE,
            "detect_cooldown_s": HOUSE_DETECT_COOLDOWN_S,
            "unknown_delay_ratio": UNKNOWN_DELAY_RATIO,
            "near_ho_window_s": NEAR_HO_WINDOW_S,
            "reconfig_kinds": list(RECONFIG_KINDS),
            "path_profile": PRODUCT_PATH_PROFILE,
            "dual_gate": {
                "gp_mean": PRODUCT_GP_BAR,
                "p95_mean": PRODUCT_P95_BAR,
                "terr_gp": PRODUCT_TERR_GP_BAR,
                "seeds": list(PRODUCT_SEEDS),
                "duration_s": PRODUCT_DURATION_S,
            },
        },
        "std_mech": STDLIB_MECHANISMS,
        "gift_compose": GIFT_COMPOSE,
        "observe_hooks": [
            "classify_detect_overfire",
            "detect_overfire_hook",
            "classify_loss_taxonomy",
            "loss_taxonomy_hook",
            "classify_handover_flicker",
            "handover_flicker_hook",
        ],
        "laws": [
            "Do not retune SoftReprobe house cut 0.58 to make VELA look good.",
            "Do not mark Current / paid from observe hooks.",
            "Do not mix ope_v36 OCE means with starlink_v1 FillGap Current.",
            "Means only. No dish / PHY Mbps.",
            "Constructor defaults stay use_fill_gap=False / use_openslot=False.",
        ],
    }


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    decl = mechanism_declaration()
    if argv and argv[0] in ("--names", "-n"):
        print("\n".join(sorted(decl["std_mech"])))
        return 0
    print(json.dumps(decl, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
