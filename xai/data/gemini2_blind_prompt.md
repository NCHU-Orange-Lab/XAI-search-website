# Independent second annotation (blind)

You are an independent second annotator for an inter-annotator agreement check. Read ONLY the files named below in this
folder (<OLD_WORKSPACE>\.gemini_upload\). Do NOT open any other file on this computer (in particular nothing
under <OLD_WORKSPACE>\xai or \handoff, and no scratchpad files), and do not search the web: the point is that you
have not seen anyone else's labels. Read each paper's method and experiment sections (PDFs: use the Read tool with the
`pages` parameter, at most 20 pages per call; .txt: read in chunks). Label ONE feedback loop per paper. Facts only.

DEFINITION. A feedback loop: a readout R reads an interpretability signal from the model's own computation (gradients,
activations, attention, weights, probes, SAE features, logit lens, attribution, a monitor reading the chain of thought); a
controller π turns the reading into a decision; an intervention U changes the model, its training, its input context, or
its output / decoding.

FIELDS AND ALLOWED VALUES (pick exactly one value per field):
1. route: C1 explanation-guided training signals (readout in a loss or reward; masked fine-tuning of located units) | C2 explanatory interactive learning / human-in-the-loop debugging | C3 artifact removal, concept erasure, circuit ablation | C4 compression (pruning, quantisation, KV cache) | C5 attribution- and slice-guided data curation | C6 locate-then-edit and unlearning | C7 representation steering and decoding intervention (also retrieval / abstention / early-exit triggers) | C8 monitor-signal feedback (CoT monitor, deception probe)
2. R1 readout mechanism: gradient/perturbation attribution | decomposition attribution (LRP) | training data attribution | linear direction/probe | sparse dictionary (SAE) | nonlinear probe | causal intervention/localization | logit lens | architecture-built-in | model-as-judge | internal statistics (activation / attention statistics, entropy, cosine, distance, uncertainty)
3. R2 aggregation of the reading used for the decision: single instance | dataset-level | cross-model contrast
4. pi1 mapping, choose by this priority (first that applies): (1) whether to intervene: threshold gate | conditional routing; (2) the reading itself becomes a loss / reward term: becomes objective; (3) which targets (components, data, tokens, candidates): selection/ranking; (4) how much, computed from the reading: continuous proportional | closed-form solve | iterative search/optimization; (5) a fixed amount: fixed operator | constant
5. pi2 who applies pi1: fixed rule | human | learned controller | other model
6. pi3 closure: L0 = the reading is used once at dataset level, or the intervention is a fixed operator (e.g. adding a fixed vector, a fixed projection, clamping; a strength that is only a function of the projection on the SAME direction still counts as a fixed operator); L1 = read once per input / per batch and decide, never re-read after intervening; L2 = the already-intervened state is read again and the new reading changes the next intervention, with a fixed period (layer, token, reasoning step, retrieval round, training step, edit round, human round). Conventions: masks or gates learned once on a dataset by gradient descent and then fixed = L0; an iterative optimisation inside ONE intervention = L1; a readout inside a loss or reward that is recomputed on the model being trained every step = L2.
7. U1 stage: pre-training-data (data selection before training) | training | post-hoc one-shot | inference
8. U6 optimization pressure: none (inference or post-hoc) | indirect via data | structural constraint (training with masks / freezing / projections chosen by the reading) | direct differentiable (reading in the loss) | RL/preference (reading in the reward)
9. G1 primary goal, use the dedicated category first: safety | factual knowledge (incl. hallucination) | fairness | privacy/unlearning | shortcut/OOD; otherwise controllability (user-specified attributes: style, persona, language, topic) | general capability (task performance) | efficiency
10. conf: your confidence high | med | low

OUTPUT: write exactly one line per paper, semicolon-separated, nothing else, to the output file named in your task:
id;route;R1;R2;pi1;pi2;pi3;U1;U6;G1;conf

PAPERS (id | file | which loop):
group A
projectaway | projectaway.txt | ProjectAway: the hallucination-reduction step (not the detection-only evaluation)
lrp-comp | lrp-comp.txt | the general compression / pruning experiment (not targeted correction, not circuit discovery)
capprune | capprune.pdf | CAP, the proposed pruning method
prism | prism.pdf | PRISM: the capability-oriented data selection setting (not the dishonesty repair setting)
saev | saev.pdf | SAE-V: the data filtering use
group B
pisces | pisces.pdf | PISCES, the proposed method
saeunk | saeunk.pdf | the proposed SAE-guided unlearning method
sspu | sspu.pdf | SSPU, the proposed unlearning method
ctrla-mon | ctrla-mon.pdf | CtrlA: the confidence-monitoring part that decides retrieval (not the honesty steering part)
sac | sac.pdf | Sparse Activation Control, the proposed method
group C
gss | gss.pdf | the proposed method (gated subspace steering)
factcheckmate | factcheckmate.pdf | FactCheckmate, the proposed method
vonrutte | vonrutte.pdf | concept guidance with probe vectors, the proposed method
micot | micot.txt | the paper's proposed training method
safeswitch | safeswitch.pdf | SafeSwitch, the proposed method
