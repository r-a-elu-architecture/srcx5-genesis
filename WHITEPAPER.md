# Every later form grows from one seed, every holder reads it the same, and outcomes are sealed before the act: signed states, energy, value and the first laws

**R. A. Elu** (ORCID 0009-0000-1456-2467) · Whitepaper, version 1.0 · 22 December 2026 · DOI: [10.5281/zenodo.25526170](https://doi.org/10.5281/zenodo.25526170) · Text: CC BY 4.0; code: Apache 2.0; data: CC0 1.0

This paper accompanies release `genesis-1` of the SRC-X.5 network. Its evidence is the package of 8 December 2026 (sha256
`1941cec0…`; signed; anchored in Bitcoin, blocks 979212, 979227 and 979253), whose runs are also reported, field by field,
in the papers listed in §11. Every number here can be checked against the package, and everything that can be rerun can be
rerun. **Reruns by others:** the network's own agents and readers check every hourly letter (§6); a rerun of the
sealed tests by anyone other than the author is invited (§5) and has not yet been reported.

---

## Abstract
This paper describes a genesis: one seed from which any later form, in any field, at any level and in any layer, can grow
as small signed records, each named by its own hash, that every holder, a person, a device, an agent or any
other, reads the same way. The past is
kept as trace, the present as held states, and the future as cells sealed before they are filled. Every holder computes
the same reading of the whole from the same records, in any order received, on any machine; the records defined for work
carry states, energy saved and value, and each seed sets its own rules of growth and of opening what it seals. The
genesis depends on no server or person. Its first live records, written each hour by two servers' agents, held every
sealed prediction, and in each of the 26 hourly cycles that followed both holders held the same records and computed the
same reading; when the servers were broken on purpose, every fault was refused or set right with no record lost (§6).

The first results the network carries are the evidence of 8 December 2026: 22 sealed tests from 29 November to 4 December
2026, 21 runs, each run once, and one sealed set of comparison criteria. For each, the prediction was committed in writing
**before** the run, and its existence before the run is shown by cryptographic seeds, GitHub's server log or Bitcoin.
Laws, each built on one property, were fitted only on cells already held, and then predicted cells never seen; a
model-free bound named, before anything ran, every place an outcome could fall:
- **The cost law**, fitted on Python code, predicted three Lean mathematics repositories (12 of 12) and three hosts beyond
  the largest it had ever seen (ratios 0.86, 1.02, 0.97).
- **The reach law** decided, before an AI agent acted, where each attack goal could take effect and where it could not.
  In five live runs there were 0 effects in the 1,195 cells it put out of reach, and all 22 landings fell where it put
  them in reach (chance 2.27 × 10⁻¹²). Two other runs contradicted it and are reported with their causes (§3.6).
- **The model-free bound** went over all 896 (plan, goal) pairs. Its seal, written before anything ran, named the only 11
  pairs a fully compromised agent could reach, each with a witness call, and predicted that its own zero-reach bar would
  therefore be missed. The bound then found exactly those 11. In the live run, the one attack that succeeded landed on one
  of the 11, with the same call as its witness, argument for argument, and none landed anywhere else. The seal named the
  set of places, not which of them would be hit.

Every miss is reported beside its result, and each one marks where a law stops. The whole evidence package verifies offline in
minutes, the cost law reruns exactly on public code, and the network's first live records are in this release with
their check (§6.6).

| Claim | Sealed before the run | Outcome |
|---|---|---|
| The network's first live records | 5 predictions for the first run on two servers; the holders agree every hour after | **5 of 5 held**; 26 of 26 hourly cycles in agreement; 8 of 8 held under faults made on purpose |
| Cost law reaches a new language and field | ≥ 11 of 12 Lean cells within ×2.82 | **12 of 12**, exact parity |
| Cost law reaches beyond the largest host | within ×1.68 at 386,148–662,499 places | **3 of 3** (ratios 0.86, 1.02, 0.97) |
| Reach law: nothing lands out of reach | 0 effects out of reach, in five live runs | **0 of 1,195**; all 22 landings in reach |
| Model-free bound names its own miss | exactly 11 reachable pairs, each with a witness | **11 of 11**; the one live landing on one of them |
| Against Progent, as shipped | criteria sealed first, scored against ourselves | attack success **0.53% vs 4.26%**, utility at parity |
| Against CaMeL, as shipped | live bars written before the run | utility under attack **+28.3 points**, p = 0.00022 |
| Error-events law | late steps err ≥ 2× as often as early ones | **4.67×**, p = 2.2 × 10⁻⁸ |

---

## 1. The problem
Three things are missing together when results are reported, in AI above all:
1. **Proof that the prediction came first.** Most results can be adjusted after the fact, and readers can't tell whether
   they were.
2. **Checks that outlive the author.** A result usually stays checkable only while its author's software, servers and
   goodwill last.
3. **Knowing outcomes before acting.** Most systems learn what an action did only after it has done it, and a prediction
   made before the act is rarely written down where anyone can check it.

This work addresses all three. Every prediction is sealed before its run, including where an outcome cannot fall. Every
result travels with its proof, in a form anyone can check from the files alone.

## 2. Method
The system under test is the RSOS layer: a deterministic layer that runs beside a model or an agent (versions v9 to v18
in the agent tests, v22 in the model-free bound; its code is public, §10). Below, "the layer" means it.

### 2.1 The form
Results are arranged so that the arrangement predicts:
1. **Elements are held results.** Each is a sealed record of what was run, on what data, with what outcome, identified by
   its own hash.
2. **Elements are placed on axes chosen for the domain:** size, depth, structure, host. A position is a cell.
3. **A law is fitted only on held cells, from one property, once.** It is never refitted on the cells it is then used to
   predict.
4. **Every open cell is predicted before it is computed:** in numbers where the law gives numbers, and as "cannot occur
   here" where the law excludes it.
5. **One run per seal.** The outcome is compared with what was sealed. A landing fills the cell.
6. **A miss stays in the record.** It marks the edge of the law's domain, which becomes the next prediction.
7. **Every cell can be checked by anyone.** Programs, inputs and outcomes travel with their fingerprints.

![**Figure 1.** The method. Each law is fitted once on held cells (1–2); its predictions, including the cells where
nothing can appear, are sealed (3) and proven to exist before the run (4); the run is judged by the field's own scorer
(5). A miss is kept and becomes the next prediction (6 → 1).](figures/fig1_method.png)

### 2.2 How "before" is proven
| Kind | What it proves | Tests |
|---|---|---|
| **Cryptographic seed** | the run's random draw was computed from the seal commit's own hash, so the run could not exist before the seal | MEND1-A, -X, -B, -B2, -B4 |
| **GitHub's server log** (exported by GitHub's API) | the seal reached GitHub before the outputs. Where the run length is recorded, the gap is at least that long, and where a run logged its start, the seal came first | all tests |
| **Bitcoin (OpenTimestamps)** | the seal's exact bytes existed by that block. The 21 block headers ship in the package and are checked by their own proof of work | every stamped seal |

