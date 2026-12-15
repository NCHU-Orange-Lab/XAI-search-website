# Brief for paper-reading subagents (survey: interpretability readouts fed back into the model, 2024–2026)

You are helping maintain a survey dataset. Each row is one **feedback loop**: the method reads an interpretability
signal from the model's own computation (readout R), a controller π turns the reading into a decision, and an
intervention U changes the model, its training, its input context, or its decoding/output. Your job is to READ THE
PAPER TEXT you are given and return FACTS with exact locations (section / equation / table / figure numbers).
Do not guess. If something is not in the text, write "not stated". Facts only, no opinions about novelty.

## Where the codebook is (read these first, they are short)
- `<OLD_WORKSPACE>\xai\integrate.py` lines 47–95: `ATTR` (field definitions and allowed values),
  `DERIVED` (R4 / U7 / U6 derivation rules), `RULES` (boundary rules: inclusion, π3 conventions, fixed-operator rule,
  π1 priority rule, G1 rule, C4 strict rule, nesting).
- `<OLD_WORKSPACE>\handoff\HANDOFF.md` section 4 (codebook summary).
- Example rows in the target style: `<SCRATCHPAD>\examples.json` (scratchpad path is given in your task).

## Inclusion test (answer each explicitly, with evidence)
1. Is the readout an interpretability signal read from the model's OWN computation (gradients, activations, attention,
   weights, logit lens, probes, SAE features, attribution, CoT read by a monitor, or an internal model of another system
   but only its internal computation)? External labels, human-written data, or task output scores alone do NOT count.
2. Is the reading actually USED to change something (a discrete decision, a loss / reward term, handed to a human or
   learned controller, or a separately computed continuous strength)? Pure diagnosis (ablation / patching only to show
   causality, no improvement experiment) is EXCLUDED. Detection-only (no change to what is generated) is EXCLUDED.
3. Is the intervention aimed at improving the model (not an attack / jailbreak / removing safety)? Attacks are EXCLUDED.
4. Is the intervention a learned module/vector trained end-to-end without any interpretability readout deciding it
   (e.g. ReFT, BiPO, LoFiT, REMEDI)? Then it is "adjacent, not included".
5. Year: first public OR formal publication in 2024–2026.

## π3 closure conventions (most common source of errors)
- L0: dataset-level reading used once (choose layer / heads / neurons / data / direction once), or a fixed operator.
- L1: read once per input (or per batch) and decide; never re-read after intervening.
- L2: the intervened state is read again and the new reading changes the next intervention, with a fixed period
  (layer, token, chunk, retrieval round, reasoning step, training step, retraining round, edit round, human round).
- Fixed-operator rule: if the strength is only a function of the projection on the SAME direction that is being
  added / removed / clamped (e.g. h − (vᵀh)v, clamp f(h)), it is a fixed operator → L0, even if computed per token.
- Gradient-optimised masks/gates learned once on a dataset then fixed (DuoAttention) → L0. Iterative optimisation
  inside ONE intervention (solve for z′ per input) → L1.
- Readout inside a differentiable loss or RL reward that is recomputed on the model being trained every step → L2
  (training step). For these rows also record whether the paper checks obfuscation / gaming of the readout (obf).

## π1 priority rule (pick ONE main class, put other steps in parentheses)
(1) whether to intervene: threshold gate, conditional routing > (2) becomes objective > (3) which targets:
selection / ranking > (4) how much (computed): continuous proportional, closed-form solve, iterative search /
optimization > (5) fixed amount: fixed operator, constant.

## What to return (plain text, in this order)
A. Inclusion verdict per test 1–5 with evidence (quote ≤ 20 words per quote, give section numbers).
B. If included: how many independent loops (split when R, trigger timing or operation are independent; nested
   outer/inner loops are separate rows). For EACH loop give a draft row with ALL of these fields, using the allowed
   values from ATTR where possible and a short parenthetical with paper-specific detail (see examples.json style):
   name, title, route (C1–C8; see `RNAME` / route names in index.v3.html if unsure: C1 explanation-guided training
   signals, C2 XIL & debugging, C3 artifact removal / concept erasure / circuit ablation, C4 compression, C5 attribution-
   & slice-guided data curation, C6 locate-then-edit & unlearning, C7 representation steering & decoding intervention,
   C8 monitor-signal feedback), year (first public year, from arXiv id / date), venue (only if stated on the paper or
   its arXiv comments; else "arXiv"), link (arxiv abs link), M1, M2, M3, R1, R2, R3, R4, pi1, pi2, pi3, period, U1, U2,
   U3, U4, U5, U6, G1, V1, V2, V3, framing, N, obf (yes/no only for training-time L2 with readout in loss/reward,
   else null).
C. E (experiments): models; datasets / benchmarks; baselines; the KEY result numbers copied exactly, each with its
   Table / Figure number. Prefer main-table numbers. If numbers exist only in a figure, say so and give any numbers
   that the text states.
D. P1 (problem the paper identifies), P2 (problem solved — only what experiments support, else "claim only"),
   P3 (unresolved / new problems: authors' stated limitations + inconsistencies you observe between text and tables).
E. Anything in the paper that contradicts its own claims (numbers in text vs table, etc.).
Keep the whole answer under ~900 words per loop. Write in English.
