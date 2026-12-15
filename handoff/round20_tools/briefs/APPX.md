# Appendix check brief (survey dataset, round 19)

SCRATCH = <HOME>\AppData\Local\Temp\claude\89a89d81a99c8afd\d8013a1e-07be-4133-b324-296e98a97e94\scratchpad

Each existing dataset row (a feedback loop: readout R → controller π → intervention U on model state M) was
annotated from the paper's method section and MAIN results table only (grade B). Your job: read the WHOLE paper text
(body + every appendix + every secondary table) and check the row against it. Codebook for field meanings:
`<OLD_WORKSPACE>\xai\integrate.py` lines 47–95, and `SCRATCH\BRIEF.md` (π3 conventions, π1 priority rule).
The text file is the latest arXiv HTML version; if the row's numbers come from another version, say so.

For each row write `SCRATCH\appx\<row id>.json`:
```
{"id": "<row id>", "paper_version": "<e.g. arXiv v3, date>",
 "E_check": [{"claim": "<number or statement in E>", "paper": "<what the paper says>", "where": "<Table/Fig/section>", "ok": true|false}],
 "appendix_findings": ["<facts from appendices / secondary tables that qualify or extend the row: extra models or datasets,
     side-effect measurements (→ V3), ablations that contradict the main claim, failure cases, readout validation (→ V1),
     hyper-parameter sensitivity, etc. each with location>"],
 "field_corrections": {"<field>": {"old": "...", "new": "...", "evidence": "<quote ≤ 20 words + location>"}},
 "P3_addition": "<one or two sentences to append to P3, or empty>",
 "upgrade_to_A": true|false}
```
Check every number in E. `upgrade_to_A` is true only if, after your reading, the row's E/P fields plus your additions
cover all experiments of the paper. Facts only; no guessing. Do not edit any other file. Final reply: one line per row,
`<id> | E ok k/n | corrections: <fields or none> | A: yes/no`.
