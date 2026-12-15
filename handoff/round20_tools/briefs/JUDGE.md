# Judge brief: settle disputed annotation fields

SCRATCH = <HOME>\AppData\Local\Temp\claude\89a89d81a99c8afd\d8013a1e-07be-4133-b324-296e98a97e94\scratchpad
REPO    = <OLD_WORKSPACE>

For each paper in your manifest, `SCRATCH\verify\<arxiv id>.json` may contain proposals with severity "error" (and possibly
a proposed verdict change or a split note) against the annotation in `SCRATCH\rows\<arxiv id>.json`. Two readers disagree;
you decide. Codebook: `REPO\xai\integrate.py` lines 47–95; `SCRATCH\BRIEF.md` ("Inclusion test", "π3 closure conventions",
"π1 priority rule"); `SCRATCH\READ.md` section 2; `REPO\handoff\checks\audit.py` `r4rule`.

For every "error" proposal and every proposed verdict change: read the relevant part of the paper (`SCRATCH\papers\<id>.txt`)
and decide "keep" (current value right or both defensible) or "change" (proposal right; give the final value, which may differ
from both). Ignore "debatable" proposals. If a verdict changes to exclude, give exclusion_category and reason; if it changes to
include, write the full row(s) following READ.md section 2.

Write `SCRATCH\judge\<arxiv id>.json` only for papers that had at least one error proposal or verdict change:
```
{"paper": "<id>", "verdict": "keep" | "include" | "exclude", "exclusion_category": null | "...", "reason": "...",
 "new_rows": null | [<full 36-key rows, only when the verdict flips to include or the split must change>],
 "decisions": [{"row_id": "...", "field": "...", "decision": "keep" | "change", "final": "<value>", "evidence": "<quote + location>"}]}
```
Do NOT edit rows or repo files. Final reply: one line per judged paper: `<id> | changes <k> | keep <m> | verdict <...>`.