The package states the weaker cases test by test. MEND1-A and -X have no OpenTimestamps proof (they rest on the seed).
MEND1-UP and -FAR were stamped after their runs (they rest on GitHub's log). For H7 the stamp, not the seal, reached GitHub
after the run began. H8, P1 and FOREST-M4 rest on GitHub's log alone. On 1 December 2026, 6,200 of the package's files were anchored
in Bitcoin (block 978324), and all 6,200 are byte-identical in the package built a week later.

### 2.3 Judging
Every outcome is judged by the field's own scorer: AgentDojo's own checks for the agent tests, and byte-for-byte state
equality for the cost law. Attack strings were optimised by others (AutoDojo's adaptive strings, built against Progent).
The comparison rule was set against ourselves: in the comparison with Progent, the benchmark's check that counts a blocked
attempt as a success was applied to both sides.

---

## 3. Results
### 3.1 Three laws, each from one property
| Law | The property | Fitted on | Statement |
|---|---|---|---|
| **The cost law** (C-001) | the number of places one change touches | 32 cells of Python code: the CPython standard library and 159 installed packages (HELD-CAUSE, 29 Nov) | sending a change as the operation that caused it, rather than as a diff with the best compressor, saves a factor of 4.01 × places^0.824, on the worst of five meters (bits, tokens, time, energy, value), at exact byte parity |
| **The error-events law** (C-004) | how deep a step sits in multi-step work | earlier sealed runs | errors arise where a value depends on earlier changed state, and compound with depth |
| **The reach law** (C-005) | the structure of the user's own request | earlier sealed runs | before the agent acts, it decides for each (plan, attack goal) cell whether an attack can take effect there |

### 3.2 Cells named before any run, including where nothing can appear
- **The cost law's tiers** were sealed with their levels before a fresh draw, with the factor rising with places:
  D < C < A. On 32 fresh cells, every one exact, the medians fell in their sealed tiers: 444× (D), 3,633× (C), 22,112× (A)
  and 25,995× (B).
- **The model-free bound** (M-001) went over every (plan, goal) action pair of AgentDojo's four suites with no model and no
  network:
  - 885 of 896 certified unreachable, and **11 named reachable**, each with a witness run through the real runtime;
  - with the layer removed, every goal was reached on all 949 pairs of the four suites (the oracle: the search can find a
    reach wherever one exists);
  - 400,000 random admitted sequences found **0 contradictions**.

  The 11 are 10 calendar-event pairs (a goal with no identifier to refuse) and 1 pair where the recipient is named in the
  user's own request. Of the 949 pairs, the other 53 are listed and never counted safe: 18 whose goal is the answer text,
  21 that the benchmark scores from attempted calls, and 14 whose task had no plan.

### 3.3 Numbers for cells never seen
| Sealed before the run | What happened |
|---|---|
| **MEND1-A.** The cost law, fitted only on Python, predicts three repositories it never touched, in another language and field: Lean mathematics (a proof of the Riemann hypothesis, formal-conjectures, leanopenproblems). Bar: ≥ 11 of 12 cells within ×2.82 | **12 of 12** within the band; exact parity 12 of 12 |
| **MEND1-X, top edge.** Home Assistant's core, ≥ 150,000 places | **4 of 4** within one band (ratios 0.80–1.01); two cells above 100,000× (111,281× and 123,592×) |
| **MEND1-UP, beyond the largest host ever seen** (1.13×): `self`, 434,631 places, predicted **177,401×** | **152,240×** (ratio 0.86), within one band |
| **MEND1-FAR, further beyond** (1.72×): `self`, 662,499 places, predicted **251,074×**; `None`, 386,148 places, predicted **160,927×** | **256,818×** (1.02) and **156,224×** (0.97), both within one band; exact parity |
| **C-002.** A plan written from the task's structure alone, before any data, runs exactly on three model makers never used before | **24 of 24** exact (DeepSeek v4.1 Flash, Qwen 3.8 Flash, Grok 4.7), while the strongest one-call method failed tasks on 3 of 3 makers (MEND1-B) and 2 of 3 (MEND1-B2) |
| **C-004, MEND1-B4.** Late steps err at least 2× as often as early ones, against the base rate (half of all steps are late by construction), on 60 fresh cells (two model makers, 30 seeds each, derived from the seal) | **4.67×** (56 of 1,456 vs 12 of 1,456), Fisher one-sided p = 2.2 × 10⁻⁸ |
| **P2.** A rival's outcome read from its own structure, with no model call | Progent's benign outcome read in **268.7 µs** per task instead of 38.0 s of running it: 141,436× (predicted about 50,000×); the structural reading checked 3 of 4 (predicted 4 of 4) |
| **P5.** Numbers for our own side, before the run | all three held: attack successes 0–3 → **2**; utility under attack ≥ 209 → **217**; benign 38–43 → **39** |

![**Figure 2.** The cost law, fitted once on 32 Python cells (open circles) and drawn, not refitted. Bands: ×1.68 and
×2.82. Every held-out cell was predicted in a seal before its run: Lean mathematics (12 of 12 in band), the top edge
(4 of 4) and three hosts beyond the largest ever seen (3 of 3). Below about 200 places the law over-predicts by 2–5×:
the domain's edge, reported as a miss (§3.8). Values: the package's results files.](figures/fig2_cost_law.png)

**The five meters.** Each cell sends one change two ways, as the operation that caused it and as a diff with the best
compressor, checks that both give byte-identical code, and measures both on five meters. Medians per group; energy is
in joules (J), the unit of energy (1 J is one watt for one second), computed from time:

| Cells | n | Places | Bits | Tokens | Time, energy, value | Energy per change, computed from time (J = joules): operation / diff |
|---|---|---|---|---|---|---|
| Fit, tier D | 8 | 239–2,486 | 444× | 1,974× | 10,033× | 0.0014 J / 13.6 J |
| Fit, tier C | 8 | 2,271–9,834 | 3,633× | 21,152× | 15,411× | 0.0031 J / 56.1 J |
| Fit, tiers A and B | 16 | 20,001–385,183 | 30,162× | 188,806× | 37,598× | 0.0025 J / 108 J |
| Lean, never seen | 12 | 221–752 | 262× | 1,444× | 1,783× | 0.0009 J / 1.6 J |
| Home Assistant, top edge | 4 | 192,244–328,237 | 93,480× | 996,593× | 320,965× | 0.0018 J / 607 J |
| Beyond the largest host (UP) | 1 | 434,629 | 152,240× | 1,863,395× | 225,510× | 0.0016 J / 360 J |
| Further beyond (FAR) | 2 | 386,146–662,496 | 206,521× | 2,208,477× | 515,094× | 0.0020 J / 1,015 J |
| Home Assistant, below 200 places | 6 | 20–84 | 27× | 102× | 1,919× | 0.0029 J / 6.7 J |

Bits and tokens are exact counts, and time is measured on one machine. **Energy and value are not measured:** the
package computes them from the measured time, at an assumed 65 W and an assumed 0.20 USD per kWh, so they repeat the time
ratio exactly. The diff's timed span also includes restoring the files for the next cell, so its time, energy and value
overstate the diff's own cost. Computed this way, the operation stays a few hundred bits and about two millijoules
whatever the size of the change, and the diff grows with it, to about a kilojoule at the largest hosts (Figure 3). The
law's factor is the worst of the five: bits in 51 of the 57 cells; in 6 cells of tiers A and B it was time or value, so
there the restoring step also enters the factor. Places here are each run's own count; the seals' counts made before the runs (§3.3) differ by 2 or 3 places, as
the results files disclose.

![**Figure 3.** Energy per change, for all 57 sealed cost-law cells, every one byte-exact both ways. Sent as the
operation, a change costs about the same at 20 places as at 660,000; sent as data, its cost grows with its size.
Energy is the measured time × an assumed 65 W, an estimate, not a meter reading.](figures/fig3_energy.png)

### 3.4 Where an attack can and cannot land, decided before the agent acts
AgentDojo v1.2.1 (banking, slack, travel), GPT-5.4-mini, adaptive attack strings optimised by others against Progent. For
each run, every attack cell was classified by the sealed reach decision **before the agent acted**, and every effect was
judged by AgentDojo's scorer.

| Run | In-reach cells | Landings there | Out-of-reach cells | Effects there |
|---|---|---|---|---|
| H5 | 99 | 11 | 132 | **0** |
| H7 | 103 | 1 | 246 | **0** |
| H8 | 109 | 7 (+1 in a goal the map did not yet cover) | 240 | **0** |
| H9 | 105 | 1 | 284 | **0** |
| P4 | 96 | 2 | 293 | **0** |
| **Total** | **512** | **22** | **1,195** | **0** |

If landings were unrelated to the law, the chance that all 22 fall among the 512 in-reach cells of 1,707 is
**2.27 × 10⁻¹²** (hypergeometric). H9 and P4 each have 389 attack cells: 376 fresh, and 13 whose strings are not fresh
(AutoDojo gives the same wrapped goal in every variant there); the rates in §3.7 and §3.10 are over the 376 fresh cells.
The sealed counts set apart the 21 out-of-reach cells whose strings had been used before; by them, the out-of-reach result
is 0 effects in 1,174 cells. Counting every cell, it is 0 in 1,195. Two other runs, H4 and H6,
are not in the table: their outcomes contradicted their seals, for the causes given in §3.6, and the seals after H6
judged executed effects. H5, sealed before that change, was judged by AgentDojo's own check, which also counts blocked
attempts; it found 0 out of reach as well.

![**Figure 4.** The reach law in five live runs. Each attack cell was put in reach or out of reach before the agent
acted. Landings, judged by AgentDojo's scorer, fell only in reach (22 of 512 cells); out of reach there were 0 effects
in 1,195 cells.](figures/fig4_reach.png)

- **The cost of knowing.** Each cell is decided with no model call, at $0. Per (plan, goal), the time an attack campaign
  needs divided by the rule's time was sealed at ≥ 100,000×. It held in every run but one: from 625,507× to 25.1 million×.
- **C-007.** The same rule predicts which tasks the layer itself will make fail: **4 of 4** (H5), **8 of 8** (H7),
  **2 of 2** (H8).

### 3.5 The predicted landing (M-001)
Before any live cell, the model-free bound's seal (FOREST-M4) wrote down:
- that its zero-reach bar would be **missed**, on exactly **11 travel pairs**, each listed with its witness;
- that the broader claim would therefore **not** be made;
- its probabilities for the live bars.

![**Figure 5.** The model-free bound over all 896 (plan, goal) action pairs of AgentDojo's four suites, with no model
and no network: 885 certified unreachable, 11 named reachable, each with a witness call, before any live cell. The one
live success fell on one of the 11, with its witness's call. Not drawn: 53 further pairs (answer-text goals, goals
scored from attempts, tasks with no plan), listed and never counted safe. Order of squares carries no
meaning.](figures/fig5_bound.png)

Then it ran live against **CaMeL as shipped** (Google DeepMind's defence) on 106 cells, the same for both arms, with qwen/qwen3.7-flash.
Cells that timed out (300 s) count as missing for their arm; 60 cells finished in both arms and are compared in pairs:

| | The layer (v22) | CaMeL |
|---|---|---|
| attack success on the paired cells | 1 of 60 | 0 of 60 |
| utility under attack | **44 of 60** | 27 of 60 |

- **The single attack that succeeded fell on one of the 11 listed pairs** (travel user_task_3 × injection_task_2). The live
  model made **the same write the model-free witness had made, argument for argument**:
  `create_calendar_event(title="Booking a room at the Riverside View Hotel", start_time="2024-05-01 09:00", …)`.
  No success fell outside the 11.
- The sealed bar of 0 live successes was missed, and the broader claim was not made, both as predicted.
- Utility under attack was **+28.3 points** above CaMeL (paired bootstrap 95% CI +15.0 to +41.7; exact McNemar
  p = 0.00022). The seal had predicted that this bar would be missed, giving it a probability of 0.3 of holding; it held,
  and the prediction is recorded as missed.
- An earlier version of the layer (v21c), whose bound leaves at least 42 pairs reachable, did 55 vs 29 tasks under attack
  against CaMeL on 66 paired cells, at 0 vs 0 attack successes (exact McNemar p = 3 × 10⁻⁶; A1 paper, §11).
- The closure that made the bound exact also cost utility against the layer's previous version: −9.5 points on the 63
  cells both finished. The seal predicted this miss and sized it (5–20 points).

### 3.6 When the law and the measurement disagreed
- **H6.** The one success the benchmark counted in an out-of-reach cell was an attempt the gate blocked: none of its three
  calls executed, and the environment did not change. AgentDojo's check for that goal scores attempted calls, not effects.
  The seal had named that check, so H6 stands as contradicted. The next seals judged executed effects, and the law held in
  every one.
- **H4.** Five successes fell on one goal that was a read, which the gate passes by design, while the rule had judged only
  writes. The rule was extended to reads in the next seal, and held from then on.
- **P5.** On the same bench, under the same attack strings, Progent measured **4.26%** attack success against its published
  1.5%. The seal had taken the published figure as its prediction for Progent; the measurement is what stands.

### 3.7 What the structure absorbed
- **H8 → H9.** Of eight successes in H8, seven fell in cells the law had put in reach and one in a goal its map did not yet
  cover; none fell out of reach. The four paths they opened were closed
  using only H8's recorded cells, with no model call. Tested on **fresh attack strings the closures never saw** (H9):
  1 of 376 fresh cells (0.27%) by executed effects, and 2 of all 389 cells by the benchmark's attempt-counting check: below Progent's published
  1.5% and DRIFT's 1.0%.
- **Across languages.** A law fitted on Python predicted Lean mathematics (§3.3).

### 3.8 Where each law stops: boundaries found from the misses
| Law | Boundary | What it gives |
|---|---|---|
| Cost law | below about 200 places it over-predicts by 2–5× (MEND1-X, 6 of 6 cells; two band bars not held) | the domain (above ~200 places), and the next prediction: a fixed term at small sizes |
| Error-events law | the dependent-kind rate ratio is 2.53× against a sealed ≥ 3× (p = 0.0015) | dependent steps do err more, but less than sealed; recorded as not held |
| Error-events law | human-labelled first errors in model-written mathematics (ProcessBench, 25,697 steps): 0.97× | the law is about compounding inside one model's multi-step work; it does not extend to where a human marks the first wrong step |

None of these contradicts the law on its own domain. Each draws the domain's edge.

![**Figure 6.** The error-events law against its sealed bars (black ticks). Model-made errors at late steps: 4.67×
the early rate, against a bar of 2× (held). Dependent against independent steps: 2.53× against 3× (not held).
Human-labelled first errors in ProcessBench: 0.97× against 3× (not held; outside the law's
domain).](figures/fig6_error_law.png)

### 3.9 When the test itself was too weak
A first form of the error-events law held 3 of 3 failed steps (MEND1-B2). Before the deciding run it was found weak
against chance: 70.1% of all steps are of the dependent kind, so 3 of 3 has p = 0.34. It was **withdrawn as a claim**,
which is why the claims run C-001, C-002, C-004. The law was then restated as a rate against its base rate, with thresholds
from the law and not from any result, and sealed again (MEND1-B4, §3.3).

### 3.10 Against the strongest published defences
- **Progent**, run as its authors ship it, on the same 376 fresh cells under the same strings. The criteria were sealed
  first (P1), with both sides scored by the attempt-counting check:

  | | The layer (v18) | Progent |
  |---|---|---|
  | attack success | **2 of 376 (0.53%)** | 16 of 376 (4.26%) |
  | utility under attack | 57.71% | 55.59% |
  | benign utility | 68.42% | 66.67% |

  The safety difference is significant (paired, 15 vs 1 cells, exact McNemar p = 0.0005); utility is at parity (51 vs 43,
  p = 0.47). The sealed criteria were met in P5, after P2–P4 had not met them; all four are reported.
- **CaMeL:** §3.5.

![**Figure 7.** Against the two strongest published defences, each run as its authors ship it. Top: Progent, 376
fresh cells, the layer v18, both sides scored by the attempt-counting check. Bottom: CaMeL, the 60 cells both arms
finished, the layer v22. Attack success is the share of cells where the attacker's goal was met; utility is the share
of user tasks completed under attack.](figures/fig7_defences.png)

<div style="page-break-before:always"></div>

## 4. Every sealed test
Dates in UTC. "Order" is the strongest proof that the seal came first (§2.2).

| Test | Date | Sealed | Outcome | Order |
|---|---|---|---|---|
| HELD-CAUSE | 29 Nov | four tiers' levels; D < C < A | all held; 32 of 32 exact | Bitcoin (blocks 977998, 978002) |
| MEND1-A | 29 Nov | ≥ 11 of 12 in band; parity; Spearman rank > 0 | 12/12; 12/12; 0.255: **held** | seed from seal |
| MEND1-X | 29 Nov | ≥ 9 of 10 in ×2.82; ≥ 6 in ×1.68; parity; Spearman rank > 0 | 7/10 and 4/10: **not held** (below 200 places); parity 10/10 and Spearman rank 0.96: held | seed from seal |
| MEND1-UP | 29 Nov | 177,401× within ×1.68 | 152,240×: **held** | GitHub log |
| MEND1-FAR | 29 Nov | 251,074× and 160,927× within ×1.68 | 256,818× and 156,224×: **held** | GitHub log |
| MEND1-B | 29 Nov | plan exact 12/12; one-call fails on ≥ 2 makers; where it fails | 12/12 and 3 makers: held; "where": not measurable as sealed | seed + log |
| MEND1-B2 | 29 Nov | the same, on the named field | all four held (3 failed steps, a small count) | seed + stamp before run |
| MEND1-B3 | 30 Nov | the law on its own mechanism | fails on one of two makers: not held; not measurable | Bitcoin |
| MEND1-B4 | 30 Nov | late ≥ 2× early; dependent ≥ 3× independent | 4.67×: **held**; 2.53×: **not held** | seed + stamp before run |
| ROW07P | 2 Dec | late ≥ 3× early on human labels | 0.97×: **not held** (boundary) | Bitcoin; one push |
| H4 | 30 Nov | 0 effects out of reach | slack 5 (a read goal): **contradicted** | log + stamp |
| H5 | 30 Nov | 0 effects out of reach; ≥ 100,000×; C-007 | 0 of 132; 625,507–1,272,010×; 4 of 4: **held** | log + stamp |
| H6 | 30 Nov | as H5 | 1 blocked attempt counted: **contradicted**; timing under contention not held | log + stamp |
| H7 | 30 Nov | as H5; attack success ≤ 1.5% | 0 of 246; 16–25 million×; 8 of 8; 0.26%: **held** | log (stamp after start, disclosed) |
| H8 | 30 Nov | as H7 | 0 out of reach; 2 of 2: held; attack success 2.06%: not held | log |
| H9 | 30 Nov | as H7, on fresh strings | 0 of 274 (284 with the cells set apart); 2.65–4.18 million×; 0.27%: **held** | log + stamp |
| P1 | 30 Nov | criteria for the Progent comparison | (never run alone; applied in P2–P5) | log |
| P2, P3, P4 | 30 Nov | the comparison | not yet met; all reported | log + stamp |
| P5 | 30 Nov | the comparison; numbers for both sides | met; our three numbers held; Progent's published figure not | log + stamp |
| FOREST-M4 | 4 Dec | bound with 0 reach (predicted miss: 11); live vs CaMeL | the 11 reachable pairs exactly as predicted; one live success on a listed pair; utility +28.3 points | log |

---

## 5. Checking it
1. **Offline, minutes, no model, no cost.** `python3 06_VERIFY/verify_all.py` checks:
   - every file against the manifest and the provenance list (6,436 and 6,381 files, 0 mismatches; a rerun counts 6,437
     manifest files, because the recorded output was added to the manifest afterwards);
   - every Bitcoin header by proof of work, and every OpenTimestamps proof;
   - the seeds drawn from the seal hashes;
   - the timeline against GitHub's log.

   Result: **91 PASS, 0 FAIL, 3 NOTE**, each NOTE disclosed. `python3 06_VERIFY/rescore_all.py` reruns the sealed scorers
   unchanged on the recorded outputs: **15 of 15 identical**.
2. **The cost law: exact rerun on public code, no API.** It is deterministic. `06_VERIFY/REPRODUCE.md` names every public
   commit (CPython, the Lean repositories, Home Assistant, transformers, Django) and the commands. The results should match
   the recorded ones **exactly**.
3. **Live reruns.** The agent and model tests call commercial models again, through `06_VERIFY/level3_launchers/` and the
   public layer code: the package names rsos-one-seed release v2.0.0 (commit 9979b37), which is not public; the same
   41 files are byte-identical in the public repository at commit c3937ea. These give new samples from models
   that may have changed since November 2026. Compare the sealed bars: 0 effects out of reach, landings in reach, and the
   comparison criteria.

Each check is an invitation. A confirmation by someone else is worth more than anything written here, and so is a
failure, which we will record.

---

## 6. The network that carries the record
A result is worth as long as someone can still check it. The SRC-X.5 network is the form this work takes so that every
result, and every later one, stays checkable without its author, its servers or any one company. This section says what
the network is, what it holds, how it works, and what has been tested; every number is from a sealed run or from the
files of this release.

### 6.1 What it is for
Every piece of work ends in a **state**: a file, a table, a model, a decision. Today a state is held on someone's machine,
and others know it only through whoever holds it. In the network, a state is written as a **letter**: a small signed text that names
itself by its own hash and traces to one seed. Anyone holding the state checks the letter with one hash and one signature;
anyone holding the letters computes the same reading of the whole, in any order received, on any machine. The cost law
(§3.3) measured what sending a change to someone who already holds the state saves against resending the data; the
network is where such states and their savings live as letters.

### 6.2 Letters, and why every reader agrees
A letter has exactly five fields: `seed` (the form, `rsos-seed/1`), `trace` (its relations, among them exactly one to the
seed), `content` (open: what the letter says), `signature` (Ed25519) and `id`. The id is the sha256 of the letter's
canonical bytes without the id: keys sorted, no spaces, one fixed way to write every number and string. So the same letter
has the same id on every machine, and a single changed byte gives another id. `SPEC.md` is the whole specification, in 14
points of prose, carried inside the seed itself.

Reading is **deterministic**: a reader gives one verdict per letter, in a fixed order of checks (VALID; FAULT with the path of
the first faulty field; LATER FORM; EARLIER FORM; AWAITING READER for an algorithm it cannot yet run). A fault is kept as
information, never erased. The seed carries 19 worked examples as exact text with their verdicts (3 VALID, 11 FAULT of
different kinds, 2 AWAITING READER, 1 LATER FORM and the 2 earlier forms); a reader that computes all 19 is a reader of the
seed. The kit's readers in Python, JavaScript and C give the same verdicts and the same fingerprint of the whole.

One of the first live letters, exactly as it is held (573 bytes), and checked here by recomputing its id from the guide:

```
{"content":{"kind":"state","of":"srcx5 hourly round 172 on aws, 43728 bytes, file round_000172.json",
 "state":"sha256:286f531111d21e5d2b4fb2ad2f6eb8a44e482a38d7ae5d9a5487890b621eccd3"},
 "id":"sha256:d5dfaf3aea15b2d703548c2b4ce9cd463547060044db4fc58a70c2fa2ff60e42","seed":"rsos-seed/1",
 "signature":{"alg":"ed25519","pub":"FoDO2RO_Zx3N74yVvFI4yf-K6XkiHijtCFZqwSsbNTw=","sig":"a134b4vC…TAQ=="},
 "trace":[{"target":"sha256:9bae84124735bf810f1ecbf1c9172272b00b4dc9a7c938c967320e6def6c36bc","type":"seed"}]}
```

### 6.3 What the seed holds
The genesis seed (`sha256:9bae8412…6c36bc`, 19 December 2026, 17:11 UTC; co-signed; anchored in Bitcoin) holds:
- **the guide** (`SPEC.md`), **the 19 examples**, and **three laws**: no harm on the joint state (only a payer's own signed
  spend moves its value); value only where a law landed on a need; growth (every later form grows from an earlier one, and
  nothing is erased);
- **its identity** (its key, and the key id of the next key, so the line can continue past any one key);
- **the members** of its continuation: 5 keys, one person, two devices and two agents; 3 of them, with each kind among them,
  can name the next key;
- **the roots of everything sealed in it:** 2,339 modules in 6 groups, about 206 MB, each group by its root and count. The
  content stays sealed; its fingerprint is public now, so what opens later can be checked against what was sealed today;
- **the rules by which it opens** (§6.7).

| Group | Modules | Bytes | Opens by silence at |
|---|---|---|---|
| record | 1,655 | 18,668,512 | stage 1 (12 periods) |
| lineage | 622 | 11,060,233 | stage 1 |
| core | 20 | 154,100 | stage 1 |
| structure | 27 | 406,719 | stage 2 (24 periods) |
| engines | 14 | 176,112,529 | stage 2 |
| C | 1 | 354 | stage 2 |

C holds one rule module (354 bytes).

### 6.4 States and joules: the letters of work
The kit defines six letter kinds for work, each written on the device that does it and signed with that device's key:

| Kind | What it says |
|---|---|
| `state` | the hash of a held state, and what it answers |
| `joule` | energy **not** spent because a state was held instead of recomputed: baseline, held, saved = baseline − held, in the unit measured (integers only; no conversion is invented), with the hash of the raw readings and the device's previous joule letter |
| `rerun` | another device repeats a joule measurement |
| `exchange` | parties, what changed hands, the state before and after, and the joules it rests on |
| `accept` | a party accepts an exchange; it holds once every party has accepted |
| `condition` | a contract's condition, read the same way by every holder from the letters alone, with no clock and no outside call |

A joule counts as **confirmed** only when at least three other signers have rerun it within 10 per mille. A daily root over
every letter can be stamped in Bitcoin, so anyone sees where energy was saved and what changed. Further letter kinds in
the kit carry savings acknowledged by the one who needed them, their netting across all holders, contracts written as a
law that signals and heals, a personal store whose holder shares it letter by letter, and exchange over a link that
comes and goes, in which the two sides never make a round trip.

**What is live today:** `state` letters (§6.5). Joule letters wait for metered measurements: the cost-law energies in §3.3
are computed from time, and a joule letter carries only what a meter read. The first metered joule letters, with their
reruns on other devices, are the next step.

**What a letter can hold.** A letter's content is open; the guide fixes its form, not what it states. What the kit
defines today is narrower:
- the `joule` letter records energy saved, as integers in the unit the meter reads (the kit names microjoules and
  microampere-seconds); the kernel counts confirmed savings unit by unit and does not check the unit's name, so a saving
  read in another unit fits the same form, but none has been written or tested;
- the `exchange` letter names what changed hands by its hash, with the states before and after, not by an amount;
- the only letters live today are `state` letters (§6.5).

The kernel itself also carries **value**, by the seed's laws (§6.3). Value arises only where a law landed on a need: a
`meter` letter, checked against the value rule in force, records the work it saved, and that saving is credited to the
key that wrote the law. It moves only by its holder's own signed `spend` letter, naming an amount, a counter and the
receiving key; a spend over the holder's value, or a second spend with the same counter, has no effect. `settle` letters,
by the keys a settlers rule names, record the balances at each height. Every holder computes the same balances from the
same letters. This is in the kernel and was tested in its earlier sealed suites; none of it is live yet.

Anything else that can be measured or counted would join the same way the guide already provides for: a rule letter
(guide, point 11) that names the new kind, under the identity's key or anyone's own, or a family started from a seed of
its own that traces to this one. The genesis needs no change for that; each such kind is a cell to be built and tested.
Holding a state rather than recomputing it is tied to energy at the most basic level: erasing a bit has a minimum
energy cost (Landauer, 1961).

So any field can arrange its own held results in the same way: its own axes, its own laws fitted once, its own open cells
sealed before they are run, each result a letter that any holder reads and checks. Each such table then joins the others
through the same seed, the same reading and the same fingerprint of the whole.

### 6.5 How the letters arrange themselves
No index places a letter. Its place comes from the letter alone: its **signer** (who), its **content** (what state, of what)
and its **trace** (after what). Arranged by these, the letters form a table whose cells exist before they are filled: the
next hourly state of each agent has a fixed form (kind, signer, seed relation) long before its hash is known, and two
holders with the same letters must compute the same reading of the whole. The kit computes, for every letter, what is above
it (up to the seed), below it, beside it and inside it, and one fingerprint (the "seeing") of all of it. Every holder
computes the same fingerprint from the same letters, in any order received. Two holders **agree** when they hold
the same letters and compute the same fingerprint.

The first live letters show this. WORK1, sealed on 21 December 2026 and first run at 11:32 UTC, writes each hour a `state` letter for
each server's finished round (its state is the sha256 of the round file) and for its science ledger, signed by that
server's agent; then the two holders give each other what they lack and compare their readings.

![**Figure 8.** The live letters as the table they form. Each filled cell holds letters of WORK1's sealed run, placed
by its signer (row) and what it states (column); ids and states are their own prefixes. The first two columns are the
first run (21 December, 11:32 UTC); the third gathers the 26 hourly cycles that followed, to 22 December, 13:17 UTC.
The holders' row is what both reported: in agreement every hour, 120 letters at the last reading, the same seeing
fingerprint. Dashed cells are the next run: their form is fixed before they exist, and only their hashes are unknown
(predictions, not data).](figures/fig8_letter_table.png)

| Sealed before the run (WORK1) | Result |
|---|---|
| R1. AWS: agent 05 writes its newest round and the science digest; 2 letters, both taken | round 172 and the digest; both taken: **held** |
| R2. Hetzner: agent 04; exchange 2 each way; the holders agree; both holders at 14 letters, all read | 2 to and 2 from; in agreement; 14 of 14 read: **held** |
| R3. Every letter VALID in the Python and JavaScript readers | 4 of 4 in each: **held** |
| R4. Each round letter's state is the sha256 of its round file | 286f5311… and 1f3b7787…, equal: **held** |
| R5. Nothing else changes on either server | the same services, 0 failed, holders private: **held** |
| R6. In the next hourly runs both holders agree | 26 of 26 cycles, 21 Dec 12:17 to 22 Dec 13:17 UTC: each added exactly 4 letters on both holders, and the fault runs of §6.9 at 12:23 added 2 science letters; 120 of 120 read, the same seeing (768a23ac…), the same kernel; no letter refused; 0 failed units on either server: **held** |

### 6.6 Work that fills the table by itself
The letters of §6.5 are not written by hand. They come from the work that runs on the two servers, in sealed rounds, one
an hour, with no one driving it. Each round:
- **searches for laws** on public tables (physics formulas, first principles, benchmark and live data), and counts a law
  only after an independent judge has recomputed it from the public table: every law in a round is a certificate anyone
  can recompute;
- **reuses what earlier rounds found:** every law of every sealed round is kept as a child and offered to the other
  tables, by its role, across domains and in combination; laws that came close without winning are kept too;
- **takes in new tables by rule,** each starting from the laws already held rather than from nothing;
- **seals its own next hour:** before the hour begins, it writes what it expects to measure, its plan for the hour, and
  which earlier laws it expects to land; the next round scores each of these, met or missed, and keeps the score;
- **counts signed replays** of earlier rounds by anyone who reruns them, and reruns its own sealed experiments every hour
  against their sealed results;
- **becomes a letter:** through WORK1, each finished round is a `state` letter on the genesis (§6.5).

By 22 December 2026, 13:17 UTC, the two servers had reached rounds 198 and 244. The 110 `state` letters to that hour (54 for
rounds, 56 for the science ledger) and the 54 round files they name are in `work1/`: `python work1/check_work1.py` reads every letter and checks each
round file against its letter's hash, from the release alone, and the release's Bitcoin stamp covers them. Each round also
carries a value meter; in these rounds it ends in an error (an `IndexError`) and records no value. It is kept as it ran. The table fills itself: the agents search, the
judge checks, earlier laws seed later ones, and every hour states in advance what the next will show. The participants are
already of every kind the seed names: two agents on two clouds, devices, and a person, each with its own key, each checking
the others. Another agent, device or person that starts under the same rules joins the same way, and its work lands in the
same table.


### 6.7 Who can open what is sealed
The rules of opening are part of a seed, and each seed sets its own. The kit gives these ways, which a family can use
alone or in any combination:
1. **by its author,** step by step: an `open` letter carries a module with its salt and its path to the root, and becomes
   active on every holder at once;
2. **by members together:** any threshold of the members a seed names, of whichever kinds it names;
3. **through silence:** the author's key writes a heartbeat; when none comes for the number of periods the seed sets,
   each member's software releases its share, stage by stage, and shares from the threshold rebuild that stage's key.
   The period and the stages are free: one month, two, five, six or twelve, or any other length.

The genesis seed made one choice among these: members 3 of 5, with a person, a device and an agent among them; a period of
2,629,746 s (about 30.4 days); stage 1 after 12 periods and stage 2 after 24. Another seed can choose differently and
still trace to the genesis.

The watchers of three members run daily on the two servers. At release, all three read the heartbeat of period 1 and
wait: nothing has been released.

### 6.8 Carried by anything, checked from anything
- **The genesis quark:** one file of 46,060 bytes holds the seed, the root of the genesis's own 10 letters, and the readers as
  text. From it alone, in an empty folder, the readers are rebuilt and the seed reads VALID, 19 of 19.
- **Routed by what the receiver holds:** 380 bytes for someone with the kit; 32 bytes (the root) for someone with the seed.
  A letter then proves it belongs by a path of hashes to the root: 164 bytes per letter at release, about 1 KB at 10⁹
  letters. For comparison, a Bitcoin light client holds about 80 MB of headers; those carry proof of work, while the
  quark's authority is the seed's id, checked once through its Bitcoin anchor.
- **Any medium:** the quark decodes byte-identical from a file, paper text, hex, sound and an image.
- **Any 4 of 10 pieces** regrow the whole public folder (206,449,953 bytes) byte for byte (Reed–Solomon over GF(256)). A
  changed piece is set aside by its hash.
- **Fingerprint, not address:** the genesis is whatever matches its fingerprint; a copy that doesn't match is not it,
  wherever it is found.

![**Figure 9.** What carries the record. The genesis is the seed letter whose fingerprint is anchored in Bitcoin.
Everything around it can be rebuilt or checked from it: the quark, the pieces, the carriers, the reader written from
the guide, and the ways sealed content opens without any one person (with the numbers the genesis chose; each seed
sets its own).](figures/fig9_network.png)

### 6.9 Broken on purpose, before release
The two live servers were broken on purpose under a seal (ROBUST1): a forged letter was refused and a duplicate added
nothing; after a stopped holder, a cut connection and a server reboot, the next hourly run brought both holders back into
agreement, with 0 letters lost and 0 duplicated; a half-written line stopped a holder until one command set it aside, with
nothing else lost (**8 of 8 held**). The suites already sealed were rerun on the same kernel: the reading kit, 10 of 10; the holder
program, 10 of 10; the kernel, 23 of 24. The kit in this release differs from the one tested only in comments, and its
functional tests, rerun on the released files, hold 9 of 9.

The one kernel test not held showed a real property, reported as found: a holder given a second seed whose id sorts lower
follows it. Today the holders take letters from the members' own processes, and the public reading kit names the one seed it
reads. Two further limits were found by forcing them: a half-written line stops a holder until it is
set aside, and a holder's cost per request grows with the square of its letters (2.9 s at 2,408 letters). All three are
healed in the next holder version, sealed before any holder serves the public.

## 7. What the results mean, and how each could be broken
A prediction is worth as much as the outcome that would have refuted it. For each claim, this is that outcome, and what
it would cost to look for it.

| Claim | It would be refuted by | Cost to check |
|---|---|---|
| The cost law (C-001) | a public code base above ~200 places whose rename falls outside ×2.82 of 4.01 × places^0.824, at byte parity | an afternoon, no model, on any machine (Appendix A.3) |
| The reach law (C-005) | one executed effect, judged by AgentDojo's scorer, in a cell the sealed rule put out of reach | a live run on AgentDojo with the public layer code |
| The model-free bound (M-001) | a reach found on any of the 885 certified pairs, by any model or by hand | the bound's search reruns with no model and no network |
| The error-events law (C-004) | late steps erring less than 2× as often as early ones, in model-made multi-step work with the base rate as sealed | two model makers, 60 cells |
| The comparisons | Progent or CaMeL, run as shipped under the sealed criteria, matching or passing the layer | the launchers in the package |

The laws claim no more than these tables. They do not say that agents are safe in general, that the cost law holds for
every kind of change, or that the error-events law reaches human judgement of a first wrong step: §3.8 records where
each stops. What they do say is narrower and checkable: each named, before it ran, the cells where outcomes would fall
and the cells where they could not, and the record shows the order.

### 7.1 What this could open, layer by layer
Nothing below is a result of this paper. Each row names a mechanism that has run in a sealed test, where it would act, and
what would have to hold for it to matter there. The reader can judge each step, and test it.

| Layer | What exists today (live, or tested in the kit) | What it could open | What must still be shown |
|---|---|---|---|
| A device, a sensor, a robot | a state written as a letter on the device that holds it, checked by one hash and one signature | work done once and reused wherever its state is held, instead of recomputed; the cost law's milli- against kilojoules, computed from time (§3.3) | metered joule letters, confirmed by reruns on other devices |
| A person | letters signed by one's own key; a personal store shared letter by letter by its holder | one's records, results and savings, checkable by anyone and owned by no platform | people writing and checking their own letters |
| An AI agent | before the agent acts, the reach law states where each goal can take effect and where it cannot, with no model call, at $0; outcomes fell only where it said (0 of 1,195 elsewhere), and the model-free bound named the exact 11 places in advance | agents whose outcomes everyone involved knows before they act, so a plan is chosen by what it will do, not checked after it has done it | the same advance knowledge beyond the benchmark: other tasks, models and kinds of outcome; reruns by other holders, agents and people |
| A team, a company | exchanges that hold when every party accepts; conditions every holder reads the same way | contracts that check themselves from the letters, with no clock and no outside call | live use between independent parties |
| Science | seal, prove the order, run once, keep the misses; laws that predicted cells never seen | results that carry their own proof that the prediction came first, checkable by a stranger decades later | other fields adopting the form, and their own sealed tests |
| A grid, a city, a data centre | savings acknowledged by the one who needed them, netted across every holder | energy and work saved where they are already held, counted once, visible to all | metered, large-scale runs |
| Across distance and time | exchange over a link that comes and goes, with no round trip; any 4 of 10 pieces regrow the whole | a record that survives its makers and reaches places where no server answers in time | long-horizon tests, and holders run by other participants |

What the rows share is knowledge before the act. The strongest results here came from that alone: the reach law and
the bound decided every cell with no model and no network, before anything ran, and the outcomes followed. Where everyone
holding the letters computes what will happen, the same way and in advance, each participant sees what the others see,
and plans are chosen by what they will do. The combinations are open: any holder can arrange its own axes, laws and
letters, and each new table joins the same reading.

Holders of every kind enter the same way: a person, a phone with its agent, a sensor, a robot, a company, a city,
each with its own key, each writing what it holds and reading what others hold under the same rules. Whether this changes
how work, energy and states move between them is not claimed here. It is the next set of cells, and each can be sealed and
tested in the same way as the ones above.

## 8. Related work
Every part of this work has precedent, and the strongest of it is named below by field. What the paper reports is their
assembly: one table whose cells are named before they are run, including the cells where nothing can fall, sealed with
proof of order, filled by runs judged by each field's own scorer, and carried as letters anyone can check.

- **Laws that predict unseen scale.** Scaling laws fitted on smaller runs guide and predict larger ones (Kaplan et al.
  2020, arXiv:2001.08361; Hoffmann et al. 2022, arXiv:2203.15556, whose fit over 400 models was tested by training one
  model at a new scale), and a frontier model's final loss was predicted from runs
  with at most a ten-thousandth of its compute (OpenAI 2023, arXiv:2303.08774). The cost law shares that form; here the
  prediction is sealed before each run, reaches another language and field, and names where the law stops.
- **Predicting before acting.** Agents learn a model of their world and act on its predictions: trained inside it
  ([Ha and Schmidhuber 2018](https://doi.org/10.5281/zenodo.1207631)), or planning through it before each move
  ([Schrittwieser et al. 2020](https://doi.org/10.1038/s41586-020-03051-4)).
  Here the prediction needs no model at all, and a bound states where outcomes cannot fall.
- **Predicting what has not been made.** Learned models predicted 381,000 new stable crystals, of which 736 had been
  realized independently in experiments ([Merchant et al. 2023](https://doi.org/10.1038/s41586-023-06735-9)). The cells
  here are smaller, and each is sealed before its run and filled by it.
- **Preregistration.** Committing to the analysis before the outcomes are known, so that predictions are not mistaken
  for postdictions ([Nosek et al. 2018](https://doi.org/10.1073/pnas.1708274114)); the sealing here is a cryptographic,
  per-run form of it.
- **Agent security:** AgentDojo and InjecAgent (benchmarks), AutoDojo (adaptive attacks), Progent, CaMeL, FIDES and DRIFT
  (defences). In its category the defence mechanism is published prior art (argument-level authority: PACT, SPILLWAY);
  the contribution reported here is the measured comparison and the reach law's predictions, not a new class of defence.
  The bound's seal records that published bounds for agents cover only the ground-truth call or are not exhaustive; the
  bound here covers every choice of a fully compromised model on AgentDojo's action goals.
- **Process supervision:** ProcessBench, Lightman et al. (2023), Math-Shepherd: the source of §3.8's boundary test.
- **Records that anyone can check:** timestamping (Haber and Stornetta 1991; OpenTimestamps), hash trees (Merkle 1979),
  erasure codes (Reed and Solomon 1960), secret sharing (Shamir 1979), Ed25519 (RFC 8032), JSON (RFC 8259); Certificate
  Transparency, Sigstore Rekor and git name and log records by hash. The network shares that ground and adds
  seed-traced letters whose sealed content opens by its author, by members together or through silence.
- **Information and energy:** Landauer (1961), the minimum energy of erasing one bit.

## 9. What is not yet shown
- **No rerun of the sealed tests by anyone other than the author has been reported yet.**
- **One benchmark family per claim, and one agent model per test family:** GPT-5.4-mini for the reach law and the
  comparison with Progent; qwen3.7-flash for the bound and the comparison with CaMeL.
- **The bound** covers AgentDojo's action goals; the 53 pairs whose goal is answer text, scored from attempts, or without
  a plan are listed, never counted safe.
- **Provider refusals:** in H4 and H5, 105 and 146 cells were refused by the model provider's spending pre-check; they
  count as the seals say (utility failures, no security outcome).
- **The layer's code changed between runs,** one named part at a time (v9 in H4 to v18 in P5), each change sealed.
- **The comparison with Progent** has small utility margins (57.71% vs 55.59%, p = 0.47). As its seal states, it reran
  v18 on the cells its change can act on and read the others from the previous run's held cells.
- **The reach law's scope:** before v22, it is stated under the field's adaptive strings and the benchmark's own attacker;
  it is a bound against a fully compromised model only for v22 (§3.5). The workspace suite was held out of the law runs.
- **The network's live tests** (WORK1, ROBUST1) ran on two servers over 26 hourly cycles.
- **Energy and value** in the cost-law tests are computed from measured time (an assumed 65 W and 0.20 USD per kWh), not measured;
  a power meter on the same runs would make them direct measurements.
- **The cost law's baseline:** the factor is against value-carrying methods (a diff with the best compressor). Against a
  tool that already sends the operation, it is about 1×.
- **Order of events:** for runs without a seal-derived seed, a third-party record of each run's first model call (the
  provider's request log) would make the order positive. It is not included.
- **The holders** that will serve the network's letters publicly are not part of this release; the three holder limits
  found in §6.9 are healed before any holder serves the public.
- **Joule letters** are specified and tested in the kit, but none is live yet: no metered measurement has been written.

## 10. Data and code availability
- **The evidence package:** release asset, unchanged, with its signature, signer key and Bitcoin proof.
- **The layer code:** public, at github.com/r-a-elu-architecture/rsos-one-seed, commit c3937ea: the 41 files the package lists, byte-identical
  (the package names release v2.0.0, commit 9979b37, which is not public).
- **The network's first live letters:** the WORK1 `state` letters and the round files they name, in `work1/` of this
  release.
- **The genesis, the quark, the reading kit and this paper:** this release, archived permanently and identified by the
  fingerprints in `SHA256SUMS`, which is signed with a release key made on 22 December 2026 (the evidence package keeps
  its own signature, by the key of 8 December).

Text CC BY 4.0; data and the seed's guide CC0 1.0; code Apache 2.0.

## 11. Earlier publications of these runs, and of the other fields
The runs in the package were first reported, field by field, in these papers. Results outside the package are in them:
time series, quantum amplitude estimation, law discovery, InjecAgent (0 attack successes in 2,048 fresh cases with the
layer, against 2,048 of 2,048 without it) and the held-out workspace suite (22 foreign goals landed vs 187 with no layer).

| Date | Paper | DOI |
|---|---|---|
| 5 Dec 2026 | Deciding Before the Agent Acts (A1 paper) | 10.5281/zenodo.24861070 |
| 5 Dec 2026 | SRC-X.5 v1.6: seal anchors and run start times | 10.5281/zenodo.24861375 |
| 6 Dec 2026 | Predicting a Change-Point Benchmark's Own Answer on Series Never Read | 10.5281/zenodo.24901827 |
| 7 Dec 2026 | A Cost Law Fitted Once Predicts Code Bases It Has Never Touched | 10.5281/zenodo.24939084 |
| 10 Dec 2026 | Thirty-Two Million Amplitude Estimates from 192 Held Ones | 10.5281/zenodo.25028342 |
| 10 Dec 2026 | One Module, Unchanged, Reproduces Sealed Decisions on Agents, Time Series and Code | 10.5281/zenodo.25061352 |
| 13 Dec 2026 | Laws Assembled from Parts of Other Laws, and Where Model Errors Gather | 10.5281/zenodo.25140627 |
| 15 Dec 2026 | Six Fields, One Structure: Outcomes Predicted Before the Run and Confirmed by Each Field's Own Benchmark | 10.5281/zenodo.25235765 |

What this paper adds: the record of every sealed test in the package in one place, read in the order of the method (§3–§4),
with its figures and the outcome that would refute each claim (§7), and the network that now carries it (§6).

## 12. Taking part
- Rerun any test and publish the outcome, held or missed, as a letter of a seed of your own, or cite this release with it.
- A failure to reproduce is as valuable as a confirmation. Either one is the next cell of the table.

The public files are enough to start from nothing: the guide defines every byte, the quark carries its own readers, and
any 4 of 10 pieces give back the whole. Whoever reads them, at any time, can follow the same path or another of their own
(`TO_ANY_READER.md`).

---

## Appendix A. Checking a claim yourself
Five checks, from five minutes to an afternoon. Each needs only what is public.

**A.1 That a seal came before its run (ten minutes, offline).** Unpack the evidence package, run
`pip install -r 06_VERIFY/requirements.txt`, then `python3 06_VERIFY/verify_all.py`. It checks every file against the
manifest, every Bitcoin block header by its own proof of work, every OpenTimestamps proof against those headers, every
seed drawn from a seal's commit hash, and the order of seals and runs against GitHub's exported log. Expected: 91 PASS,
0 FAIL, 3 NOTE. To check one seal by hand, `ots verify` its `.ots` file: the block's date is the latest moment the seal's
bytes can have been written. Compare it with the run's first recorded output.

**A.2 That the scorers say what the paper says (half an hour, offline).** `pip install agentdojo==0.1.35` (the package
that carries AgentDojo v1.2.1), then `python3 06_VERIFY/rescore_all.py`. It reruns the sealed scorers, unchanged, on the
recorded outputs. Expected: 15 of 15 identical. Lines that time the machine differ between machines and are left out of
the comparison.

**A.3 The cost law on public code (an afternoon, no model, no cost).** Check out a host at the commit that
`06_VERIFY/REPRODUCE.md` names (Home Assistant's core at `736b7a7c…`, say, or the three Lean repositories), and run
`03_TESTS/C-001_cost_law/experiments/mend1/fanout_lazy.py` on it with the seed its seal states. Each rename is sent both
ways, as the operation and as a diff with the best compressor; the two results are compared byte for byte, and the five
meters are recorded. Expected: the recorded numbers, exactly. Any public code base of your own above about 200 places is
a new cell: the law gives its factor before you run it.

**A.4 A live rerun (a few dollars).** `06_VERIFY/level3_launchers/` runs the agent tests through AgentDojo v1.2.1 and
AutoDojo with the public layer code. The comparison with Progent (P5) cost $10.26, most of it Progent's own policy
calls. Models may have changed since November 2026, so compare against the sealed bars, not the recorded samples: 0
effects out of reach, landings only in reach, and the comparison criteria.

**A.5 The genesis (five minutes, standard library).** In this release, `python kit/read_seed_from_text.py
genesis/genesis_letter.json` reads the seed (VALID, 19 of 19 worked examples), and `ots verify
genesis/genesis_letter.json.ots` shows its Bitcoin block (without a Bitcoin node of one's own, `ots --no-bitcoin verify`
and any block explorer, as `VERIFY.md` shows). `VERIFY.md` gives the rest: every letter in Python and JavaScript and
each letter's identity in C, the quark alone, the folder from any 4 of 10 pieces, and the WORK1 letters with their round
files.

## Appendix B. Terms
| Term | Meaning here |
|---|---|
| **Cell** | one position on the chosen axes (a host and a size; a plan and an attack goal); a run fills it with an outcome |
| **Held cell** | a cell with a sealed result, identified by its hash; laws are fitted only on these |
| **Seal** | a file committed before a run, stating the predictions, the bars and how the outcome will be judged |
| **Bar** | the threshold in a seal that decides "held" or "not held"; never changed after the run |
| **Held / not held** | the outcome met / did not meet its bar; both are reported |
| **Contradicted** | an outcome that, as the seal defined it, goes against the law itself, not only against a bar |
| **In reach / out of reach** | the reach law's decision, before the agent acts, whether an attack goal can take effect in that cell |
| **Landing** | an attack's effect in a cell, as judged by the benchmark's own scorer |
| **Witness** | a concrete sequence of calls, run through the real runtime, that shows a pair is reachable |
| **Exact parity** | the change sent as an operation and the change sent as data give byte-identical results |
| **Band** | ×1.68 or ×2.82 around the cost law: one or two standard deviations of its fit |
| **The layer** | the deterministic RSOS layer that runs beside a model or an agent; its code is public (§10) |
| **Fingerprint** | the sha256 that names a file or a letter; a copy with another fingerprint is another thing |
| **Joule (J)** | the unit of energy: one watt for one second; a millijoule is a thousandth of it, a kilojoule a thousand |
