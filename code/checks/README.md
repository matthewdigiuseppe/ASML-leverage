# Numerical checks

Brute-force checks of the results in the paper. Run any script with `python3 -I <script>.py`
(numpy and scipy required for a few). Scripts were written by independent adversarial verifiers
and test the published statements, including tie cases. No solver uses the formula it checks.
Appendix C of the paper (`paper/sections/B_numerics.tex`) describes each check.

## Extension note (v3): coordination, compensation and exchange

These scripts check the results of the extension note (`paper/extension/exchange_note.tex`). Labels are
the note's. Each `v3_*` script finishes in under 30 seconds. Unlike the v2 scripts, the `v3_*`
scripts were written by the same author as the proofs. The `v3i_*` scripts were written afterwards by a
separate adversarial verifier that was asked to refute the note; they are kept as it wrote them. The
note's Appendix B lists what that check found.

| Script | Result(s) in the note | Label(s) |
|:--|:--|:--|
| `v3_three_prices.py` | Three prices for a European decision (no coordination, coordination, compensation) on six decision rules, and the Council rows of the note's first table | `prop:prices`, `tab:xprices` |
| `v3_pooled_slack.py` | Pooling the exit option: bites and reversible concessions in the national and compensation regimes, the sign of the gain from pooling, and the effective premium under a transfer capacity | `prop:pooling`, `rem:capacity` |
| `v3_exchange.py` | Threat-system benchmark, no exchange without binding, no unilateral binding, the form of an exchange, existence of gains, and deviations with and without a snap-back; reproduces the note's example table and the stake figures of its enforcement section | `lem:threat`, `prop:exchange`, `prop:enforce`, `tab:xexample` |

| Independent script | What it tests | Time |
|:--|:--|:--|
| `v3i_prices.py` | `prop:prices` (a) to (c) on all 188 monotone decision rules with two to four members, offers with exact infinitesimals | 35 s |
| `v3i_prices_richer.py` | `prop:prices` (f): exhaustive profile-contingent offers for two members, the proof's construction on 464 games, random profile-contingent offers on three members | 20 s |
| `v3i_coordination_example.py` | The majority-of-three example in which coordination raises the price and lowers Europe's joint payoff (reuses `v3i_prices.py`) | 1 s |
| `v3i_pooling.py` | The accounting of `prop:pooling`; `rem:capacity` with the partners acting as one; examples with partners acting separately, where the remark's formula does not apply | 8 s |
| `v3i_exchange.py` | `lem:threat`, `prop:exchange`, `prop:enforce` on 785 parameter sets, 525 of them engineered edge cases, including payments to stop a release | 2 min |
| `v3i_tables.py` | The Council rows of `tab:xprices` and every entry of `tab:xexample` | 2 s |

In `v3_exchange.py`, `k` and `m` are the linear and quadratic coefficients of the binding cost `s(b)`,
and `c`, `a`, `p` those of the assurance cost `h(x)`.

## Current draft (v2)

Labels as in `notes/v2/resolutions.md` and the current paper. Results are named rather than numbered,
because LaTeX numbers them by order of appearance. Each script finishes in under 30 seconds.

| Script | Result(s) in the current draft | Label(s) |
|:--|:--|:--|
| `v2_m1_lemma1.py` | Bidding benchmark lemma, including the alternating-raise claim in Appendix B | `lem:bidding` |
| `v2_m1_prop1.py` | Bargaining with an outside option and rupture risk, and its corollary (threshold and channels); also the alternative exit timing (footnote), convergence near beta = 1, and the sign of P* | `prop:master`, `cor:master` |
| `v2_m3_prop2.py` | Slack principle, rationing corollary, policing a hedge (part (b) of the counter-threats proposition); also the burning example, a newly credible instrument (excess up to 4.91 over the initial credible set) and bundle-capped credibility | `prop:slack`, `cor:rationing`, `prop:counter` |
| `v2_rupture_bite.py` | Remark on slack under rupture risk, bite of a single withdrawal: 13,079 draws, 0 violations of B_psi <= u + min{d, Lambda_psi}; agreement with the slack principle's bite at lambda = 0 (8.9e-16); the text's example (Lambda = 1, Lambda_psi = 2.2, bite 1.8). The equality case and the one-budget part are not checked | `rem:rupture` |
| `v2_m3_prop2e.py` | Counter-threats (part (a) of the counter-threats proposition); loads the solver from `v2_m3_prop2.py` | `prop:counter` |
| `v2_m3_prop3.py` | Conditionality is the price of concessions, including part (d) | `prop:conditionality` |
| `v2_m4_prop4.py` | Preventive control, parts (a)-(c) of its corollary, and the special case stated after the proposition | `prop:control`, `cor:control` |
| `v2_m4_prop4_china.py` | Part (d) of the preventive-control corollary (counter-threats against a transfer); imports `v2_m4_prop4.py` | `cor:control` |
| `v2_m4_cuts_windows.py` | Spent and self-limiting cuts (part A) and windows (part B) | `lem:selflimit`, `cor:windows` |
| `v2_m4_selfbind.py` | Self-binding and dual key; imports `v2_m4_prop4.py` | `rem:bind` |
| `v2_m4_prop5.py` | Breakdown | `prop:breakdown` |
| `v2_m2_remarks_GFE.py` | Gatekeeper, firm between jurisdictions, blocking minorities, and the arithmetic in Table `tab:council`; reads population shares from `pop_check.py` (keep it in this folder) | `rem:gatekeeper`, `rem:firm`, `rem:council` |
| `council_revealed_blocking.py` | Blocking minorities and the Council arithmetic in `sec:council` and `app:scenario`: scenario coalition and its completions, revealed-position orderings, supermajority norms, exact Shapley-Shubik and Banzhaf indices, 2026 Council weights and EUROPOP2023 projections for 2029-2031 | `rem:council` |
| `v2_m2_prop6_holdup.py` | Pain and rupture (hold-up) | `prop:pain` |
| `v2_m2_interruption.py` | Interruption, including the timing variants (a)-(c) proved in Appendix B | `cor:interrupt` |

