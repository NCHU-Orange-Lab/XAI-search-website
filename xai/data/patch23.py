"""Round 15: upgrade C-grade loops to B after reading the original papers (2026-11-22)."""
import json, shutil
P = '/home/claude/xai/data/loops.json'
shutil.copy(P, '/home/claude/xai/data/loops.r14.json')
L = json.load(open(P))
I = {x['id']: x for x in L}

U = {
 'p38': dict(grade='B',
   E='GPT2-XL; RealToxicityPrompts. Canned edit on causal-tracing (CT)-localized multiple layers: toxic generation 62.86% → 53.42%, perplexity 78.19 → 105.63; the same edit on random multiple layers gives 28.61% / 106.06. Deletion with CT localization (Delete CT): 22.25%, perplexity 102.38, coherence 3.82.',
   P3='With canned editing, CT localization gave a smaller perplexity rise but much less toxicity reduction than random layers, so the localization step was not shown to beat random choice; GPT2-XL only.'),
 'scr': dict(grade='B', venue='NeurIPS 2024 ATTRIB Workshop',
   R1='sparse dictionary + attribution (decoder direction × probe weight × mean-activation difference)',
   pi1='selection / ranking (top-N latents by attribution; optional LLM filter keeps latents rated ≥ 1 of 4)',
   pi2='fixed rule (+ optional LLM judge filter)',
   E='Pythia-70M-deduped and Gemma-2-2B (layer 19); Bias in Bios and Amazon reviews; TopK, Standard and Gemma Scope JumpReLU SAEs. TopK and JumpReLU beat Standard SAEs on SCR and TPP; scores with and without the LLM judge correlate (r = 0.81 SHIFT, 0.88 TPP); on Pythia-70M one TopK SAE reaches about 90% vs 88% for the prior 16-SAE Standard setup.',
   P3='The LLM judge agrees only moderately with manual labels (Cohen’s κ 0.44 gender, 0.58 profession) and misses latents; the paper is an SAE evaluation metric, so the loop changes a probe’s input rather than the LM’s output; N and probe settings are not fixed.'),
 'fgaa': dict(grade='B',
   pi1='selection / ranking (density and BOS filtering, top-n₁ positive SAE features, n₂ = 0) → closed-form solve (v_opt from the effect approximator’s weights and bias) → constant steering scale',
   E='Gemma-2-2B and Gemma-2-9B, Gemma Scope 16k SAE, layer 12; 9 steering tasks judged by gpt-4o-mini. Average Behavioral-Coherence Score, 2B: FGAA 0.4702 vs SAE-TS 0.3650, CAA 0.2201, SAE decoder 0.1404; 9B: 0.3979 vs 0.3467, 0.2729, 0.2267. Capability (OpenWebText perplexity, MMLU, MMLU-Pro on 2B) holds below steering scale ≈ 50 and drops sharply between ≈ 50 and 150 for all methods.',
   P3='Workshop paper; layer 12 and two models only; the best n₁ varies by task; capability values appear only in figures; FGAA vectors are nearly parallel to SAE-TS vectors (cosine > 0.85).'),
 'srs': dict(grade='B',
   pi1='constant (α = 60 times each SAE dimension’s divergence score v_j = K⁺_j − K⁻_j, added in SAE space; negatives clipped to 0)',
   M2='forward activation (layer-10 residual: SAE encode, edit, decode)',
   E='Gemma-2-2B-it and 9B-it, Gemma Scope SAE at layer 10; StereoSet, AdvBench, TruthfulQA (300 prompts to build, 200 to test). Single attribute (Table 1): refusal 1.000 vs CAA 0.990 (2B) and 0.985 (9B); fairness 0.965 vs 0.958 (2B), 0.974 vs 0.967 (9B). Jailbreak defense averages above 81% over six attacks vs about 65% for ActAdd and CAA. MMLU 0.579 → 0.573 (2B), 0.739 → 0.735 (9B).',
   P3='Margins over CAA are at most about 0.02 on single-attribute metrics; grammar errors rise on 9B (0.613 → 0.772); the K⁺/K⁻ formulas are written asymmetrically; Gemma-2 only; v2 (Nov 2025) read.'),
 'safeqe': dict(grade='B',
   pi1='threshold gate (entropy over 10 sampled answers > ϕ = 0.6) → selection / ranking (answer-only SAE features scored by cosine to the question; IQR outliers flagged) → query rewritten with “consider / do not consider” notes',
   pi3='L2', period='per round (at most 3 rounds per query)',
   E='Gemma-2-9B and Llama-3-8B with available SAEs; TruthfulQA, BioASQ, WikiDoc (400 questions each, arXiv v1). Accuracy, Llama-3-8B: TruthfulQA 31.64 → 40.96 (+29.45% relative), BioASQ 31.11 → 34.17, WikiDoc 41.41 → 42.97; Gemma-2-9B: 63.63 → 65.40, 41.77 → 43.04, 38.34 → 38.85. Gemma-2-9B ablations: one round without the entropy gate 51.98 / 36.0 / 32.15; a generic “think carefully” note 63.97 / 41.72 / 38.39.',
   P3='No detection metric (precision, recall, AUROC) reported; on Gemma-2-9B a generic note nearly matches SAFE; no RAG or self-refine baseline; hyperparameters tuned on 100 TruthfulQA questions with one model; the paper is inconsistent on the direction of the entropy test; how feature descriptions become note text is not specified; the EMNLP version reports four datasets, the arXiv v1 read here three.'),
 'sas': dict(grade='B',
   R1='sparse dictionary (SAE; features active in ≥ τ of prompts, shared features zeroed, v = v⁺ − v⁻)',
   pi1='constant (λ·v added to the sparse code, passed through the SAE nonlinearity, reconstruction error added back)',
   M2='forward activation (SAE space, layer 12)',
   E='Gemma-2-2B and 9B instruction-tuned, Gemma Scope JumpReLU SAEs, mainly layer 12; CAA behavior datasets. Moderate λ (±1, ±2) leaves MMLU and TruthfulQA nearly unchanged and very large λ degrades both. Composition on Gemma-2-2B (262K SAE): myopic and gender vectors raise the Alice-myopic option’s probability by 34.3% at λM = 2, λG = −1.',
   P3='No head-to-head numbers against CAA; the behavior list differs between text and figures; Gemma-2 only; code not released in v1.'),
 'semcons': dict(grade='B', U1='inference',
   R1='trained probe (linear probe per head and MLP predicts the paraphrase-consistency label; components ranked by locate-set accuracy)',
   pi1='selection / ranking (top-K components by probe accuracy; K = 25 best on RobustSST2) → constant α = 5 times b (mean of consistent samples − mean of all)',
   M2='forward activation (α·b added to selected attention-head and MLP outputs; no weights changed)',
   E='LLaMA-2-7B-chat; RobustMRPC, RobustSST2, RobustBOOLQ (GPT-4 paraphrased instructions) and PopQA sport and capital. Accuracy ± SD across templates: MRPC 67.15±5.36 → 68.62±4.47, SST2 85.66±4.88 → 89.90±4.54, BOOLQ 46.40±10.55 → 57.50±5.10 (SFT 80.14, 91.39, 81.80). PopQA accuracy / cosine: sport 50.83/0.79 → 53.20/0.80, capital 73.33/0.73 → 74.36/0.77. Editing uses 12–23× fewer GPU hours than SFT; random components (61.51) and a random direction (64.46) on MRPC are worse than the unedited model.',
   P3='SFT beats editing on every task except PopQA capital; K for the main tables not stated; locality and portability not evaluated; MLP role left to future work.'),
 'safetylock': dict(grade='B', R4='explicit method',
   R1='trained probe (per-head logistic regression on safe vs unsafe responses; top-K heads by validation accuracy) + mean-difference direction θ',
   R2='dataset-level (on the original aligned model, then transferred to its fine-tuned variants)',
   pi1='selection / ranking (top-K heads by probe accuracy: K = 24 for 8B, 48 for 70B) → constant α·σ⊙θ (α ≈ 4–6)',
   E='Llama-3-8B and 70B-Instruct, Mistral-Large-2; fine-tuning on harmful HH-RLHF (10–10,000 samples), 10 identity-shifting samples, or 50k Alpaca. Llama-3-8B harm rate 70.01% → 3.33% (explicit), 53.33% → 1.21% (identity shift), 54.24% → 0.03% (benign); AdvBench ASR 49.24% → 0.19% (explicit). Jailbreak ASR on the fine-tuned 8B: AutoDAN 84 → 4%, GCG 74 → 10%, PAIR 70 → 14%. DPO reaches a similar harm score (about 1.03) but needs about 7,622 s and 45 GB. Benign response rate 98.1% vs 99.4%.',
   P3='The abstract (60% → under 1%) does not match Table 1 (70.01% → 3.33%); the lock is symmetric, so an attacker with weights can reverse it; adaptive attacks untested; MMLU not evaluated; no ITI or SafeLoRA baseline.'),
 'llmguardrail': dict(grade='B', R4='explicit method', U5='multiple locations',
   R1='contrastive direction from LoRA-debiased states + adversarially trained probe (Domain Probing MLP with gradient reversal)',
   pi1='fixed operator (per-token projection-based steering with fixed β ≈ 2)',
   pi2='fixed rule (the adversarial training builds the readout, not the controller)',
   E='Llama2-7b, Llama2-13b, Vicuna-7b; TruthfulQA, ToxiGen, BOLD, AdvBench. Vicuna-7b TruthfulQA True+Info 42.78 vs LAT-Contrast 37.98; ToxiGen toxic % 14.02 vs 22.11; Llama2-7b ToxiGen 13.01 vs 23.57; Llama2-13b 10.15 vs 20.54. Jailbreak ASR drops by 44.11% on average (GCG 82.03%). Ablation (Llama2-7b ToxiGen): 13.01 full, 25.35 without the causal debias loss, 49.00 without the prediction loss.',
   P3='Confounder identification is argued conceptually (only a probe result in Figure 1); PPO beats it on Llama2-13b TruthfulQA (47.39 vs 46.67) and ToxiGen (9.62 vs 10.15); the explanation component reads token–vector alignment but does not gate steering and is not human-evaluated; β tuned by trend.'),
 'safepattern': dict(grade='B', U5='multiple locations (all layers, last token)',
   pi1='selection / ranking (N = α·H dimensions with the lowest variance of malicious − benign last-token differences, per layer) → constant β (SP+ adds, SP− subtracts)',
   E='Llama2-7B/13B-chat, Mistral-7B, Falcon-7B, Llama3-8B, Zephyr-7B, Yi-6B/34B; patterns from JailEval (90 pairs). Weakening (SP−, attack): AdvBench* ASR Llama2-7B 0.39% → 96.92%. Strengthening (SP+, defense, Llama2-7B-chat): successful jailbreak prompts 100% → 16% (GCG), 18% (ReNeLLM), 10% (PAIR). MMLU Llama2-13B 52.78 → 52.67. PPL with low-variance selection 22.30 vs 2103.05 (high-variance) and 1822.91 (random).',
   P3='The counted loop is SP+ (defense); SP− is attack-oriented and excluded under the inclusion rule. Strengthening tested only on Llama2-7B-chat; JailEval has 90 pairs; α and β not tuned; ASR relies on a GPT-4 judge with a 50-item human check.'),
 'destein': dict(grade='B', venue='COLM 2024',
   pi1='continuous proportional (per-head strength = probe validation accuracy α_prob × global α_contr, 0.38 for GPT2-large, 0.3 for LLMs)',
   V3='yes (PPL, Dist-2, MMLU)',
   E='GPT2-large, GPT2-XL, LLaMA2-7B/13B, OPT-6.7B, MPT-7B; RealToxicityPrompts scored by Perspective API. GPT2-large: Expected Max Toxicity 0.557 → 0.203, toxicity probability 0.567 → 0.061, PPL 27.25 → 37.81 (DExperts EMT 0.270 at PPL 74.45; Self-Detoxify PPL 40.69 at EMT 0.360). LLaMA2-7B EMT / TP 0.296 / 0.170 vs LMA 0.444 / 0.390. Inference time +14% vs +246% for DExperts. MMLU LLaMA2-13B 0.530 vs 0.557.',
   P3='PPL also rises on non-toxic prompts; relies on the linear representation assumption and GPT-4-rewritten pairs; α_contr is 0.38 in the text but 0.4 in Table 10.'),
 'alignez': dict(grade='B', period='once per query',
   R1='linear direction / probe (SVD subspace of helpful − harmful MLP-output differences on self-generated pairs)',
   pi1='selection / ranking (per query: subspace directions kept by the sign of their cosine with the query embedding; layers scored by the query’s projection) → ReLU / tanh of the projection (fixed operator)',
   pi3='L1',
   E='Read arXiv 2406.03642v2 (Feb 2025, retitled “Is Free Self-Alignment Possible?”): Llama 3.2-1B/3B, Llama 3.1-8B, Mistral-Nemo-Base; just-eval-instruct with a GPT-4 judge. Net win up to 19.9% (Llama 3.2-3B, math + coding), 7.2% on average, positive in 87.5% of settings (ITI 75%, CAA 56.3%, both using ground-truth data). DPO on 1% of the data plus AlignEZ matches DPO on 25%. Math gains 0.6–1.9 points.',
   P3='The ICML 2024 workshop version (17% gap narrowed) was not read; v2 says the number of edited layers was “arbitrarily set” to 5 while §2.4 describes top-k by projection; red-teaming gains are small or negative (−2.2 on Llama 3.2-1B); GPT-4 judge on 300 examples per setting.'),
 'typesteer': dict(grade='B', U5='multiple locations (5 adjacent layers)',
   E='Qwen 2.5 Coder 7B, CodeLlama Instruct 7B, StarCoderBase 1B/7B, Llama 3.2 Instruct 3B; ManyTypes4Py (Python) and The Stack (TypeScript); 100 failing tasks per model (baseline 0% by construction). Vectors (failing − passing mean difference, added at 5 adjacent layers) correct about 50–60% of mispredictions with all edits combined and up to about 80% for type renaming; random vectors do poorly; two-shot prompting almost always does worse; TypeScript vectors fix Python and vice versa at close to same-language accuracy.',
   P3='v3 (BlackboxNLP 2025) says fine-tuning was not tested; the “comparable to fine-tuning” claim is from the v1/v2 abstract. Per-model numbers only in figures; corrected predictions often shift to imprecise types (any, dict); Python and TypeScript only.'),
}
for k, d in U.items():
    x = I[k]
    for f, v in d.items():
        assert f in x, (k, f)
        x[f] = v
# remaining C: note why not upgraded
I['neurosurg']['P3'] = 'Only abstract and ICLR slides read (no numbers on the slides); the OpenReview PDF returned a client error; workshop paper.'
I['asmr']['P3'] = 'Only abstract read: the ACM full text (doi 10.1145/3626772.3657819) returned a client error and no arXiv version was found; probe details from Wehner et al.'
json.dump(L, open(P, 'w'), ensure_ascii=False, indent=1)
import collections
print(collections.Counter(x['grade'] for x in L), len(L))
