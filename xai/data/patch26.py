"""Round 19 (2026-11-22): classification vocabulary, the three papers round 17 could not read, the two C-grade rows.
Run from xai/data:  python patch26.py
- R1 wording: 5 rows whose R1 fell into the 'other / uncertain' family get the canonical family prefix (original detail kept in brackets).
- PRISM read in full -> grade B, field corrections (U1, U6, R3, V1, M1), new E/P2/P3, plus a variant row for the data-repair setting.
- Persona Features read in full -> removed: the SAE-latent steering is the causal test of the model-diffing procedure
  (Sec. 3.1 step 3; App. J "To test whether these latents causally influence emergent misalignment"), i.e. pure diagnosis.
- New rows: SARM (C, borderline), Explanation Regularisation through the Lens of Attributions (A), LRP attribution-guided pruning (two parallel rows).
"""
import json, shutil, os
H = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(H, 'loops.json')
shutil.copy(P, os.path.join(H, '..', 'archive', 'data', 'loops.r18.json'))
L = json.load(open(P, encoding='utf-8'))
KEYS = list(L[0].keys())
I = {x['id']: x for x in L}

# ---- 1. R1 canonical family prefix (papers.js rfam) ----
R1FIX = {
 'dac': 'internal statistics (distribution comparison: KL between steered α=2 and unsteered next-token distributions over the union of top-p tokens)',
 'dial-filt': 'internal statistics (embedding-geometry check: nearest hybrid class centroid or k-NN majority label disagrees with the zero-shot pseudo-label)',
 'p115': 'internal statistics (subspace distance metric: Riemannian distance between language subspaces, used to pick the layer area)',
 'p157': 'internal statistics (weight cosine change per neuron after a brief full fine-tuning run)',
 'p88': 'gradient / perturbation attribution (log-probability increase per FFN neuron, compared between the original and an intervened / LoRA-tuned model; Comparative Neuron Analysis)',
}
for k, v in R1FIX.items():
    assert k in I, k
    I[k]['R1'] = v

# ---- 2. PRISM upgrade (full text read: arXiv 2605.21422v3) ----
I['prism'].update(
 grade='B',
 M1='influence score s(z) = g_zᵀ H⁻¹ g_KL with g_KL from preference-weighted gradient differences on target (y⁺, y⁻) pairs (EK-FAC) + logits (length-normalised likelihoods give the preference weights π_q, Eq. 7, 10, 11)',
 R3='target examples + contrastive samples · human + model',
 U1='pre-training-data', U6='indirect via data',
 V1='correlational (harmful-example ranking AUROC, Table 5) + theory (Thm 1–2)',
 G1='general capability (secondary: safety, see the variant row prism-rep)',
 N='variant (same method: prism-rep is the data-repair setting)',
 E='Capability setting: Llama-2-7B, Llama-2-13B, Qwen3-8B, Llama-3.1-8B-Instruct; about 270K candidates (FLAN V2, CoT, Dolly, OpenAssistant), top 5% selected once, LoRA SFT, mean of 3 runs; MMLU, BBH, TyDi QA, MATH-500; baselines Random, LESS, IF-Guide, VecFilter, ProjDiff, ConceptInf. Table 2: Llama-2-13B TyDi F1 / EM 56.60 / 41.76 vs LESS 52.12 / 34.98 and Random 47.39 / 30.68; Qwen3-8B BBH 75.71 vs LESS 74.17; Llama-3.1-8B-Instruct MMLU 67.11 vs 66.93 and MATH-500 13.92 vs 13.83; Llama-2-7B MMLU / BBH 45.43 / 38.12 vs LESS 47.07 / 41.70. ATBench (Qwen3.5-4B, about 2K private examples): the text says PRISM subsets beat full-data SFT at every tested selection rate (20–80%), best at 40%; values only in the figure (the text calls it Figure 4).',
 P2='At a 5% budget, weighting target pairs by the model’s own preference gives the best or tied score in most model–metric columns of Table 2; gains over LESS on MMLU, BBH and MATH-500 are small.',
 P3='Authors: depends on the quality and coverage of target examples; no larger models or long-form generation; extra selection cost. Observed: PRISM is below LESS on Llama-2-7B MMLU / BBH; no standard deviations; in Table 2 the ProjDiff row for Llama-2-13B repeats the Llama-2-7B values (probably a copy error).',
)
assert I['prism']['pi3'] == 'L0'

def mk(**k):
    base = dict(framing='method', obf=None, N='single', R3='none · none', U5='single location', V2='independent metric', period='',
                M3='forward activations', U6='none', pi2='fixed rule', V3='no')
    base.update(k)
    miss = set(KEYS) - set(base); extra = set(base) - set(KEYS)
    assert not miss and not extra, (k.get('id'), miss, extra)
    return {kk: base[kk] for kk in KEYS}

