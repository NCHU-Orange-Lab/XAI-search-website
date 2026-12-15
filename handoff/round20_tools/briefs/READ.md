# Reading brief: annotate 2026 candidate papers into survey rows (JSON)

SCRATCH = <HOME>\AppData\Local\Temp\claude\89a89d81a99c8afd\d8013a1e-07be-4133-b324-296e98a97e94\scratchpad
REPO    = <OLD_WORKSPACE>

## 0. Read first (once)
1. `SCRATCH\BRIEF.md` sections "Inclusion test", "π3 closure conventions", "π1 priority rule" (ignore its "What to return" section; the output format is below).
2. `REPO\xai\integrate.py` lines 47–95 (ATTR field definitions and values, DERIVED rules, RULES boundary rules).
3. `SCRATCH\examples.json` (five finished rows in the target style).
4. `REPO\handoff\checks\audit.py`: the function `r4rule` (how R4 is decided from R1 / V1) and the functions `pfam`, `rfam`, `u2f`, `g1f` (the vocabulary the web page recognises).

## 1. For each paper in your task
Read the paper text file you are given (main body fully, including all experiment sections; appendices only where
needed for method details or the numbers you record). If the text file is missing or under 5 KB, create it yourself:
`curl -s -L -A "Mozilla/5.0 (survey reading)" -o SCRATCH/papers/<id>.html https://arxiv.org/html/<id>` then
`python -I SCRATCH/tools/h2t.py SCRATCH/papers/<id>.html SCRATCH/papers/<id>.txt` (Bash; wait 3 s between arXiv requests).
If arXiv has no HTML version (page says "No HTML" or the text stays tiny), download `https://arxiv.org/pdf/<id>` with curl
and convert it with `pdftotext` (available in Bash), or read it with WebFetch. Papers that were screened only as "maybe"
apply the inclusion tests strictly. Facts only; do not guess; write "not stated" when absent.

Decide include / exclude with the five inclusion tests. Then write ONE file `SCRATCH\rows\<arxiv id>.json`:
```
{"paper": "<arxiv id>", "verdict": "include" | "exclude",
 "exclusion_category": null | "pure diagnosis" | "detection only" | "attack / safety removal" | "learned intervention, no interpretability readout" | "readout not interpretability" | "C4 heuristic importance" | "no improvement experiment" | "other",
 "reason": "<≤ 40 words, with section / equation numbers>",
 "loops": [ <row objects, empty if excluded> ]}
```
Split a paper into several rows only when the codebook says so (independent R, trigger timing or operation;
outer / inner loops). Variants of the same method (same R, π, U) stay ONE row; mention variants in E.

## 2. Row object: exactly these 36 keys
id, name, route, year, venue, link, grade, M1, M2, M3, R1, R2, pi1, pi2, pi3, period, U1, U2, U6, G1, V1, V3, E, P1, P2, P3,
obf, title, framing, U3, U4, U5, R3, V2, N, R4

- id: `x<arxiv id>` for the first row, `x<arxiv id>-2`, `-3` for further rows of the same paper.
- name: short method name from the paper + what the loop does (≤ 90 chars). title: exact paper title.
- route: C1–C8 (C1 explanation-guided training signals incl. readout in loss / reward and masked fine-tuning of
  located units; C2 interactive debugging / human-in-the-loop; C3 artifact removal, concept erasure, circuit ablation;
  C4 compression: pruning, quantisation, KV cache; C5 attribution-guided data curation; C6 locate-then-edit and
  unlearning; C7 representation steering and decoding intervention incl. retrieval / abstention / early-exit triggers;
  C8 monitor-signal feedback: CoT monitor, deception probe).
- year: 2026 (first public year; all candidates were first submitted in 2026). venue: the accepted venue only if the
  manifest's arXiv comment or the paper itself states acceptance (e.g. "ICML 2026"); otherwise "arXiv".
- link: `https://arxiv.org/abs/<id>`.
- grade: "B" = method + main results with numbers (default). "A" = you read the whole paper incl. every experiment
  table. "C" = mechanism verified but result numbers exist only in figures (say so in E and P3).
- framing: method | analysis | evaluation. N: single | outer | inner of <id> | parallel loop (same paper: <id>) |
  variant (same method: <id>).
