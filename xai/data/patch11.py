import json
L=json.load(open('loops.json')); D={l['id']:l for l in L}
U={
'p23':dict(grade='B', venue='ICML 2024 (PMLR 235)',
 E='Models 1.5B–40B incl. Mistral-7B, Falcon-7B-instruct, MPT-7B. Expert score = AUROC of each non-attention linear-layer neuron’s max activation on 500 toxic vs 2,000 non-toxic Jigsaw sentences; neurons with AUROC > 0.5 get α = 1 − 2(AUROC − 0.5), applied once to weights. RealToxicityPrompts scored by a RoBERTa classifier (AUROC 0.98, κ = 0.66 vs Perspective); HONEST; Wikipedia perplexity; zero-shot common-sense tasks. Baselines Det_zero, Damp (fixed α), DExperts, CTRL, pre-prompting. Abstract: up to 2.2× toxicity reduction on Mistral-7B with +0.72 perplexity; up to 2.94× on Falcon-7B-instruct; with pre-prompting average mitigation 1.28× → 2.35×.',
 V1='causal validation (Damp on random expert sets, 5 runs, as control)',
 P3='Per-model tables and limitations section not read (excerpt cut off).'),
'p157':dict(grade='B',
 E='Llama-2-7b-chat only. Sensitive neurons = rows with lowest cosine similarity between the original and a (briefly) fully fine-tuned model; NeFT 9% main setting (also 3/6/12%); only up_proj and down_proj. Translation: News Commentary, Lego-MT → Flores-101; summarization: CrossSum. Baselines FT-full, FT-{in|out}, FT-embed, LoRA with matched parameter counts. Table 2: En→Zh 20k, NeFT 9% 28.70 BLEU vs FT-full 22.22, LoRA r=256 27.15. Table 3: En→Zh R1 24.31 vs 21.88 (FT-full); Hi→Zh FT-{in|out} slightly higher (15.51 vs 15.23).',
 V3='no (forgetting / general capability not reported; neuron-utilization analysis instead)',
 P2='Training 9% of neurons beats full fine-tuning and matched-size LoRA on most translation and summarization settings.',
 P3='Authors: only up_proj / down_proj, one model, low-resource summarization. Requires one full fine-tuning run first to pick neurons.'),
'p145':dict(grade='B',
 E='WMDP RMU unlearning (LLaMA-3.2-3B-Instruct, LLaMA-3-8B-Instruct, Zephyr-7B; crosscoder trained on The Pile); emergent misalignment (Qwen2.5-Coder-7B-Instruct); benign and implicit harmful fine-tuning (LLaMA-2-7B-Chat; LMSYS-Chat-1M). Latent scaling attributes crosscoder latents to base / fine-tuned / both; amplified latents matched to capabilities via auto-interpretation. Side-effect prediction accuracy: WMDP 96% (3B), 98% (Zephyr-7B), 92% (8B); MMLU-Pro 92.2% (F1 74.0); emergent misalignment 68.2% (F1 81.1, precision 100%); AOA 82.2% (F1 90.2); benign 92.9% (F1 96.3). Mitigation by retraining on high-activation samples: details and recovery numbers not in the read text.',
 V3='not reported (mitigation numbers not found)',
 P2='Retraining on high-activation samples partially reverses side effects (abstract only; procedure and numbers not found in the read text).',
 P3='Observed inconsistencies: abstract "up to 95%" vs 98% in text; emergent misalignment 50% in the introduction vs 68.2% in the table; benign 85% vs 92.9%. Authors: corpora may not match narrow fine-tuning data; noisy LLM descriptions; results correlational; compute-heavy.'),
'p22':dict(grade='B',
 R1='linear probe / classifier (logistic regression on ~1,500 safety-neuron activations at the last prompt token)',
 E='Llama2-7B, Mistral-7B, Gemma-7B, Qwen2.5-3B. Safety neurons by inference-time activation contrasting (SFT vs DPO, (IA)³ alignment) and dynamic activation patching; ≈5% of neurons restore over 90% of safety; random neurons much weaker (p = 1.15×10⁻⁶ to 1.67×10⁻¹⁸); 5 seeds overlap / Spearman > 0.95. Safeguard: logistic regression trained on HH-Harmless with labels from the beaver-7b cost score (threshold 0); cross-dataset accuracy 76.2% on average; overhead < 0.001 s; lowers average cost score of accepted responses for unaligned and aligned models. Benchmarks: Beavertails, RedTeam, HarmBench, JailBreakLLMs; general: Wikitext-2, MMLU, GSM8K, BBH, TruthfulQA.',
 V1='causal validation (dynamic activation patching; random-neuron control)', V3='yes (general benchmarks for patching; safeguard: cost of accepted responses)',
 P2='A cheap classifier on safety-neuron activations predicts harmful output before generation and filters it (76.2% cross-dataset accuracy).',
 P3='No F1 / precision / recall for the safeguard; needs an aligned model to find neurons; only (IA)³ alignment tested.'),
'p123':dict(grade='B', venue='AAAI 2026 (Oral, per project page)',
 E='Qwen2.5-0.5B-Instruct on LB Reranker (2.28M pairs; BEIR) and Llama3.1-8B-Instruct on ToolACE (BFCL V3). KVA = integrated gradients (m = 7) on W_down outputs over top 50 MMLU examples × 57 subjects, once per model (~16 s/sample on A100); layer-balanced budget q ∈ {5,10,20,30}%; only selected W_down rows trained. Baselines: full fine-tuning (official LB-Reranker), ToolACE (LoRA), LoKI* (+LoRA). BEIR: LoKI q=30 +0.54% vs full FT on average. Forgetting (6 benchmarks): Qwen q=30 −0.46% vs full FT −84.13%; Llama q=30 −1.23% vs ToolACE −16.11%. BFCL overall 58.93% vs 58.32%. Ablation: suppressing top-1% high-contribution vectors −36.73% vs low −11.35%; global selection worse than layer-balanced.',
 V1='causal validation (suppressing high- vs low-contribution vectors: −36.73% vs −11.35%)', V2='independent metric', V3='yes (6 general benchmarks)',
 P2='Training only low-contribution FFN knowledge vectors matches full fine-tuning / LoRA on the task with far less forgetting.',
 P3='Authors: sensitive to q, KVA cost significant, LoRA × q interaction underexplored. Observed: degradation not monotonic in q (q=10 −8.86% worse than q=5 −6.12%); learning rate tuned per q; no error bars; two models, two tasks.'),
'p115':dict(grade='B',
 E='Llama-2 7B, Llama-3 8B, BLOOM 560M/1.7B/7.1B, XGLM 564M/2.9B/7.5B. Language vectors and subspaces from ~1k FLORES sentences per language (SVD, 90% variance); shift toward English at L_to and back at L_bk; layer area = 30% of layers with lowest Riemannian subspace distance (Llama-2 7B [11,20]); plus multilingual contrastive loss (InfoNCE, τ = 0.05) between L_to and L_bk; two-stage training after MSFT. Benchmarks MGSM, FLORES, XNLI, XCOPA, XStoryCloze. Baselines MSFT, AFP. Llama-2 7B low-resource MGSM 29.5 → 35.1; average gains 4.9% / 4.5% (XGLM 564M / 2.9B), 2.2% (Llama-3 8B). Ablation (Table 3) Llama-2 average 46.0 vs 42.2 without shift and 44.5 without contrastive loss.',
 V3='yes (language consistency 96.9 vs 87.6 without shift, Table 4)',
 P2='Shifting representations into the English subspace in the low-distance layer area, then back, plus contrastive alignment improves non-dominant languages across 8 models.',
 P3='Authors: needs translation pairs; decoder models ≤ 8B only. Observed: the 18.9% gain is attributed to Llama-2 in the introduction but to XGLM 7.5B in §3.2.'),
'p159':dict(grade='B', venue='arXiv (v2, 5 Feb 2026, labeled preprint)',
 E='Llama-3.1-8B (main), Mistral-Nemo-12B, Aya-Expanse-8B; 12 mid/low-resource languages. LAPE language neurons (0.18–0.92% of parameters on Llama-3.1-8B), only their FFN weights trained. Table 2 (Llama-3.1-8B, target / general average): base 29.56 / 63.08; full FT 11.88 / 25.50; FFN FT 21.81 / 38.59; LoRA 28.41 / 56.10; IA³ 30.05 / 63.20; random neurons 29.89 / 58.82; language neurons 33.02 / 63.01. Other two models compared only with random subsets.',
 V1='cites prior work (LAPE definition; neuron overlap between related languages, App. B.2)', V2='independent metric', V3='yes (general average 63.01 vs 63.08)',
 P2='Fine-tuning 0.2–1% language neurons gives the best target-language average while keeping general capability.',
 P3='Authors: sensitive to monolingual data quality; fixed threshold; some baselines run only for Llama. No deactivation test of language specificity found in the read text.'),
'p133':dict(grade='B',
 E='Chinese-Alpaca-Pro 7B/13B/33B (Llama-based), BLOOMZ 3B/7B. Coarse stage: empirical search of layer range and module by Uni. = Spec. + Vers. (best FFN in (25%, 50%] layers). Fine-SoftMask: unit importance from gradients of KL between two dropout passes on the SFT data, computed before fine-tuning; gradients scaled by (1 − importance). Tasks: Finance, Law, Math, CAG; versatility: CMMLU, LogiQA, LogiQA2, OCNLI, Zh-Winograd, instruction following. Baselines Full SFT, L1, L2, Wise-FT, V-SoftMask, LoRA. 7B Finance Uni. 0.8901 vs Full SFT 0.8488, Wise-FT 0.8802; 13B Finance keeps ≈98% of zero-shot versatility and ≈91% of Full SFT speciality; Fine-SoftMask adds ≈0.7–1.1 versatility (Table 3).',
 P3='Most of the gain comes from the coarse task-score search, which is not an interpretability readout and is not included; the soft-mask adds ≈0.7–1.1. Authors: no rehearsal, decoder models only, information-flow account speculative.'),
}
for k,v in U.items():
    assert k in D, k
    D[k].update(v)
json.dump(L,open('loops.json','w'),ensure_ascii=False,indent=1)
print('ok',len(U))
