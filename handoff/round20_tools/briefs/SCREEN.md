# Screening brief (title + abstract only; high recall)

Survey scope: 2026 papers whose method READS an interpretability signal from a model's own internal computation and
USES that reading to CHANGE the model, its training, its input context, or its output / decoding.

Interpretability readouts that count: probes (linear / nonlinear) on hidden states, difference-in-means or PCA
directions from activations, sparse autoencoder / transcoder / crosscoder features, attribution (gradient, integrated
gradients, LRP, attention-based attribution), causal tracing / patching / circuit discovery used to LOCATE components,
logit lens / tuned lens, attention-head or neuron identification (retrieval heads, safety heads, sink tokens with a
validated role), internal-state uncertainty / entropy of hidden states, training-data attribution / influence functions,
concept bottleneck concepts, a monitor reading the model's chain-of-thought.

Uses that count: steering / adding or removing directions (incl. gated / conditional / adaptive steering), pruning or
quantising components chosen by the readout, editing weights at located positions, unlearning located components,
selecting / filtering / reweighting training data by attribution, putting the readout into a loss or RL reward
(incl. probe-based or SAE-feature rewards, CoT-monitor rewards), decoding interventions (contrastive layers, logit-lens
based decoding), triggering retrieval / abstention / early exit / re-generation from internal states, KV-cache
eviction or head selection based on identified head roles, human-in-the-loop correction of concepts / explanations.

EXCLUDE (say "exclude" only if clearly one of these):
- pure analysis / diagnosis (interventions only to show causality, no improvement experiment);
- detection only (a probe or monitor that flags inputs but does not change what is generated);
- attacks / jailbreaks / removing safety;
- learned interventions with no interpretability readout deciding them (ReFT, LoRA variants, learned steering
  trained end-to-end by a task loss, routers / gates trained end-to-end);
- compression using plain magnitude / heuristic importance with no interpretability validation;
- surveys, position papers, pure benchmarks of interpretability methods that do not intervene.

When unsure, keep it as "maybe". Missing a relevant paper is worse than keeping an irrelevant one.

Output: ONLY lines of the form
<arxiv id> TAB <likely|maybe> TAB <route guess C1–C8> TAB <readout → how it is used → what is changed, ≤ 25 words>
for the kept papers, nothing for excluded ones. Route guide: C1 explanation-guided training signals (readout in loss /
reward, masked fine-tuning of located units), C2 interactive debugging / human-in-the-loop with explanations or
concepts, C3 artifact removal / concept erasure / circuit ablation, C4 compression (pruning, quantisation, KV cache),
C5 attribution-guided data curation, C6 locate-then-edit and unlearning, C7 representation steering and decoding
intervention (incl. retrieval / abstention triggers), C8 monitor-signal feedback (CoT monitor, deception probe in
training or at inference).
At the end add one line: "COUNT likely=<n> maybe=<n> of <total read>".