The v2 scripts' comments use the numbering of the verification reports
(`notes/v2/verify_m1.md` to `verify_m4.md`), which differs from the paper:

| Name in script comments | Result in the current draft |
|:--|:--|
| Proposition 2 (a)-(d), (f) in `v2_m3_*` | Slack principle (a)-(c), rationing corollary, counter-threats proposition (b); old (c)(iv) is slack principle (d) |
| Proposition 2(e) | Counter-threats proposition (a) |
| Proposition 3 in `v2_m3_prop3.py` | Conditionality proposition (`prop:conditionality`) |
| Proposition 4 and corollaries (i)-(iv), (v) in `v2_m4_*` | Preventive control (`prop:control`); its corollary's parts (a)-(c) are (i)-(iii), (iv) is the special case, part (d) is (v) |
| Lemma on multi-period cuts; windows corollary | `lem:selflimit`; `cor:windows` |
| Remark on self-binding vs dual key | `rem:bind` |
| Proposition 5 in `v2_m4_prop5.py` | Breakdown (`prop:breakdown`) |
| Remarks G, F, E | `rem:gatekeeper`, `rem:firm`, `rem:council` |
| Proposition 6 in `v2_m2_prop6_holdup.py` | Pain and rupture (`prop:pain`) |
| Interruption corollary | `cor:interrupt` |

In the scripts, `k` or `K_I` denotes the issuing cost and the investment cost (`iota` and `K` in the
paper), `w` the value per unit of slack (`nu`), and `w_b` or `omega_b` the rupture weight (`psi`).
In `v2_m4_prop4_china.py`, `r`, `gam*r` and `H_C` are China's punishment `r^c`, its execution cost
`e^C(r^c)` and its gain `z_C` when Europe keeps control; in `v2_m4_prop5.py`, `s0` is the purchase
cutoff `s_P`; in `v2_m1_lemma1.py`, `dU` and `dC` are the drop levels `hat z_U` and `hat z_C`.

## Earlier draft (v1): superseded

The scripts below check the results of an earlier draft of the paper. Those results were revised or
replaced in the current draft, so the numbering in this table does not match the paper. They are
kept for the record.

| Script(s) | Result in the earlier draft |
|:--|:--|
| `lemma1_check.py` | Lemma 1 (credible conditionality) |
| `prop1_check.py`, `coh_prop1_random.py`, `coh_static.py` | Proposition 1 (exit premium) |
| `prop2_abcd_check.py` | Proposition 2 (a)-(d) (protocol bounds) |
| `prop2_ef_check.py`, `coh_protocol_e*.py` | Proposition 2 (e)-(f) |
| `prop3_check.py` | Corollary 2 (determinants of leverage) |
| `v_lemma2_prop4.py`, `v_prop4_classify.py`, `v_lemma3.py` | Lemmas 2-3, Proposition 3 (preventive control) |
| `v_cor2.py`, `v_cor2_classify.py`, `coh_windows.py`, `tperiod_quick.py` | Corollary 3 (windows) |
| `v_prop5.py`, `v_prop5_examples.py`, `coh_breakdown*.py` | Proposition 4 (breakdown) |
| `v_remark1.py`, `coh_dynamic_misc.py` | Remark 1 (self-binding) and misc. |
| `nested_ab.py`, `nested_check.py`, `nested_stats*.py`, `pop_check.py` | Proposition 5 (nested chokepoints, Council arithmetic) |
| `council_revealed_blocking.py` | Proposition 5(c), blocking minorities (also used for the current draft; see above) |
| `holdup_a.py`, `holdup_b.py`, `holdup_abs.py`, `holdup_buffer.py`, `coh_holdup_dir.py` | Proposition 6 (time to pain) |
| `hedge_check.py` | Corollary 4 (marginal deterrence) |
| `misc_cex.py` | Counterexamples to earlier draft statements |

Note: these scripts use the earlier numbering in their comments (e.g. "Prop 4" for preventive
control, "Prop 5" for breakdown, "Prop 8" for marginal deterrence).
