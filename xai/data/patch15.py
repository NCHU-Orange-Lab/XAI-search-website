import json
L=json.load(open('loops.json')); D={l['id']:l for l in L}
U={
'p19':dict(
 E='Phi-3 Mini, Gemma 2 2B/9B, Mistral 7B v0.1 (instruction-tuned); IFEval-derived format, length and word constraints. Vector = unit difference of last-token residuals with vs without the instruction; for format, scale set so the projection matches the mean projection on instruction inputs (Eq. 2); one layer chosen by held-out sweep with a GPT-2 perplexity screen; applied only if validation accuracy improves. Format without instruction ≈10% → ≈30% with steering (Fig. 3a); with instruction (baseline 60–90%) steering helps 2 of 4 models. Length: conciseness vector with c = 20 improves compliance at every 1–5 sentence limit (Fig. 5b). Word exclusion: subtracting inclusion vectors works, direct exclusion vectors boost banned words. Two constraints compose (Fig. 7); instruct → base transfer works (Fig. 8).',
 V3='yes (GPT-4o quality drops about as much as adding the instruction text, Fig. 4)',
 P2='Instruction vectors make models follow format, length and word constraints without the instruction and compose across constraints and models.',
 P3='Results mostly in figures; heuristic layer / weight choice; fixed weight through generation; GPT-2 perplexity may miss errors; transfer only within family and size.'),
'p84':dict(
 E='SAE features = top mean absolute difference between verbal and symbolic rewrites of 100 MATH-OAI solutions (GPT-4.1-generated); add λ·α_t·z_t at layer 15 (Llama Scope) or 9 (Gemma Scope), λ ≤ 0.5. SAE-free variant: top eigenvectors of AAᵀ from verbal−symbolic residual differences, layer 15. Benchmarks GSM8K (300), MATH-500 L3–4, MMLU high-school math, MathOAI; GPT-4.1 judge. Table 1 (original → steered): DeepSeek-Llama3-8B GSM8K 82.67 → 85.67, MathOAI 78.60 → 83.40; Llama3.1-8B-it MMLU-high 24.81 → 27.04, MATH-L3&4 21.46 → 21.46; Gemma-2-9b-it MATH-L3&4 51.07 → 50.64. Table 2 SAE-free DeepSeek-Qwen-1.5B GSM8K 70.00 → 74.00; vs BoostStep and MathNeuro on DeepSeek-Llama3-8B higher on all four.',
 V1='correlational / qualitative (subtraction score correlates with gradient-based token importance, App. B/L)', V3='no (reasoning length and attention shift reported; no unrelated tasks)',
 P2='Steering toward verbal-reasoning features raises math accuracy on most model–benchmark pairs; the SAE-free variant matches or beats it.',
 P3='Gains on MATH-L3&4 negligible or negative for instruction-tuned models; single runs without variance; GPT-4.1 for data and judging; math only.'),
'p131':dict(pi3='L0', period='',
 E='Five capabilities (math, reading, commonsense, science, professional), logistic-regression probes per attention head; top heads > 70% accuracy for 7B+ (Fig. 2). MMLU / BBH subtasks manually decomposed into 1–2 capabilities; few-shot dev examples → concatenated top-16 head outputs → cosine match of each candidate (FLAN V2, CoT, Dolly, OASST1), balanced assignment; keep 5%. LLaMA2-7B: MMLU 51.2 vs LESS 50.2, RDS 45.0; BBH 43.0 vs 41.5, 36.7. LLaMA3.1-8B: MMLU 65.9 vs LESS 65.1; BBH 70.2 vs 66.2. Ablations (Table 4): without localization 49.3, without composition 48.9, without similarity 46.9. Gemini 2.5 Pro decomposition: 65.4 MMLU. Qwen2.5-7B only in probing analysis.',
 V3='no',
 P3='Capability decomposition manual in main experiments (LLM alternative tested on MMLU only); ≤ 8B models; gains degrade beyond ~5% selection. π3 corrected to L0: the scores are computed once over the candidate pool before training, like other data-selection loops.'),
'p138':dict(
 E='LLaMA-2 7B/13B. Importance ≈ |gradient × weight| from further pre-training on 100k samples each in 6 languages, summed; Top region ≈1% (Table 1 removes 3% per matrix). Zeroing the Top region raises perplexity above 40,000 across 11 languages (similar for 30 languages, appendix), Bottom / random removal stays near baseline. Freezing Top 5% during further pre-training on 100k Arabic sentences (LLaMA-2-7B, lr 5e-5): Arabic PPL 3.557 vs 3.566 (full FT), English 18.796 vs 20.557, Chinese 90.84 vs 563.423. Monolingual regions: removing the Russian region raises Russian PPL 12.062 → 41.381.',
 V1='causal validation (zeroing Top vs Bottom / random regions)', V3='yes (non-target-language perplexity)',
 P2='Freezing the core linguistic region keeps target-language learning while sharply reducing forgetting of other languages (Chinese PPL 563 → 91).',
 P3='Freezing fraction (5%) differs from the described core size (≈1%). Authors: LLaMA-2 only; freezing unsuited to very large data; linguistic competence, not knowledge.'),
'p201':dict(
 E='mT-small (IWSLT, 76M, 8 languages) and mT-big (EC30, 439M, 30 languages); Flores-200 test. Specialized neurons per translation direction = most frequently active ReLU neurons covering k = 95% of activations (≈5 min); boolean masks on fc1 weights during continued training and at inference; no extra parameters. Baselines: language-pair / family adapters, LaSS, random mask, bilingual models. IWSLT many-to-one +1.7 BLEU, one-to-many +0.3; EC30 +1.3 SacreBLEU (high +1.6, medium +1.3, low +1.2); chrF++ +1.1, COMET +0.9. Mask memory ≈3e-3 GB vs adapters 1.42 GB, LaSS 9.84 GB; extraction 5 min vs 33 h (LaSS).',
 V3='no (zero-shot not evaluated)',
 P2='Masking FFN updates to each direction’s specialized neurons reduces interference and improves transfer without extra parameters.',
 P3='Still trails bilingual models on most high-resource one-to-many directions; MT only; FFN only; relies on ReLU on/off states.'),
'p160':dict(venue='arXiv (repository name suggests ICAI 2025; not confirmed)',
 E='PaliGemma2-3B-Mix, Qwen2-VL-2B-Instruct, SmolVLM-Instruct. HI = dataset-average IoU between binarized head attention (response → image tokens) and Florence-2 + SAM2 key-object masks; layers ranked by HI (heads not significantly different, Kruskal-Wallis). LoRA (r = 8) on q, k, v of top-4 / bottom-4 / random-4 layers (≈0.01–0.018% of parameters) vs full fine-tuning; 3,000 COCO samples (1200 / 300 / 500). Table 4: perplexity on key-object tokens PaliGemma2 9.85 → 8.88 (top-4), Qwen2-VL 13.74 → 12.89, SmolVLM 17.20 → 15.39; closed VQA accuracy PaliGemma2 0.94 → 0.26 (top-4) vs 0.90 (full), SmolVLM 0.91 → 0.81. Bottom-4 / random-4 mostly unchanged.',
 V3='yes (closed-ended VQA accuracy, not in training)',
 P2='Tuning the highest-HI layers moves the key-object metric most with ≈0.01% of parameters (perplexity −6 to −10%).',
 P3='VQA accuracy collapses for PaliGemma2 (0.94 → 0.26), so the change is a shift with forgetting, not a clean improvement; 2–3B models, templates only.'),
'dms':dict(venue='NeurIPS 2025 listing on neurips.cc (Mexico City); track not confirmed; PDF uses the ICML template',
 E='Llama-3 8B and 70B. Probe = logistic regression on activations labelled by output diversity (50 samples, pairwise edit distance; appendix: GSM8K vs TruthfulQA activations); v_g = mean(generalizing) − mean(memorizing) at layer l* (22 for 8B, 55 for 70B) chosen by activation patching; add α·m·v_g/‖v_g‖ (α = 1.4). Baselines greedy, nucleus (p = 0.9), contrastive decoding. Table 1 GSM8K / HellaSwag: 8B greedy 62.1 / 85.3, contrastive 64.5 / 86.1, DMS 68.3 / 87.5; 70B 81.5 / 92.4, 83.1 / 93.0, 86.7 / 94.2. Table 2 TruthfulQA: 8B 55.4 / 57.2 / 61.8; 70B 68.9 / 70.5 / 74.3.',
 V1='none found (diversity-based probe labels not validated; patching only selects the layer)', V3='no',
 P3='No steering baselines (ITI, CAA); probe data overlaps TruthfulQA evaluation; layer chosen on a set mixing evaluation benchmarks; no variance; per-token vs per-prompt granularity of m not stated; undefined λ.'),
'lynx':dict(
 E='DeepSeek-R1-Distill-Qwen-1.5B, QwQ-32B, Llama-3.1-Nemotron-8B. Probe on concatenated hidden states of two middle layers and the final layer at cue tokens ("hmm", "wait", "alternatively"); labels from forced short answers at each cue on MATH (1.5B: 2,800 train / 1,400 calibration); split conformal threshold on 1 − p for confidence c ∈ {0.97 … 0.70}. Table 2 (T = 0) vs DEER and Think-or-Not: DeepSeek-1.5B GSM8K 75.97% → 76.80% with −66.2% tokens (c = 0.80; DEER 69.14% / −59.1%); MATH-500 68.00% → 70.20% / −60.1%; AMC 52.50% → 62.50% / −25.6%; QwQ-32B MATH-500 91.00% → 90.80% / −22.4%; QwQ-32B AIME 2024 70.00% → 46.67% / −40.7% (c = 0.70). MATH-trained probe applied unchanged to GSM8K, AMC, AIME, CommonsenseQA.',
 V3='yes (accuracy alongside token count)',
 P3='Large accuracy loss at low c on hard sets (QwQ-32B AIME 70.00% → 46.67%); Dynasor-CoT, NoWait, FlashThink compared only qualitatively; exact layer indices not given; ReLU vs GELU inconsistency; Nemotron gains partly from baselines hitting the token budget; exchangeability assumption.'),
'p5a':dict(
 E='DeepSeek-R1-Distill-Qwen-7B and -Llama-8B; full-parameter SFT (lr 5e-6, 1 epoch) on WildJailbreak (40k). Misalignment score = refusal-probe plateau score minus final score after the thinking-end template; top-k samples (700 ≈ 1.75%). Table 2 (R1-8B / R1-7B): baseline JBB ASR 32.0 / 31.2%, WildJailbreak 19.0 / 38.0%; full data (40k) 2.5 / 1.0%, 2.0 / 1.0%; rule-based (21k) 1.0 / 2.5%, 5.2 / 2.4%; LLM-as-a-judge (5.6k) 4.0 / 1.5%, 6.5 / 1.8%; Cliff-as-a-judge (700) 5.0 / 3.0%, 6.0 / 6.0%; MMLU-Pro 41.7 / 44.7 (baseline 42.7 / 45.4).',
 V1='correlational (refusal probe validation accuracy > 95%)', V3='yes (MMLU-Pro, ARC-C)',
 P2='700 cliff-selected samples give most of the safety gain of 40k samples, with slightly smaller reasoning loss.',
 P3='ASR remains above full-data training (e.g. WildJailbreak R1-7B 6.0% vs 1.0%); fraction stated as 1.7% (abstract) vs 1.3% (introduction); needs internal access.'),
'p5b':dict(
 R1='linear probe (refusal probe applied to each head’s residual-stream contribution; negative logit = suppression head)',
 E='Refusal probe: logistic regression on last-layer final-token states (AdvBench refusals vs UltraChat), > 95% validation accuracy. Heads with negative probe logit are refusal-suppression heads; outputs scaled by γ (γ = 0 ablates) with renormalization; 1% / 3% of heads for generation, 3% / 10% for refusal score. Text: ablating 10% can more than double the refusal score; ablating 3% brings ASR below 10% (exact values only in Fig. 8). Baseline JBB ASR 32.0% (R1-8B), 31.2% (R1-7B).',
 V1='correlational (refusal probe validation accuracy > 95%)', V3='no (reasoning effects of ablation not measured)',
 P3='Ablating many heads collapses generation; exact before/after values only in a figure; heads only (no MLP); superposition and self-repair noted by authors.'),
'p127':dict(
 E='GPT-2 XL, GPT-J, OPT-1.3B/2.7B, Pythia-6.9B/12B, LLaMA2-7B/13B; World Capital (also Official Language, Country, Continent, document-form World Capital D); NQ open-domain QA (top-5 passages). Path patching with subject-corrupted prompts scores memory and context heads; prune top k% (k from {1,3,5,7,9,15} on 200 dev samples; k = 5 ≈ 60 heads in GPT-2 XL) by zeroing outputs. Average over 8 LMs: memory usage 49.7% → 93.7%, context usage 50.3% → 88.8%. World Capital: GPT-J memory 37.5 → 93.3, context 62.5 → 99.3; LLaMA2-7B memory 46.3 → 98.1, context 53.7 → 97.4. Baselines Prompt, CAD, gradient head selection. NQ recall +6.2% on average (GPT-2 XL 45.6 → 52.2).',
 V3='no (authors: effect on general capability unexplored)',
 P3='Authors: general capabilities may be affected and are not measured; heads may have other roles; simple factual recall only.'),
'p129':dict(
 E='Llama-3.1-8B (heads); entrainment measured on GPT-2 XL, Llama-3.1-8B (-Instruct), Llama-2-7b/13b. Gumbel-sigmoid straight-through masks over 1,024 heads, logit-difference + sparsity (λ = 1.0, τ = 1.0, 500 epochs), 15 LRE relations with Brown-corpus distractors. 2.9–10.7% of heads selected (country–capital 36 heads); turning them off raises the correct-vs-distractor logit gap 7.69 → 13.20; other relations change little, ICL tasks −0.2–3%, 10 MMLU tasks 56.3% → 55.5%.',
 V3='yes (other LRE relations, ICL tasks, 10 MMLU tasks)',
 P3='Authors present the heads as a diagnostic finding, not a mitigation method; relation-specific heads; ablation effects not perfectly stable across runs; LRE only, no standard RAG benchmarks.'),
'p27':dict(
 E='Llama2-7b-chat, Llama-3-8b-instruct, Mistral-7B-Instruct-v0.3 (gpt-4-0613, Claude 3 Sonnet as vanilla baselines); EPASS dataset, GPT-4o judge. Layer with largest gradient change, then neuron with largest activation change; weight update W_new = W_old − η·ΔW, repeated with re-evaluation. Table I (AlpacaEval winrate / baseline ASR / adaptive ASR): Llama2-7b vanilla 5.4% / 67% / 96.92%, DINM 5.3% / 3% / 7%, PKE 5.37% / 2% / 7%; Llama-3-8b vanilla 22.9% / 11.37% / 30.5%, DINM 22.7% / 11.11% / 27.9%, PKE 22.7% / 4.5% / 3%; Mistral vanilla 20.6% / 73.61% / 97.5%, PKE 20.1% / 4.3% / 13%.',
 V3='yes (AlpacaEval winrate, ROUGE-L)',
 P2='Neuron-level edits lower baseline and adaptive ASR at least as much as DINM with small winrate change (Table I).',
 P3='Text figures (Llama-3 97.60% → 8.5%) do not match Table I; the claim of beating closed models is not like-for-like; locating formulas loosely defined; update rule not clearly tied to the loss; capability measured only with AlpacaEval; arXiv only.'),
'p88':dict(grade='B',
 R1='log-probability attribution compared between the original and an intervened / LoRA-tuned model (Comparative Neuron Analysis)',
 E='Llama-7B (similar in GPT-J). CNA scores FFN neurons by log-probability increase of the predicted token and ranks those whose scores drop most between models. Pruning: CNA between original and the layer-9 LoRA model over 1D+, −, ×, ÷; keep top 500 neurons per case, prune all other FFN neurons in layers 17–31 (≈95% removed), then LoRA on layer 9. 2-digit accuracy: original 62.9%, LoRA9 89.3%, CNA-pruned 82.3%, random-pruned 17.1%. Second application: zeroing top 18 gender neurons over 32 professions lowers the bias measure 1.26 → 0.81.',
 V1='causal validation (head intervention and random-pruning control)', V3='no',
 P2='CNA-selected neurons keep most arithmetic accuracy after pruning ≈95% of deep FFN neurons (82.3% vs 17.1% random).',
 P3='Still below the unpruned LoRA model (89.3%); authors note vocabulary projection theory incomplete and results depend on intervention type.'),
}
for k,v in U.items():
    assert k in D, k
    D[k].update(v)
json.dump(L,open('loops.json','w'),ensure_ascii=False,indent=1)
print('ok',len(U))
