"""Direct on_path_hint must ignore bad RTT and epoch values.

Encode and parse already reject these. path_hint_mode=direct calls
on_path_hint with the raw fields and used to skip those checks.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from leo_cc.ccas import LeoAwareCCA  # noqa: E402


def _cca() -> LeoAwareCCA:
    cca = LeoAwareCCA()
    cca.use_path_hints = True
    return cca


def test_inf_rtt_does_not_stick_reprobe() -> None:
    cca = _cca()
    cca.on_path_hint(1.0, True, rtt_s=float("inf"), epoch=1, capacity_bps=80_000_000)
    assert math.isfinite(cca.reprobe_until)
    assert cca.reprobe_until < 1.5
    # Infinite BDP used to lift cwnd to prior_bdp * 0.95 (22800) instead of the cut.
    assert cca.cwnd < 12_000
    assert cca.hint_epoch == 1
    assert cca.reconfigs_detected == 1


def test_nan_and_string_inf_rtt_ignored() -> None:
    for bad in (float("nan"), "inf", "nan", True):
        cca = _cca()
        cca.on_path_hint(1.0, True, rtt_s=bad, epoch=2)  # type: ignore[arg-type]
        assert math.isfinite(cca.reprobe_until), bad
        assert cca.reprobe_until < 1.5, (bad, cca.reprobe_until)


def test_negative_rtt_ignored() -> None:
    cca = _cca()
    cca.on_path_hint(1.0, True, rtt_s=-5.0, epoch=1)
    assert math.isfinite(cca.reprobe_until)
    assert cca.reprobe_until < 1.5


def test_negative_epoch_does_not_rewind() -> None:
    cca = _cca()
    cca.on_path_hint(1.0, True, epoch=4, capacity_bps=50_000_000)
    assert cca.hint_epoch == 4
    cca.on_path_hint(2.0, True, epoch=-5, capacity_bps=50_000_000)
    assert cca.hint_epoch == 4


def test_bool_and_float_epoch_ignored() -> None:
    cca = _cca()
    cca.on_path_hint(1.0, True, epoch=4)
    cca.on_path_hint(2.0, True, epoch=True)  # type: ignore[arg-type]
    assert cca.hint_epoch == 4
    cca.on_path_hint(3.0, True, epoch=3.7)  # type: ignore[arg-type]
    assert cca.hint_epoch == 4


def test_epoch_zero_and_finite_rtt_still_apply() -> None:
    cca = _cca()
    cca.on_path_hint(1.0, True, epoch=0, rtt_s=0.05, capacity_bps=80_000_000)
    assert cca.hint_epoch == 0
    assert math.isfinite(cca.reprobe_until)
    assert cca.reconfigs_detected == 1
    assert cca.hint_capacity_bps == 80_000_000
    # A usable RTT sizes the post-hint window from BDP. An ignored RTT leaves the soft cut.
    assert cca.cwnd > 20_000


if __name__ == "__main__":
    test_inf_rtt_does_not_stick_reprobe()
    test_nan_and_string_inf_rtt_ignored()
    test_negative_rtt_ignored()
    test_negative_epoch_does_not_rewind()
    test_bool_and_float_epoch_ignored()
    test_epoch_zero_and_finite_rtt_still_apply()
    print("PASS test_on_path_hint_rtt_epoch")
