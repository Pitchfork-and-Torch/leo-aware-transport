#!/usr/bin/env python3
"""VELA std.mech declaration + handover-flicker gift. Observe only."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from leo_cc import __version__
from leo_cc.ccas import LeoAwareCCA
from leo_cc.mech_decl import (
    GIFT_COMPOSE,
    HOUSE_ENDPOINT_CUT,
    STDLIB_MECHANISMS,
    mechanism_declaration,
)
from leo_cc.observability import (
    RECONFIG_KINDS,
    classify_handover_flicker,
    handover_flicker_hook,
)


REQUIRED_MECHS = ("Detect", "SoftReprobe", "OCE", "DualGateGuard", "SoftFlicker")


def test_declaration_schema_stable():
    decl = mechanism_declaration()
    assert decl["schema"] == "leoaware.vela_std_mech/v1"
    assert decl["package_version"] == __version__
    assert decl["current_cca"] == "v3.17 FillGap"
    assert decl["house"]["endpoint_cut"] == HOUSE_ENDPOINT_CUT == 0.58
    assert decl["house"]["detect_score"] == 1.65
    assert decl["house"]["detect_cooldown_s"] == 0.42
    assert set(decl["house"]["reconfig_kinds"]) == set(RECONFIG_KINDS)
    for name in REQUIRED_MECHS:
        assert name in decl["std_mech"], name
        assert name in STDLIB_MECHANISMS
    assert "handover_flicker_hook" in decl["observe_hooks"]
    assert "classify_handover_flicker" in decl["observe_hooks"]
    # JSON-serializable (VELA / OrbitStack import surface)
    raw = json.dumps(decl, sort_keys=True)
    assert "SoftReprobe" in raw
    assert "0.58" in raw
    print("ok: mech_decl schema stable; house SoftReprobe cut 0.58")


def test_gift_compose_lists_named():
    assert "Detect" in GIFT_COMPOSE["Reach_flagship"]["compose"]
    assert "SoftReprobe" in GIFT_COMPOSE["Reach_flagship"]["compose"]
    assert GIFT_COMPOSE["Reach_flagship"]["posture"] == "observe"
    assert GIFT_COMPOSE["LeoAwareOCE_ablation"]["posture"] == "review"
    assert "OCE" in GIFT_COMPOSE["LeoAwareOCE_ablation"]["compose"]
    print("ok: gift compose lists name Detect/SoftReprobe/OCE")


def test_softreprobe_not_retuned_on_cca():
    cca = LeoAwareCCA()
    assert cca.score_threshold == 1.65
    assert cca.detect_cooldown == 0.42
    assert cca.use_fill_gap is False
    assert cca.use_openslot is False
    # Declaration cut matches load-bearing endpoint SoftReprobe.
    assert HOUSE_ENDPOINT_CUT == 0.58
    print("ok: CCA defaults untouched; SoftReprobe house cut stays 0.58")


def test_handover_flicker_labels_hop_vs_flicker():
    events = [
        {
            "t": 12.05,
            "reason": "rtt_mad+ack_ia+loss_rtt",
            "score": 2.4,
            "n_reasons": 3,
            "source": "fusion",
            "cluster_n": 3,
            "rtt_ratio": 1.4,
            "dt_last_detect": 8.0,
        },
        {
            "t": 20.0,
            "reason": "loss_burst",
            "score": 1.4,
            "n_reasons": 1,
            "source": "on_loss",
            "cluster_n": 2,
            "rtt_ratio": 1.02,
            "dt_last_detect": 1.5,
        },
        {
            "t": 40.0,
            "reason": "loss_burst",
            "score": 1.4,
            "n_reasons": 1,
            "source": "on_loss",
            "cluster_n": 2,
            "rtt_ratio": 1.01,
            "dt_last_detect": 1.6,
        },
    ]
    hos = [12.0]
    clf = classify_handover_flicker(events, hos)
    assert clf["rtt_hop_n"] == 1
    assert clf["flicker_n"] == 2
    assert clf["events"][0]["reconfig_kind"] == "RttHop"
    assert clf["events"][1]["reconfig_kind"] == "Flicker"
    assert clf["events"][2]["reconfig_kind"] == "Flicker"
    # empty HO list -> Unknown (no ground truth)
    unk = classify_handover_flicker(events, [])
    assert unk["unknown_n"] == 3
    assert all(e["reconfig_kind"] == "Unknown" for e in unk["events"])
    print("ok: handover_flicker labels RttHop vs Flicker vs Unknown")


def test_handover_flicker_hook_never_marks_current():
    events = [
        {"t": 12.0, "reason": "loss_burst", "score": 1.4, "n_reasons": 1, "source": "on_loss"},
    ]
    hook = handover_flicker_hook(
        leo_snaps=[{"seed": 13, "obs_detect_events": events, "handovers": [12.0]}],
        handovers_by_seed={13: [12.0]},
        leo_gp=82.45,
        leo_p95=76.26,
    )
    assert hook["current_paid"] is False
    assert hook["current_stays"] == "v3.17 FillGap"
    assert hook["softceil_decision"] == "REJECT"
    assert hook["gates"]["bump_current"] is False
    assert hook["hook"] == "handover_flicker"
    assert set(hook["reconfig_kinds"]) == set(RECONFIG_KINDS)
    print("ok: handover_flicker_hook never marks Current / paid")


def main() -> int:
    test_declaration_schema_stable()
    test_gift_compose_lists_named()
    test_softreprobe_not_retuned_on_cca()
    test_handover_flicker_labels_hop_vs_flicker()
    test_handover_flicker_hook_never_marks_current()
    print("ALL PASS: mech_decl + handover_flicker gift")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
