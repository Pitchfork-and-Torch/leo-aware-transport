# LeoAware / OrbitStack algorithm-notes polish (2026-09-22)

Source of truth: `Pitchfork-and-Torch/leo-aware-transport` package **0.3.24**;
product CCA lock unchanged: **v3.17 FillGap** on `starlink_v1` **82.45 / 76.26**.
Grok CLI `--model grok-4.7` TUI failed in this executor (os error 6 / no TTY);
notes drafted from repo docs + integrity surface. No CCA retune.

## Cite Current correctly

1. Always pair FillGap means with BBR 82.44 / 76.66 and terr floor 79.05 @ ~46 ms.
2. Say "multi-seed mean" (seeds 13,7,42,99,123). Never peak or single-seed as Current.
3. Crest 82.07 / 76.26 is ACCEPT, not Current. Do not lead marketing with Crest.
4. OCE / WetLinks / leocc_v1 / coupled-RNG are other eras — name the path profile.
5. Refuse dish PHY Mbps and any "10x" dish copy.

## Constructor / product path honesty

6. `LeoAwareCCA()` defaults: `use_fill_gap=False`, `use_openslot=False`.
7. Current numbers come from `python3 -m experiments.run_starlink` with FillGap+OpenSlot opted in.
8. Endpoint-only product path: `use_path_hints=False`. Direct/ASCENT-D assist is research.
9. Soft-QIR stays alpha=0.20 / 25 ms. Dual-gate bars frozen: gp >= 75, p95 <= 138.8.
10. Do not promote v3.18 SoftCeil, v3.21 loss-tax, or leftover observe hooks to Current.

## Path-hint integrity surface (0.3.22–0.3.24)

11. ROLE is a single printable ASCII token: no whitespace, newlines, or `:`.
12. Encode rejects negative / non-finite capacity, RTT, freeze, next_capacity.
13. Parse ignores non-finite or negative wire metrics and negative epochs; epoch is non-negative int.
14. `on_path_hint` ignores non-finite capacity and freeze_remaining_s (fail closed).
15. Congestive enqueue loss must `on_sent` before `on_loss` (never-sent inflight).
16. `path_hint_mode="direct"` edge-gates like ascent_d (no per-slot freeze thrash).

## OrbitStack landing (marketing tree)

17. Ship chrome honesty: `#ver-*` fail-closed, visualViewport progress, live reduced-motion.
18. Keep no-JS `.reveal` fallback and progress.json empty/error a11y (do not regress main).
19. New result tabs only after a house eval JSON exists; never invent dual-gate wins.
20. Deploy path: `deploy.ps1` / `wrangler pages deploy public --project-name=orbitstack-jonbailey`.

## Do not

- Retune CCA math from the orbitstack marketing tree.
- Mix eras in one Current claim.
- Squash GrokForge sealed-package refresh onto orbitstack `main`.
- Touch twitter/the-algorithm or post Soft Knock / Clarity.
