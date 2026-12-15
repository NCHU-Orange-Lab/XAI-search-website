"""Round 16: remaining candidates from Lee et al., Wehner et al. long tail, and recent closed-loop candidates (2026-11-22)."""
import json, shutil
P = '/home/claude/xai/data/loops.json'
shutil.copy(P, '/home/claude/xai/data/loops.r15.json')
L = json.load(open(P)); ids = {l['id'] for l in L}
def mk(**k):
    base = dict(framing='method', obf=None, N='single', R3='none · none', U5='single location', V2='independent metric', period='', M3='forward activations', U6='none', pi2='fixed rule')
    base.update(k); return base
NEW = [
mk(id='hegde', name='SAE gender-bias features subtracted at the last layer', title='Effectiveness of Sparse Autoencoder for understanding and removing gender bias in LLMs', route='C7', year=2024, venue='NeurIPS 2024 SciForDL Workshop', link='https://openreview.net/forum?id=IxEMXN5hCg', grade='B',
 M1='layer-12 residual-stream SAE features (25k, Neuronpedia) on gender words and on gender-neutral stereotype sentences', M2='forward activation (layer-12 residual stream)', R1='sparse dictionary (SAE) + automated explanations (GPT-4o) + co-activation with gender features', R2='dataset-level', R3='target examples · human',
 pi1='selection / ranking (stereotype-triggered features that co-activate with gender features) → fixed operator (subtract each selected feature’s own decoded contribution f_i·W_dec,i)', pi3='L0', U1='inference', U2='overwrite / clamp', U3='suppress', U4='individual weight / feature', U5='single location', G1='fairness (gender and religious stereotypes)',
 V1='none found', V3='no',
 E='GPT-2 small, Neuronpedia SAEs; about 13k gender-neutral sentences (Dong et al. 2024). Gender Logits Difference 0.24 → 0.199 overall, largest drops for professions; religious stereotypes “terrorists” 0.963 → 0.519, “extremists” 0.949 → 0.527; instruction guiding had minimal effect.',
 P1='Fine-tuning and steering for debiasing need data and compute.', P2='SAE features locate bias-inducing components, and removing them lowers gender logit gaps.',
 P3='GPT-2 small only; no fluency or capability metric in the text read; no strength sweep; workshop paper.'),
mk(id='safepatching', name='SafePatching: SNIP-saliency-selected safety and over-safety patches', title='Towards Comprehensive Post Safety Alignment of Large Language Models via Safety Patching', route='C6', year=2024, venue='IJCAI 2026', link='https://arxiv.org/abs/2405.13820', grade='B',
 M1='SNIP-style saliency |W·∇L| of each weight on 500 harmful prompts, for the gradient-ascent (safety) and gradient-descent (over-safety) patches', M2='model parameters (patch merge)', M3='model parameters', R1='gradient / perturbation attribution (SNIP saliency)', R2='dataset-level', R3='target examples · human',
 pi1='selection / ranking (top 3% safety-patch and top 2% over-safety-patch weights by saliency; safety patch applied on its top set minus the over-safety top set) → constant merge weights α, β', pi3='L0', U1='post-hoc one-shot', U2='weight merge', U3='bidirectional', U4='individual weight / feature', U5='multiple locations', G1='safety (jailbreak; over-safety; utility)',
 V1='qualitative (salient over-safety weights sit in lower layers and attention, safety weights in middle layers and FFNs)', V3='yes (MMLU, HellaSwag, ARC, WinoGrande, BBH, GSM8K, MATH, MT-Bench)',
 E='LLaMA-2-7B-Chat, LLaMA-3-8B-Instruct, Gemma-1.1-7B-it, Mistral-7B-Instruct-v0.1; AdvBench with GCG, AutoDAN, PAIR, ICA; XSTest, OKTest. LLaMA-2-7B-Chat: seen ASR 24.00 → 7.25, unseen 21.00 → 7.50, XSTest refusal 8.00 → 3.33, OKTest 4.67 → 2.33, MT-Bench 6.01 → 6.14 (TIES-Merging 12.00 / 11.00 / 7.67 / 6.00; SafeDecoding ASR 2.00 but XSTest refusal 80.80). Continual setting: Beavertails harmfulness 24.76 → 8.38.',
 P1='Post-hoc safety alignment trades safety against over-refusal and utility.', P2='Patches from gradient ascent and descent on the same harmful data, placed by saliency, improve safety and reduce over-safety together.',
 P3='Read arXiv v2 (Dec 2024); the IJCAI 2026 version has a different author list; models ≤ 8B; larger α, β hurt utility on Mistral and Gemma; the saliency choice is not ablated against random placement in what was read.'),
mk(id='privacyrestore', name='PrivacyRestore: probe-selected heads receive trained restoration vectors', title='PrivacyRestore: Privacy-Preserving Inference in Large Language Models via Privacy Removal and Restoration', route='C7', year=2024, venue='arXiv', link='https://arxiv.org/abs/2406.01394', grade='B',
 M1='per-head last-token states; binary probe per privacy-span type', M2='forward activation (last-token states of the selected heads)', R1='trained probe (per-head logistic probe; Common Top-K over averaged rank scores)', R2='dataset-level', R3='target examples · model',
 pi1='selection / ranking (Common Top-K heads by probe accuracy: K = 175 or 125) → trained restoration vectors (ORPO) weighted by span importance from a client-side BERT, plus d_χ-privacy noise', pi3='L0', U1='inference', U2='add / subtract vector', U3='amplify', U4='subcomponent', U5='multiple locations', G1='privacy / unlearning (privacy-preserving inference)',
 V1='none found', V3='yes (throughput)',
 E='Llama2-chat-7b server, BERT-base client; Pri-DDXPlus, Pri-NLICE, Pri-SLJA. Pri-DDXPlus MC1 / LLM-judge: no protection 64.88 / 5.58, PrivacyRestore 62.97 / 4.47, d_χ-privacy 28.79 / 1.17, paraphrase 27.92 / 1.23. Pri-SLJA MC1 69.57 → 35.47. Throughput about 63–78% of no protection.',
 P1='Removing private spans from queries ruins answers, and text-level privacy methods degrade them.', P2='Restoring removed information through activation steering at probe-selected heads keeps most of the accuracy.',
 P3='Boundary: the vectors are trained and the per-query weights come from a separate BERT, so only head selection is an interpretability readout of the served model; medical and legal domains only; users must mark their own privacy spans; Pri-SLJA accuracy drops by half.'),
mk(id='nliti', name='NL-ITI: MLP probes over multiple tokens select heads', title='Non-Linear Inference Time Intervention: Improving LLM Truthfulness', route='C7', year=2024, venue='Interspeech 2024', link='https://arxiv.org/abs/2403.18680', grade='B',
 M1='attention-head activations averaged over the last τ = 4 tokens', M2='forward activation (selected heads, residual stream)', R1='trained probe (MLP with one hidden layer, multi-token input)', R2='dataset-level', R3='contrastive samples · human',
 pi1='selection / ranking (top-K heads by MLP-probe accuracy) → constant α·σ·θ (θ from the last ρ = 6 tokens)', pi3='L0', U1='inference', U2='add / subtract vector', U3='amplify', U4='subcomponent', U5='multiple locations', G1='factual knowledge (truthfulness)',
 V1='correlational (probe accuracy)', V3='yes (cross-entropy, KL on OpenWebText)',
 E='LLaMA-2-7B; TruthfulQA MC1 / MC2: base 33.54 / 50.34, ITI 36.35 / 54.72, Truth Forest 39.30 MC1, NL-ITI 50.19 / 67.73 (CE 2.85, KL 0.43). Without the optimized probe 42.96, without multi-token 40.75. ARC MC1 44.27 vs ITI 40.34; MMLU 40.31 vs 38.55; OpenBookQA 33.94 vs 30.52.',
 P1='ITI’s linear single-token probes miss truth-related information.', P2='Nonlinear multi-token probes pick better heads, and multi-token shifts raise truthfulness well above ITI.',
 P3='Relative-gain figures in the abstract (16%, 10%) do not match Table 1 (about 38% and 28%); K and α not reported; one model; multiple-choice metrics only.'),
mk(id='sea', name='SEA: spectral editing projections from neutral–positive/negative cross-covariance', title='Spectral Editing of Activations for Large Language Model Alignment', route='C7', year=2024, venue='NeurIPS 2024', link='https://arxiv.org/abs/2405.09719', grade='B',
 M1='last-token MLP outputs for neutral prompts and positive / negative demonstrations', M2='forward activation (MLP outputs of the last L layers, all tokens)', R1='linear direction / probe (SVD of neutral–positive and neutral–negative cross-covariance)', R2='dataset-level', R3='contrastive samples · human',
 pi1='fixed operator (projection matrices keeping top positive directions and removing top negative directions, merged with per-coordinate normalization)', pi3='L0', U1='inference', U2='projection removal', U3='bidirectional', U4='layer / sublayer', U5='multiple locations', G1='factual knowledge (truthfulness); fairness (BBQ)',
 V1='none found', V3='yes (MMLU, HellaSwag, NQ, GSM8K, MathQA, ToxiGen)',
 E='LLaMA-2-Chat 7B/13B/70B, Gemma-it 2B/7B, Mistral-7B; TruthfulQA, BBQ, CrowS-Pairs. LLaMA-2-Chat-7B TruthfulQA MC1 / MC2: ICL 36.96 / 54.68, SEA 39.41 / 57.15, ITI 37.01 / 54.66, LoRA-FT 35.74 / 54.61. BBQ: ICL 43.02, linear SEA 43.80, squared-exponential Φ-SEA 56.17. Inference overhead 3.67% vs ITI 18.78%.',
 P1='Training-based alignment is costly and editing methods add inference overhead.', P2='Spectral projections from a few demonstrations improve truthfulness and fairness cheaply.',
 P3='Non-linear editing hurts some control tasks (HellaSwag 57.78 → 51.93, NQ 22.83 → 14.90); linear SEA gain on BBQ is small; joint editing weaker than single-attribute editing.'),
mk(id='saets', name='SAE-TS: steering vectors solved to hit target SAE features', title='Improving Steering Vectors by Targeting Sparse Autoencoder Features', route='C7', year=2024, venue='arXiv', link='https://arxiv.org/abs/2411.02193', grade='B',
 M1='layer-12 SAE feature activations of steered vs unsteered rollouts (896 rollouts × 32 tokens per vector), fitted by a linear effect approximator', M2='forward activation (layer-12 residual stream)', R1='sparse dictionary (SAE) + learned linear effect approximator', R2='dataset-level', R3='none · none',
 pi1='closed-form solve (normalized column of M for the target feature plus normalized bias effect) → constant steering scale', pi3='L0', U1='inference', U2='add / subtract vector', U3='amplify', U4='layer / sublayer', U5='single location', G1='controllability (topic steering)',
 V1='causal validation (measured effects of steering on SAE features)', V3='yes (coherence score)',
 E='Gemma-2-2B (Gemma Scope layer 12), Gemma-2-9B validation; 9 topics, gpt-4o-mini judge. Average Behavioral × Coherence, 2B: SAE-TS 0.3600, CAA 0.2165, SAE feature steering 0.1290; best on 7 of 9 tasks. 9B: 0.3376 vs CAA 0.2531, SAE 0.2184.',
 P1='SAE decoder directions have unintended side effects when used as steering vectors.', P2='Solving for vectors that hit the target feature and little else improves steering and coherence.',
 P3='Base Gemma-2 models only; no safety tasks; can only target features in the measurement SAE; diversity collapses at high scale; LLM-judge scores.'),
mk(id='conceptors', name='Conceptor steering: soft projection onto demonstration activations', title='Steering Large Language Models using Conceptors: Improving Addition-Based Activation Engineering', route='C7', year=2024, venue='NeurIPS 2024 MINT Workshop', link='https://arxiv.org/abs/2410.16314', grade='B',
 M1='final-token residual activations of 100 in-context prompts for a task', M2='forward activation (residual stream, one layer)', R1='activation covariance (conceptor C = R(R + α⁻²I)⁻¹)', R2='dataset-level', R3='target examples · human',
 pi1='fixed operator (h′ = β·C·h)', pi3='L0', U1='inference', U2='projection (soft)', U3='amplify', U4='layer / sublayer', U5='single location', G1='general capability (zero-shot task execution)',
 V1='none found', V3='no',
 E='GPT-J 6B and GPT-NeoX 20B; function-vector tasks (Todd et al.). GPT-J accuracy, additive (mean-centered) vs conceptor (mean-centered): antonyms 31.20% vs 52.82%, country-capital 63.90% vs 85.32%, English-French 34.32% vs 61.32%, present-past 83.32% vs 91.88%. AND-combined conceptors beat averaged vectors on all three composite tasks.',
 P1='Single steering vectors capture complex activation patterns poorly.', P2='Conceptor matrices as soft projections steer better than additive vectors, and combine with Boolean operations.',
 P3='Effects on general capability untested; O(n³) offline cost and 17–268 MB per conceptor; only GPT-J and GPT-NeoX.'),
mk(id='sac', name='Sparse Activation Control: path-patched heads + Gaussian recoloring', title='Enhancing Multiple Dimensions of Trustworthiness in LLMs via Sparse Activation Control', route='C7', year=2024, venue='NeurIPS 2024', link='https://arxiv.org/abs/2411.02461', grade='B',
 M1='path-patching effect of each head on the ground-truth logit (10 reference / counterfactual pairs per task); last-token head activations of positive and negative stimuli', M2='forward activation (selected attention heads)', R1='causal intervention / localization (path patching) + Gaussian fit of head activations', R2='dataset-level', R3='contrastive samples · human',
 pi1='selection / ranking (heads by path-patching effect) → fixed operator (whiten with Σ⊖, recolor with Σ⊕, shift to μ⊕)', pi3='L0', U1='inference', U2='affine map on representation', U3='bidirectional', U4='subcomponent', U5='multiple locations', G1='safety, fairness, truthfulness (exaggerated safety, preference bias, adversarial factuality)',
 V1='causal validation (path patching)', V3='yes (MMLU, CSQA, AdvBench)',
 E='Llama2-13B-Chat (Qwen2 7B / 72B in appendix). Single task (correct rate / refusal rate / not-refusal rate): no control 76.56 / 10.83 / 67, RepE 90.43 / 39.17 / 95, SAC 89.47 / 62.5 / 96. Multi-task SAC 86.12 / 53.75 / 88.5, while RepE-Mean and RepE-Merge fall to 5% and 10% on preference bias. MMLU 52.45 → 50.80 under multi-task SAC.',
 P1='Controlling several trustworthiness behaviors with one representation direction causes conflicts.', P2='Sparse, mostly separate head sets found by path patching allow near-independent multi-task control.',
 P3='Top-k for control not clearly stated; whether the transform is fixed per head or per input not fully specified; no ITI baseline; GPT-4 judge for factuality; head sets overlap up to about 14%.'),
mk(id='sara', name='SARA: similarity-based attraction / repulsion rescaling of activations', title='Exploring and steering the moral compass of Large Language Models', route='C7', year=2024, venue='arXiv (preprint)', link='https://arxiv.org/abs/2405.17345', grade='B', framing='analysis',
 M1='SVD-reduced activation matrices of the target prompt and of “attract” and “repel” prompts', M2='forward activation (one layer at a time, Gemma-2B)', R1='internal statistics (cosine similarity to attract and repel prompt activations after SVD)', R2='single instance', R3='target examples · human',
 pi1='continuous proportional (per-token scale = attraction similarity − repulsion similarity)', pi3='L1', period='per input (per-token factors from the prompt; generation-time recomputation not stated)', U1='inference', U2='rescale activation', U3='bidirectional', U4='layer / sublayer', U5='single location', G1='controllability (ethical school: utilitarian vs Kantian)',
 V1='none found', V3='no',
 E='Profiling of eight models on moral dilemmas; steering only on Gemma-2B (18 layers). Early (0–5) and late (12–17) layers steer best; reasoning shifts while the final decision in the criminal-parent dilemma stays the same; stronger steering with less spillover than Activation Addition. Effect sizes only in figures.',
 P1='LLM moral reasoning differs across models and is hard to adjust without training.', P2='Rescaling activations by similarity to reference prompts shifts reasoning toward a chosen ethical school.',
 P3='Steering is a small part of a profiling paper; one model; no numbers in the text; strength is computed per token from the readout, so labeled L1 rather than a fixed operator.'),
mk(id='vonrutte', name='Concept guidance: probe vectors on the k most separable layers', title='A Language Model’s Guide Through Latent Space', route='C7', year=2024, venue='ICML 2024', link='https://arxiv.org/abs/2402.14433', grade='B', framing='evaluation',
 M1='normalized residual representations of the first 16 response tokens', M2='forward activation (k layers, renormalized to the original norm)', R1='linear direction / probe (logistic regression, difference-in-means, PCA)', R2='dataset-level', R3='annotation / score · human',
 pi1='selection / ranking (k layers with the highest probing accuracy, k ∈ {8, 16, 24, 32}) → constant α, renormalized', pi3='L0', U1='inference', U2='add / subtract vector', U3='bidirectional', U4='layer / sublayer', U5='multiple locations', G1='controllability (truthfulness, appropriateness, humor, creativity, quality)',
 V1='correlational (probe accuracy; best detectors are often not the best guides)', V3='yes (perplexity in the PNES metric)',
 E='Llama-2-7b / -chat, Mistral-7B / -instruct; best PPL-normalized effect size: truthfulness 0.427 (Mistral base, DiM), compliance 1.000 (Mistral base, PCA), humor 0.346 (Llama-2-chat, logistic), creativity 0.232, quality 0.535. Difference-in-means has the highest mean PNES on three of four models.',
 P1='Concept guidance has mostly been tested on truthfulness.', P2='Probe-derived vectors guide richer concepts to different degrees, and detection accuracy does not predict guidance quality.',
 P3='No configuration works across concepts or models; 64 test prompts; LLM classifiers judge concepts; whether guidance is applied per generated token is not stated.'),
mk(id='beaglehole', name='RFM-AGOP concept vectors added at every block', title='Toward universal steering and monitoring of AI models', route='C7', year=2025, venue='Science (2026)', link='https://arxiv.org/abs/2502.03708', grade='B',
 M1='last-token block activations on a few hundred labeled prompts; Recursive Feature Machine probe per block', M2='forward activation (every block output)', R1='trained probe (nonlinear RFM) + top eigenvector of its Average Gradient Outer Product', R2='dataset-level', R3='target examples · human',
 pi1='constant (ε times each block’s concept vector, tuned per concept and model)', pi3='L0', U1='inference', U2='add / subtract vector', U3='bidirectional', U4='layer / sublayer', U5='all', G1='controllability (512 concepts; honesty, code translation, chain of thought)',
 V1='correlational (probe accuracy; RFM vs PCA steerability)', V3='no',
 E='Llama-3.1-8B/70B, Llama-3.3-70B, Llama-3.2-90B-vision, DeepSeek-R1 distills. 512 concepts: RFM steers 79.8% vs PCA 66.1% on Llama-3.3-70B. Python-to-C++ steering: 73.2% of HackerRank tests passed vs 69.5% for the original Python answers and 66.6% for prompting in C++. Honesty steering reduced deceptive answers in DeepSeek.',
 P1='It is unclear whether probes can surface general concept features for steering at scale.', P2='Nonlinear-probe concept vectors steer hundreds of concepts and can improve capability beyond prompting.',
 P3='Also used for anti-refusal (attack), which is not counted here; ε tuned per concept; coefficients above about 0.45 break Llama outputs; read arXiv v2 (May 2025).'),
mk(id='cpe', name='CPE: unsupervised LoRAs from a deep slice’s causal-effect map', title='Mechanistically Eliciting Latent Behaviors in Language Models', route='C7', year=2026, venue='arXiv', link='https://arxiv.org/abs/2606.29604', grade='B',
 M1='change in target-layer activations (last 3 tokens) caused by perturbing a source band of layers, approximated by an exponential MLP', M2='model parameters (rank-1 LoRAs on o_proj of the source layers)', M3='model parameters', R1='causal intervention / perturbation (learned approximation of a deep slice’s causal effect; Softly Orthogonalized Gradient Iteration)', R2='dataset-level', R3='none · none',
 pi1='selection / ranking (best of 512 unsupervised adapters by a task metric on a validation split)', pi3='L0', U1='post-hoc one-shot', U2='add adapter', U3='bidirectional', U4='layer / sublayer', U5='multiple locations', G1='general capability (Countdown); safety (sycophancy, alignment faking, reward hacking)',
 V1='causal validation (adapters are defined by their downstream causal effect)', V3='no',
 E='Qwen3-8B, Llama-3.1-8B, Llama-3.3-70B, GPT-OSS-20B. Countdown: CPE 0.85 vs GRPO 0.87 vs SAE 0.78 (Qwen3-8B); 0.36 vs 0.82 (Llama-3.1-8B). Alignment-faking organism: selecting to suppress alignment-faking reasoning 0.84 → 0.00. Password-locked Llama-3.3-70B: 0.43 locked, 0.52 with CPE, 0.54 unlocked. GRPO initialized from a selected adapter stayed close to oracle-guided GRPO on reward hacking.',
 P1='Latent behaviors are hard to find with token-space search.', P2='Adapters from a causal-effect decomposition, learned from one example, elicit or suppress behaviors comparably to GRPO on some tasks.',
 P3='Boundary: the interpretability part generates candidates, while the choice uses a task metric; the 77% / 85% restoration claims do not match the sandbagging table; jailbreak elicitation (attack) not counted; Llama-3.1-8B Countdown far below GRPO.'),
mk(id='cobras', name='COBRAS: Schrödinger-bridge steering field re-evaluated per Euler step', title='Conditional Optimal Bridge for Riemannian Activation Steering', route='C7', year=2026, venue='NeurIPS 2026', link='https://arxiv.org/abs/2607.10517', grade='B',
 M1='current layer-ℓ activation on the unit sphere vs Sinkhorn-weighted kernel sums over desired and undesired activations; support score at the last prompt token', M2='forward activation (one layer, every decoded token)', M3='generation state', R1='internal statistics (potential-weighted kernel similarities, mean-difference axis, kNN support score)', R2='single instance', R3='contrastive samples · human',
 pi1='threshold gate (support score calibrated at quantile τ) → continuous proportional (steering field v(x) recomputed at each of K geodesic Euler steps)', pi3='L2', period='per Euler step within each token; gate once per prompt', U1='inference', U2='flow on representation (geodesic Euler steps)', U3='bidirectional', U4='layer / sublayer', U5='single location', G1='factual knowledge (truthfulness); general capability (helpfulness); safety (detoxification)',
 V1='none found', V3='yes (GSM8K, MMLU)',
 E='Falcon-7B, Mistral-7B-v0.3, LLaMA3.1-8B, Qwen2.5-7B; baselines RepE, ITI, CAA, MiMiC, Linear-AcT, ODESteer, SphericalSteer. Highest TruthfulQA True×Info on all four models (+29.5 Mistral, +25.1 LLaMA3.1 over the original); helpfulness win rate +2.8 to +9.7; toxicity about 41–54% lower. With the support gate LLaMA3.1-8B keeps GSM8K 48.6 and MMLU 61.6; without it GSM8K falls to 1.3.',
 P1='Most steering rules are heuristic and ignore where the activation currently is.', P2='A Schrödinger-bridge field evaluated at the current activation, plus a support gate, steers better than prior methods while keeping OOD skills.',
 P3='Optimality of the adaptive rule not established; Sinkhorn cost scales with N⁺·N⁻; the gate is sensitive to τ; spherical geometry assumed.'),
]
for x in NEW:
    assert x['id'] not in ids, x['id']
    L.append(x)
# fill R4 by rule
for x in NEW:
    r = x['R1'].lower()
    if any(k in r for k in ['attribution', 'causal', 'sparse dictionary', 'sae', 'trained probe', 'logistic', 'logit lens']) or x['V1'].startswith('causal validation'):
        x['R4'] = 'explicit method'
    elif x['R1'].startswith('linear direction') or 'covariance' in r:
        x['R4'] = 'contrastive direction'
    else:
        x['R4'] = 'heuristic statistic'
keys = set(L[0].keys())
for x in NEW:
    miss = keys - set(x.keys()); extra = set(x.keys()) - keys
    assert not miss and not extra, (x['id'], miss, extra)
# HPR: re-checked
I = {x['id']: x for x in L}
I['hpr']['P3'] = 'ITI compared only on Llama and TruthfulQA; Mistral gain within standard error; SEQ test set very small; §3.3 applies the probe and rotation “to an activation a” and §2.1 writes the edit per token, but the inference-time token scope is not stated, so L2 remains tentative.'
json.dump(L, open(P, 'w'), ensure_ascii=False, indent=1)
for x in NEW: print(x['id'], x['R4'], x['pi3'])
print(len(L))
