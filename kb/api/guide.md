# XAI survey knowledge base: precomputed query results

Base URL: https://nchu-orange-lab.github.io/XAI-search-website/kb/api/

These files are for assistants that can only read public URLs. They hold results computed from the published
survey data (site build site_20261221_093810; classification standard v6.0-draft5). Read `index.json` first.

## What the knowledge base is

A survey of 2024-2026 papers in which an interpretability readout (R) is passed to a controller (pi) that drives an
intervention (U) on model state (M), its training, input or output. 4,601 papers with 7,689 coded "loops"
(one readout -> controller -> intervention setting of a paper) are formally included. 6,702 further records
are in the candidate list (checked papers that do not form a complete loop).

## Files

- `index.json`: every field with its values, the number of loops and papers per value, and the file list.
- `cross-<a>-<b>.json`: the number of loops for every combination of two fields. Available pairs are listed in
  `index.json` under `cross_tables`.
- `by-<field>-<value>.json`: for one value of a field, the total number of loops and papers and the 100 most cited
  loops, each with its key fields and a method summary (P2, in Traditional Chinese). Available files are listed in
  `index.json` under `value_lists`.
- Paper cards: `https://nchu-orange-lab.github.io/XAI-search-website/kb/papers/<card>.json`, where `<card>` is the `card` value of a row in a `by-...` file (the
  arXiv id for most papers; null when a paper has no card). A card lists the loops of the paper with their coding and
  summaries; for a candidate-list paper (id = arXiv id) it holds the review record with reusable components.
- Full data: `https://nchu-orange-lab.github.io/XAI-search-website/data/loops.json` (large) and the search pages `https://nchu-orange-lab.github.io/XAI-search-website/index.html`, `https://nchu-orange-lab.github.io/XAI-search-website/candidates.html`.

## Limits of these files

Only single-field lists and two-field tables are precomputed. A query with three or more conditions, text search,
or "closest designs" needs the command-line tool `xkb.py` (or the full `loops.json`). The value lists stop at
100 loops; `total` gives the real count.

## Reporting rules

1. State only what the files show, and name the paper (title, arXiv id or loop id, link) and the site build.
2. P1-P3 and E are annotators' summaries. Check numbers against the paper before citing them.
3. A count of 0 describes this knowledge base only. It does not show that no such work exists, and some
   combinations cannot occur under the classification standard. Say "0 of the 7,689 included loops are coded
   this way", not "nobody has done this".
4. Do not draw novelty conclusions. Report the closest included work and which fields are the same or different.
5. An idea that combines parts of several papers is an inference: label it "to be verified".
6. R1 counts the primary readout only; R1b is the secondary readout. closed = True means closure level pi3 = L2.