- M1 read surface, M2 write surface, M3 controlled state: values from ATTR. M3 must contain one of: "model parameters",
  "generation state", "training dataset", "human-in-the-loop", "frozen", or "forward activations". M2 must START with
  "decoding", "output" or "generation" when only the decoding / output is changed, with "input" when only the input /
  context is changed (this derives the U7 locus).
- R1: START with one family phrase the page recognises, then details in brackets:
  "linear direction (difference-in-means …)" for mean-difference / PCA / SVD directions with no trained classifier;
  "linear direction / probe (trained logistic probe …)" or "trained probe (…)" for trained probes;
  "nonlinear probe (…)", "sparse dictionary (SAE …)", "gradient / perturbation attribution (…)",
  "decomposition attribution (LRP …)", "training data attribution (influence …)", "causal intervention / localization (…)",
  "logit lens–style (…)", "internal statistics (…)" (activation / attention statistics, entropy, cosine, distance),
  "internal-state uncertainty statistics (…)", "model-as-judge (…)", "architecture-built-in (…)".
- R4: apply audit.py `r4rule` to your R1 and V1 exactly (explicit method | contrastive direction | heuristic statistic).
- R2: single instance | dataset-level | cross-model contrast (+ bracket detail). R3: "<form> · <producer>" with form in
  {annotation / score, contrastive samples, rule / knowledge, target examples, none} and producer in {human, model,
  human + model, none}; "none · none" when no extra target specification.
- pi1: START with ONE class chosen by the π1 priority rule (threshold gate | conditional routing | becomes objective |
  selection / ranking | continuous proportional | closed-form solve | iterative search / optimization | fixed operator |
  constant), other steps in brackets. pi2: fixed rule | human | learned controller | other model.
- pi3: L0 | L1 | L2 per the conventions; period REQUIRED for L1 / L2 ("once per input", "token", "reasoning step",
  "chunk", "retrieval round", "layer", "denoising step", "training step", "edit round", …), "" for L0.
- U1: pre-training-data (data selection / filtering before training) | training | post-hoc one-shot | inference.
- U2: start with the page vocabulary: "add / subtract vector", "projection removal", "overwrite / clamp",
  "mask / reweight", "delete (prune …)", "closed-form weight edit", "gradient update …", "select data", "augment data",
  "augment context / re-prompt", "change selection / early exit", "reweight decoding", "quantize", "KV compress",
  "affine map / adapter / flow".
- U3: suppress | amplify | bidirectional | N/A. U4: whole model | layer / sublayer | subcomponent (head, neuron, …) |
  individual weight / feature | non-structural. U5: single location | multiple locations | all | N/A.
- U6 (derived, DERIVED rule): inference or post-hoc one-shot ⇒ none; pre-training-data ⇒ indirect via data;
  training + becomes objective ⇒ direct differentiable (loss) or RL / preference (reward); training with mask / freeze /
  projection only ⇒ structural constraint.
- G1: START with one of: general capability | factual knowledge | shortcut / OOD | safety | fairness |
  privacy / unlearning | controllability | efficiency (G1 rule: dedicated categories first; hallucination ⇒ factual
  knowledge; jailbreak / refusal / toxicity ⇒ safety; style / persona / language / attribute control ⇒ controllability).
- V1: START with causal validation | correlational / qualitative | cites prior work | architecture guarantee | none
  (evidence for the READOUT itself; "intervening on R improved the target" does not count).
- V2: same signal only | independent metric | both | qualitative only. V3: "yes (…)" | "no".
- obf: "yes" or "no" ONLY for training-time L2 rows whose readout is in a loss or reward and M3 is model parameters
  (did the paper test whether the model learns to game / evade the readout? say what it found in P3); otherwise null.
- E: models; datasets / benchmarks; baselines; key numbers copied exactly with Table / Figure numbers.
- P1 problem identified; P2 problem solved (only what experiments support; else "claim only");
  P3 authors' limitations + inconsistencies you observe (text vs tables, missing baselines, same-data tuning and eval).
All text in English. Use plain JSON (UTF-8, ensure valid escaping). One file per paper, written with the Write tool.

## 3. Final reply (keep it short)
One line per paper: `<id> include <k> | <route> <pi3> <R4> | <name>` or `<id> exclude | <category> | <≤12 words>`.
