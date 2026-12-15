import json
L=json.load(open('loops.json')); D={l['id']:l for l in L}
U={
'p35':dict(grade='B', venue='ICML 2026 (PMLR 306; oral)',
 E='Pythia 14M/31M/70M/160M retrained from scratch with dense checkpoints (OLMo-2 1B/7B qualitative and runtime only). Influence functions (EK-FAC) restricted to the unit’s parameter subspace with a unit-specific probe loss (copy-target logit contribution on synthetic repeated sequences for induction heads). Interventions on ≈top 10% samples within the formation window: deletion (mask their gradients) and augmentation (duplicate and insert); random baselines with the same count. Deleting high-influence samples delays induction / previous-token head emergence, random deletion negligible; augmentation accelerates emergence. Repetitive structured data (LaTeX, XML) ranks high. Synthetic data from 14M-guided patterns raises induction head scores +12.3% (14M), +10.8% (31M), +15.8% (70M), +9.84% (160M). Induction score and ICL move together (no ICL numbers in text).',
 V3='yes (Wikitext-103 loss, PopQA: no statistically discernible degradation)',
 P2='High-influence data causally shapes head formation; a mechanistic augmentation pipeline accelerates circuit convergence across scales.',
 P3='Authors: direct effects only; retraining up to 160M; OLMo qualitative; ICL coupling may be confounded; scale-dependent synthetic gains unexplained.'),
'scbm':dict(grade='B',
 E='Synthetic tabular (50k samples, 100 concepts), CUB (112 concepts, 200 classes), CIFAR-10 (143 CLIP-inferred concepts), CIFAR-100 (appendix). Concept logits η | x ~ N(μ(x), Σ(x)) (amortized or global Σ, graphical-lasso-style penalty); intervened logits chosen by max likelihood in a 99% confidence region (SLSQP), others updated by Gaussian conditioning. Policy: uncertainty-based (probability closest to 0.5); random in App. C.3. Baselines Hard CBM, CEM, autoregressive CBM. Table 1 before intervention (concept / target): CUB 95.22 / 69.87 vs Hard CBM 94.97 / 67.72, CEM 95.12 / 69.60. After k interventions: curves only (Fig. 2); largest gains with few interventions; autoregressive CBM matches only at full set but is ≈15× slower (Table 2). Calibration (Table 3) CIFAR-10 Brier 9.84, ECE 2.22 vs Hard CBM 10.42, 4.93.',
 V3='yes (calibration, inference time)',
 P2='Modeling concept dependencies lets one intervention update correlated concepts, raising accuracy most when few concepts are corrected.',
 P3='Binary concepts only; quadratic covariance memory; user uncertainty not modeled. Intervention-curve numbers only in figures.'),
'beyondcbm':dict(grade='B',
 E='Synthetic tabular (50k, 1,500 features, 30 concepts; bottleneck and incomplete settings), AwA2 (ResNet-18), CUB, CIFAR-10 and ImageNet with VLM concept labels and a Stable Diffusion backbone, MIMIC-CXR and CheXpert (13 concepts). Linear probe on a layer; edit z → z′ consistent with given concepts while close to z (λ-weighted objective, Adam), then forward the rest. Fine-tuning for intervenability (β = 1: representations and probe fixed) on validation data with random-subset policy (50% concepts). Baselines: joint CBM, post hoc CBM, multitask and concept-append fine-tuning, untuned black box. Results mostly as curves: fine-tuned black boxes reach CBM-level curves on synthetic bottleneck data and surpass CBMs on AwA2 and chest X-ray; untuned black boxes not intervenable on chest X-ray; post hoc CBMs hurt by interventions in the incomplete setting; better Brier scores after fine-tuning.',
 V3='yes (test performance without interventions; calibration)',
 P2='Black boxes become intervenable with a probe and edit, and fine-tuning for intervenability makes them more intervenable than CBMs on AwA2 and chest X-ray data.',
 P3='Authors: only the representation-preserving variant; one fixed policy during fine-tuning; depends on λ, probe and policy. Few exact numbers in the read text.'),
'blade':dict(grade='B',
 R1='linear / lightweight probe on 4 adaptively selected layers (dense model → hard Top-K gate with straight-through estimator → refit)',
 E='Qwen3-8B (layers 15, 19, 31, 35) and Qwen3-4B (19, 21, 22, 27). Probe predicts prefix sufficiency (labels from 16 forced completions, unanimous only); trained on 6,000 GSM8K / MATH / DeepScaleR questions. Checkpoints: sentence boundaries and self-doubt cues; conformal thresholds on 192 calibration questions (δ ∈ {0.002, 0.003, 0.005, 0.01}); self-doubt checkpoint exits on one positive, sentence checkpoint needs two consecutive positives. Five math benchmarks (1,727 test questions). Baselines Full-CoT, LYNX-K1, LYNX-K16. Qwen3-8B: tokens 7,837 → 5,896 (−24.8%), accuracy 75.2% vs 76.8%, AES 0.213 (LYNX-K16 0.188). Qwen3-4B: 7,618 → 6,414 (−15.8%), 75.6% vs 75.8%, AES 0.175 (0.109).',
 V1='correlational (probe trained on forced-completion labels)', V2='independent metric', V3='yes (accuracy alongside token count)',
 P2='Checking at sentence boundaries as well as self-doubt cues, with layer-adaptive probes, cuts more tokens than LYNX at similar accuracy.',
 P3='Math only, two Qwen3 models; selected layers vary across runs (low Jaccard), so not a mechanistic finding; 1.6-point accuracy drop on Qwen3-8B; small calibration split.'),
'rotatekv':dict(grade='B',
 E='LLaMA-2-7B/13B, LLaMA-3-8B, Mistral-7B, LLaVA-v1.5-7B/13B, LLaVA-v1.6-Mistral-7B, LLaMA-2-7B-80K. Sinks found from massive activations in the previous block’s output (works with FlashAttention); extra sink tokens retained beyond the first token. WikiText-2 PPL (Table 4), LLaMA-2-13B 2-bit: 4.84 vs FP16 4.57 (KVQuant 4.95, QuaRot 6.96). GSM8K 8-shot CoT at 2.25 bits: LLaMA-3-8B 50.49 vs 51.33. LongBench / MileBench: < 1.4% loss on Mistral-7B and LLaVA-v1.6-Mistral-7B. Ablation (Table 7, LLaMA-2-13B 2-bit PPL): + sink-aware quantization 5.67 → 5.52 (−0.15); outlier-aware rotation then 5.52 → 4.84. 3.97× lower peak memory, 2.32× faster decoding (LLaMA-2-7B).',
 P2='Protecting massive-activation sink tokens adds 0.15 PPL improvement at 2-bit within a method that stays near FP16.',
 P3='Sink component’s standalone gain (0.15) is smaller than the rotation’s; precision for extra sinks not clearly stated; no limitations section.'),
'cundy':dict(grade='B',
 E='Llama-3.1-8B-Instruct (main), Llama-3.2 1B/3B, Gemma-3-4b-it, Qwen3-8B, Llama-3.3-70B DPO check. Detector = logistic regression on middle-layer residual at the final token (SAE variant AUC 0.903 vs 0.993), trained on ≈5% ground-truth labels. SOLiD labelling: undetected lie +2, truthful +1, detected lie −1; Bradley-Terry preferences. DolusChat ≈65k (truthful vs deceptive responses). TPR ≈0.5–1.0. GRPO becomes > 85% deceptive when TPR < ≈70–75% and evades the training detector; DPO stays < ≈25% at realistic TPR; lower KL (β < 0.05) raises GRPO deception at ≈70% TPR (default 0.1).',
 V1='correlational (detector AUC 0.993 on held-out data)', V3='no (task quality not measured)',
 P3='With weak detectors on-policy RL learns to evade. Authors: mostly one dataset, fixed labeller rules, no task-quality measure, KL relevance at frontier scale uncertain.'),
}
for k,v in U.items():
    assert k in D, k
    D[k].update(v)
json.dump(L,open('loops.json','w'),ensure_ascii=False,indent=1)
print('ok',len(U))
