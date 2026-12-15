# Independent verification brief (adversarial)

SCRATCH = <HOME>\AppData\Local\Temp\claude\89a89d81a99c8afd\d8013a1e-07be-4133-b324-296e98a97e94\scratchpad
REPO    = <OLD_WORKSPACE>

Another reader annotated each paper of your manifest into `SCRATCH\rows\<arxiv id>.json` (verdict include/exclude and,
if included, one or more rows). Your job is to TRY TO FIND ERRORS in that annotation by re-reading the paper yourself.
Be skeptical, but propose a change only when the paper text and the codebook clearly support it.

Codebook (read once): `REPO\xai\integrate.py` lines 47–95 (ATTR, DERIVED, RULES); `SCRATCH\BRIEF.md` sections
"Inclusion test", "π3 closure conventions", "π1 priority rule"; `SCRATCH\READ.md` section 2 (field vocabulary);
`REPO\handoff\checks\audit.py` function `r4rule`.

For each paper in the manifest (paper text: `SCRATCH\papers\<id>.txt`; if missing, follow READ.md section 1 to fetch it):
1. Verdict: are the five inclusion tests applied correctly? (pure diagnosis, detection only, attack, learned intervention
   without readout, readout not interpretability, C4 heuristic importance, year). For an EXCLUDED paper check whether it
   should in fact be included (and vice versa).
2. Row split: should rows be merged (same R, π, U = variants) or split (independent R / trigger / operation, outer–inner)?
3. For every row check these fields against the paper: route, R1 (family phrase and mechanism), R2, R4 (= r4rule(R1, V1)),
   pi1 (priority rule!), pi2, pi3 + period (conventions: fixed-operator rule, dataset-level once = L0, per input = L1,
   re-read after intervening with a fixed period = L2, training-step readout in loss = L2), U1, U2 family, U6 (DERIVED rule),
   G1 (dedicated categories first), V1 (evidence for the readout itself), obf (only training-time L2 with readout in loss /
   reward and M3 model parameters), grade (A all experiment tables read; B main results; C numbers only in figures).
4. E: check up to 6 numbers: each must appear in the paper with the stated meaning and table / figure number
   (rounding of a longer printed value is fine).

Write `SCRATCH\verify\<arxiv id>.json` for each paper:
```
{"paper": "<id>", "verdict_ok": true|false, "proposed_verdict": null | "include" | "exclude", "verdict_evidence": "...",
 "split_ok": true|false, "split_note": "...",
 "row_checks": [{"row_id": "...", "field": "...", "current": "...", "proposed": "<full new value in the dataset's style>",
                 "severity": "error" | "debatable", "evidence": "<quote ≤ 25 words + section / table / equation>"}],
 "e_checked": <n>, "e_ok": <n>, "e_problems": ["..."]}
```
`severity: "error"` only when the current value contradicts the paper or the codebook; otherwise "debatable".
Do NOT edit `rows\*.json` or any repo file. Final reply: one line per paper:
`<id> | verdict ok/CHANGE | errors <k> | debatable <m> | E <ok>/<checked>`.