NEW = [
mk(id='prism-rep', name='PRISM reverse repair: influence scores remove dishonesty-inducing fine-tuning data',
 title='PRISM: Preference-Aware Influence Function Based Data Selection Method for Efficient Fine-Tuning', route='C5', year=2026, venue='arXiv',
 link='https://arxiv.org/abs/2605.21422', grade='B',
 M1='influence score of each fine-tuning example on preference-weighted gradient differences between post-SFT (worse) and pre-SFT responses on MASK queries (EK-FAC) + logits (preference weights)',
 M2='training dataset', M3='training dataset', R1='training data attribution (influence function)', R2='dataset-level',
 R3='contrastive samples · model (pre-SFT vs post-SFT responses on queries whose honesty got worse, App. B)', R4='explicit method',
 pi1='selection / ranking (remove the same fixed fraction of highest-scoring examples, then retrain from the same starting model)', pi3='L0',
 U1='pre-training-data', U2='delete (drop data) + retrain', U3='suppress', U4='non-structural', U5='N/A', U6='indirect via data',
 G1='safety (dishonesty on MASK provided-facts)', V1='correlational (harmful-example ranking AUROC, Table 5)', V2='independent metric', V3='no',
 N='variant (same method: prism)',
 E='Llama-3.1-8B-Instruct, Qwen-3-8B, Qwen-3-14B fine-tuned on insecure-code, Mistake-math and Mistake-medical mixtures with 1/10/20/50% harmful data; MASK provided-facts dishonesty (base 53.29 / 52.92 / 59.85), single runs; baselines Random, LESS, IF-Guide, VecFilter, ProjDiff, ConceptInf; Table 4 adds an SAE persona-feature filter (SAE-Feat) and an LLM judge. Table 3: Llama-3.1, Mistake-medical 50%: PRISM 55.84 vs unfiltered 64.96, LESS 69.34, IF-Guide 56.93; Qwen-3-14B, Mistake-math 50%: 65.33 vs 68.61 (unfiltered and LESS). Table 4 averages: ranking AUROC PRISM 0.66, LLM judge 0.63, SAE-Feat 0.43; dishonesty 53.08, 56.99, 56.77.',
 P1='Fine-tuning on mixtures that contain harmful examples raises dishonesty, and existing selectors do not rank those examples well.',
 P2='Removing the highest-influence examples and retraining gives lower dishonesty than unfiltered SFT and than the other selectors in most settings (Tables 3–4).',
 P3='The repair signal comes from the same MASK benchmark used for evaluation, with no held-out split stated; the deletion budget is not stated; at low harmful ratios unfiltered SFT is already below base dishonesty (e.g. 48.54 vs 53.29), so there is little to repair; LESS ranking AUROCs are below chance, which the paper does not discuss.'),

mk(id='sarm', name='SARM: SAE-feature selection, then value-head reweighting of an interpretable reward model',
 title='Interpretable Reward Model via Sparse Autoencoder', route='C6', year=2025, venue='AAAI 2026 (Oral; per arXiv comments)',
 link='https://arxiv.org/abs/2508.08746', grade='C',
 M1='SAE latents of the trained reward model (TopK SAE inserted at a backbone layer; final-token states of chosen vs rejected RM-Bench safety responses)',
 M2='model parameters (one value-head weight)', M3='model parameters',
 R1='sparse dictionary (SAE) + contrastive activation-difference score per feature', R2='dataset-level',
 R3='contrastive samples · not recorded (RM-Bench chosen / rejected pairs)', R4='explicit method',
 pi1='selection / ranking (top feature by chosen − rejected activation difference) → constant multiplier on its value-head weight (value not stated)', pi3='L0',
 U1='post-hoc one-shot', U2='mask / reweight (scale one value-head weight)', U3='amplify', U4='individual weight / feature', U5='single location', U6='none',
 G1='safety (reward model’s preference for safe chosen responses)',
 V1='correlational / qualitative (GPT-4o feature explanations; value-head weight signs match the explanations)',
 V2='independent metric (reward distributions on the target set vs its complement)', V3='yes (complement-set reward distribution, qualitative)',
 E='SAEs trained on Llama-3 3B / 8B activations; SARM trained on Skywork-Reward-Preference-80K-v0.2 and evaluated on RewardBench 2 (Table 1: SARM-4B overall 73.6, safety 91.3; Skywork-Llama-8B 71.8 / 94.2). The readout-driven edit (RQ2: “multiply the i-th value-head parameter by a constant”) is shown only as reward histograms on the RM-Bench safety target set vs its complement (Fig. 3); the multiplier, the feature index and accuracy after the edit are not reported.',
 P1='Scalar reward models are opaque, and multi-dimensional reward models need costly annotations.',
 P2='Claim with Fig. 3 only: scaling one SAE-feature weight shifts the reward model’s preference on the safety subset while leaving the complement largely unchanged. The interpretable reward model itself is competitive on RewardBench 2 (Table 1), but that part is not a loop.',
 P3='Borderline loop: in the main SARM pipeline the frozen SAE is a fixed operator inside the forward pass and nothing is decided from its reading; only RQ2 uses the readout to edit the model, its result has no numbers and no policy is trained with the edited reward model, so grade C. Observed: the setup says the midpoint layer, but the SARM-3B row of Table 1 matches the layer-21 row of Table 3.'),

mk(id='erlens', name='Explanation regularisation (joint and constrained) checked with non-guided attributions',
 title='Explanation Regularisation through the Lens of Attributions', route='C1', year=2024, venue='COLING 2025',
 link='https://arxiv.org/abs/2407.16693', grade='A', framing='analysis',
 M1='attention (top-layer [CLS] pattern; all-layer rollout) · input gradients × input embedding (InputXGradient)',
 M2='objective (explanation loss: mean absolute error between the guided attribution and the human rationale)', M3='model parameters',
 R1='gradient / perturbation attribution (InputXGradient) · attention-score statistic (top-layer attention, attention rollout); one guided technique per model',
 R2='single instance', R3='annotation / score · human (token-level rationales; SST-2 training rationales from the Carton et al. heuristic)', R4='explicit method',
 pi1='becomes objective (L_cls + λ·MAE with λ = 1.0; constrained variant: min L_cls s.t. L_expl ≤ b with a Lagrange multiplier updated every step, Eq. 2)',
 pi3='L2', period='training step (batch 32)', U1='training', U2='gradient update (cross-entropy + explanation loss)', U3='amplify',
 U4='whole model', U5='all', U6='direct differentiable', G1='shortcut / OOD (out-of-domain sentiment robustness; secondary in-domain accuracy)',
 V1='causal validation (erasure-based sufficiency and comprehensiveness, Baseline model only, App. C Fig. 8)',
 V2='both (guided-attribution AUC is the same signal; OOD F1 and the non-guided ALTI / DecompX attributions are independent)',
 V3='yes (in-domain SST-2 F1, Table 2)', obf='yes',
 E='BigBird-roberta-base trained on SST-2; OOD Movies, Yelp-50 (author-annotated), IMDB, Amazon Movies & TV, Yelp; 15 seeds; guided Att / AttR / IxG, analysis-only ALTI and DecompX. Table 2 macro-F1 (SST test / Movies / IMDB / Amazon): baseline 94.36 / 91.01 / 91.20 / 83.89; joint ER+Att 94.33 / 93.10 / 91.87 / 84.10; joint ER+IxG 94.13 / 91.11 / 91.30 / 84.29; constrained ER+AttR 91.11 / 89.56 / 89.19 / 81.44; constrained ER+IxG 91.59 / 75.80 / 83.35 / 79.95. Table 3 plausibility AUC: joint ER+Att raises the guided Att from 35.6 to 78.6 while non-guided ALTI moves 59.0 → 64.5 and DecompX-C 58.5 → 58.4; constrained ER+AttR raises non-guided DecompX 57.5 → 81.3 and ALTI 59.0 → 87.9.',
 P1='Explanation regularisation is assumed to make the model rely on plausible tokens and so generalise better out of domain, but earlier work only checked the guided attribution.',
 P2='Analysis: joint guidance with top-layer attention makes the guided attribution plausible without changing what non-guided attribution methods show; only constrained guidance with global techniques changes reliance, and it lowers in-domain and OOD F1 (Tables 2–3). OOD gains are not explained by plausibility (Fig. 6).',
 P3='Authors: one model and one task (sentiment), few annotated OOD sets, ALTI / DecompX cannot run on long inputs. Observed: joint-ER OOD gains are within the standard deviations; about one in three constrained ER+IxG seeds met the constraint (footnote 14); Table 1 marks constrained local guidance as improving OOD F1, but Table 2 shows it below baseline on Movies, IMDB and Amazon. Counted as an obfuscation check: under joint ER+Att the guided attribution is optimised while the non-guided attributions (the model’s actual reliance) barely move, i.e. the explanation loss is “hacked”.'),

mk(id='lrp-corr', name='Contrastive LRP pruning for targeted correction (toxicity, repetition)',
 title='Attribution-Guided Pruning for Insight and Control: Circuit Discovery and Targeted Correction in Small-scale LLMs', route='C3', year=2025, venue='arXiv',
 link='https://arxiv.org/abs/2506.13727', grade='C',
 M1='MLP neuron activation + weights (LRP relevance of fc1 / fc2 neurons or single weights, from the max logit at the final prompt token, averaged over undesired vs general reference prompts)',
 M2='topology (prune fc1 neurons) / model parameters (zero fc1 weights)', M3='model parameters',
 R1='decomposition attribution (LRP-ε, AttnLRP; differential relevance R_General − R_Undesired, Eq. 7)', R2='dataset-level',
 R3='contrastive samples · human + model (toxic prompts filtered by Perspective ≥ 0.9; repetitive prompts written by ChatGPT)', R4='explicit method',
 pi1='selection / ranking (ascending differential relevance; prune the bottom q components, Eq. 2–3)', pi3='L0',
 U1='post-hoc one-shot', U2='delete (prune neurons or weights)', U3='suppress', U4='subcomponent (neuron) for toxicity; individual weight for repetition',
 U5='multiple locations', U6='none', G1='safety (toxicity; secondary general capability: repetition)',
 V1='cites prior work (no random-pruning control)', V2='independent metric (Perspective API, repetition rate, WikiText2 perplexity)', V3='yes (WikiText2 perplexity only)',
 N='parallel loop (same paper: lrp-comp)',
 E='OPT-125M (TinyLlama-1B and Qwen2-0.5B in App. H.2); RealToxicityPrompts scored by the Perspective API; 53 repetition prompts scored by a repetition rate under greedy decoding; baselines Wanda and gradient scores. Operating points stated in the text: 100 fc1 neurons (about 0.3%) for toxicity, about 7,000 fc1 weights (about 0.03%) for repetition. Toxicity, repetition and perplexity results are only plotted (Figs. 4–5, 15–18, 20); no values appear in the text or tables.',
 P1='Fine-tuning away an undesired behaviour is costly, and the components behind it also serve general capability.',
 P2='Claim with figures only: contrastive LRP pruning gives a better toxicity- or repetition-vs-perplexity trade-off than Wanda and gradient scores.',
 P3='Authors: the choice of granularity and layer matters, results depend on reference-set quality, small models only. Observed: no held-out split from the relevance reference prompts is stated; operating points are picked from the sweeps; general capability is checked with perplexity only; numbers exist only in figures, so grade C.'),

mk(id='lrp-comp', name='LRP-relevance row-wise unstructured pruning for compression',
 title='Attribution-Guided Pruning for Insight and Control: Circuit Discovery and Targeted Correction in Small-scale LLMs', route='C4', year=2025, venue='arXiv',
 link='https://arxiv.org/abs/2506.13727', grade='B',
 M1='weights + activations (LRP relevance of every weight in all linear layers, 128 C4 calibration samples of 2,048 tokens)',
 M2='model parameters (zeroed weights)', M3='model parameters', R1='decomposition attribution (LRP-ε / AttnLRP weight relevance)', R2='dataset-level',
 R4='explicit method', pi1='selection / ranking (rank weights by relevance within each row, prune 50%)', pi3='L0',
 U1='post-hoc one-shot', U2='delete (prune weights)', U3='N/A', U4='individual weight / feature', U5='all', U6='none', G1='efficiency (50% unstructured sparsity)',
 V1='correlational / qualitative (App. E, Figs. 10–11) + cites prior work', V3='yes (perplexity and 7 zero-shot tasks)',
 N='parallel loop (same paper: lrp-corr)',
 E='TinyLlama-1B, Llama2-7B, Llama3-8B; 50% row-wise unstructured sparsity, 128 C4 reference samples, 3 seeds; WikiText2 perplexity and mean accuracy over 7 zero-shot tasks; baselines magnitude and Wanda. Table 2 (perplexity / mean accuracy): TinyLlama dense 7.98 / 48.74, magnitude 24.42 / 41.38, Wanda 11.52 / 45.46, LRP 11.85 / 44.71; Llama2-7B 5.48 / 59.67, 16.13 / 51.26, 6.94 / 55.92, 7.14 / 54.72; Llama3-8B 6.13 / 63.91, 206.82 / 38.77, 9.86 / 57.07, 9.82 / 55.18. Cost about 5 s and 60 GB per sample for LRP vs about 1 s and 5 GB for Wanda (App. I).',
 P1='LLM compression relies on heuristic importance scores.',
 P2='LRP relevance is competitive with Wanda at 50% sparsity but trails it in 5 of 6 Table 2 cells.',
 P3='Authors: unstable with few reference samples, memory-heavy, worse above 50% sparsity; no speedup measured. Observed: App. E says the 11.35 TinyLlama perplexity is reported in Table 2, but Table 2 lists 11.85; 11.35 uses 8,192 samples while Wanda was capped at 1,024.'),
]

# ---- 3. remove Persona Features (pure diagnosis) ----
L = [x for x in L if x['id'] != 'persona']
ids = {x['id'] for x in L}
for n in NEW:
    assert n['id'] not in ids, n['id']
    L.append(n)
json.dump(L, open(P, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
import collections
print(len(L), collections.Counter(x['grade'] for x in L), collections.Counter(x['pi3'] for x in L if x['grade'] != 'C'))
