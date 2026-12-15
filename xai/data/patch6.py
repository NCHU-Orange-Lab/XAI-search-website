import json
AX="https://arxiv.org/abs/"
L=json.load(open('loops.json',encoding='utf-8'))
def add(id,name,title,route,year,venue,link,grade,M1,M2,M3,R1,R2,pi1,pi2,pi3,period,U1,U2,U6,G1,V1,V3,E,P1,P2,P3,framing="method",obf=None):
    L.append(dict(id=id,name=name,title=title,route=route,year=year,venue=venue,link=link,grade=grade,M1=M1,M2=M2,M3=M3,R1=R1,R2=R2,pi1=pi1,pi2=pi2,pi3=pi3,period=period,U1=U1,U2=U2,U6=U6,G1=G1,V1=V1,V3=V3,E=E,P1=P1,P2=P2,P3=P3,framing=framing,obf=obf))
T42="Analysing Moral Bias in Finetuned LLMs through Mechanistic Interpretability"
E42="Llama-3.1-8B, Mistral-7B-v0.1, gemma-2-9b (pretrained vs finetuned); 80 Knobe scenarios, 283 samples per model; side effects on ARC-Easy, HellaSwag, MMLU, TruthfulQA. Bias gap Llama 1.6 → 0.0, Mistral 1.67 → 0.0, Gemma 3.83 → 0.03 with the best single layer (Table 3); mean benchmark change −0.011 / −0.002 / −0.015 (Table 4)."
add("p42a","Knobe moral bias: choose layer by patching effect (#42)",T42,"C6",2025,"arXiv",AX+"2510.12229","B",
 "residual stream (last token) of finetuned vs pretrained model; per-layer patching effect","forward activation (chosen layer)","forward activations","causal intervention / localization","cross-model contrast",
 "selection / ranking (a central layer with low patching effect)","human","L0","","inference","choose layer (11 / 15 / 19 for Llama / Mistral / Gemma)","none","fairness (moral bias)","causal validation","yes (Table 4)",E42,
 "Finetuning introduces a Knobe-style moral bias concentrated in middle-to-late layers (Figs. 2–3).","Patching one layer removes the Knobe gap in all three models (Table 3).","Some benchmarks drop more (Mistral TruthfulQA 0.5594 → 0.4611, Llama MMLU 0.6809 → 0.6435); needs the pretrained model at inference; no other debiasing baseline.",framing="analysis")
add("p42b","Knobe moral bias: patch pretrained activations into finetuned model (#42)",T42,"C6",2025,"arXiv",AX+"2510.12229","B",
 "residual stream of the pretrained model on the same input","forward activation (finetuned model, chosen layer)","forward activations","causal intervention / localization (activation patching)","single instance",
 "fixed operator (replace with the pretrained model's activation; the value comes from a separate forward pass)","fixed rule","L1","per input (second forward pass)","inference","overwrite / clamp (replace activation)","none","fairness (moral bias)","causal validation","yes (Table 4)",E42,
 "Same.","Same.","Same.",framing="analysis")
T87="How do Large Language Models Learn In-Context? Query and Key Matrices of In-Context Heads are Two Towers for Metric Learning"
E87="Llama-7B, GPT-J; Financial Phrasebank, AGNews, Amazon, ETHOS, SST2 (labels replaced by foo / bar). Majority-label accuracy change reduced 29.1% (Llama) / 14.9% (GPT-J) (Table 7); accuracy std across orders reduced 23.4% / 10.6% (Table 8)."
add("p87a","In-context heads: select foo / bar heads (#87)",T87,"C7",2024,"EMNLP 2024",AX+"2402.02872","B",
 "per-head ablation accuracy drop + log-probability gain","forward activation (selected heads)","forward activations","causal intervention / localization + decomposition attribution","dataset-level",
 "selection / ranking (top heads under both scores)","fixed rule","L0","","inference","select 6 + 6 heads","none","shortcut / OOD (ICL label bias)","causal validation (87.6% → 24.4% when intervened)","no",E87,
 "ICL majority-label and recency biases come from QK similarity and a position term in in-context heads.","Both biases drop (Tables 7–8).","GPT-J worsens on Financial Phrasebank (0.04 → 0.06); overall accuracy after intervention not reported; no external baseline.",framing="analysis")
add("p87b","In-context heads: correct majority-label bias (#87)",T87,"C7",2024,"EMNLP 2024",AX+"2402.02872","B",
 "weighted value-output vectors of in-context heads at label positions","forward activation (final embedding)","forward activations","decomposition attribution","single instance",
 "continuous proportional (add a·α·vo with a = a_c·a_v)","fixed rule","L1","per input","inference","add vector","none","shortcut / OOD (majority-label bias)","causal validation","no",E87,"Same.","Majority-label bias reduced (Table 7).","Same.",framing="analysis")
add("p87c","In-context heads: remove position term (#87)",T87,"C7",2024,"EMNLP 2024",AX+"2402.02872","B",
 "position term in in-context heads","forward activation (head outputs)","forward activations","decomposition attribution","dataset-level",
 "fixed operator (reduce the position term and recompute head outputs)","fixed rule","L0","","inference","mask / reweight","none","shortcut / OOD (recency bias)","causal validation","no",E87,"Same.","Recency bias reduced (Table 8).","Same.",framing="analysis")
T116="Lost in Multilinguality: Dissecting Cross-lingual Factual Inconsistency in Transformer Language Models"
E116="LLaMA2, BLOOM; KLAR multilingual facts. Linear shortcut raises accuracy and cross-lingual consistency (abstract; Table 7 values not checked against the paper)."
add("p116a","Cross-lingual consistency: choose shortcut layer by logit lens (#116)",T116,"C7",2025,"ACL 2025",AX+"2504.04264","B",
 "intermediate hidden states decoded to vocabulary","forward activation (shortcut source layer)","forward activations","logit lens–style","dataset-level",
 "selection / ranking (layer before the language-transition layers)","human","L0","","inference","choose layer","none","factual knowledge (cross-lingual consistency)","correlational / qualitative","not verified",E116,
 "Knowledge sits in a language-independent concept space, but the language transition in the last layers fails.","Accuracy and consistency improve (abstract).","Authors note limits of a linear approximation; two model families only.",framing="analysis")
add("p116b","Cross-lingual consistency: linear shortcut past final layers (#116)",T116,"C7",2025,"ACL 2025",AX+"2504.04264","B",
 "intermediate concept-space representation","forward activation (replace final-layer output)","generation state","logit lens–style","dataset-level (map fitted on correct predictions)",
 "fixed operator (learned linear map applied at inference)","fixed rule","L0","","inference","overwrite (bypass final layers)","none (base model frozen)","factual knowledge (cross-lingual consistency)","correlational / qualitative","not verified",E116,"Same.","Same.","Same.",framing="analysis")
T128="Interpreting Key Mechanisms of Factual Recall in Transformer-Based Language Models"
E128="GPT-2 small (main), GPT-2 medium / large, OPT-1.3B, Llama-2-7B / 7B-chat; country-capital (225 prompts), product-developer. GPT-2 small zero-shot P(correct) 5.53% → 25.93% (Fig. 6); Appendix A.4 gives mask 13.41% → 31.68% and intercept removal 15.51% → 25.93%."
add("p128a","Anti-overconfidence: mask final-layer first-token heads (#128)",T128,"C7",2024,"arXiv",AX+"2403.19521","C",
 "final-layer attention patterns (heads attending to the first token)","forward activation (attention mask)","forward activations","attention-score statistic","dataset-level",
 "fixed operator (restrict those heads to the final position)","human","L0","","inference","mask / reweight","none","factual knowledge (recall confidence)","correlational / qualitative","no",E128,
 "A final-layer anti-overconfidence mechanism lowers correct predictions.","Masking raises the correct-answer probability.","Start values differ between main text and appendix (5.53% vs 15.51%); no calibration or general LM quality check; small factual tasks only.",framing="analysis")
add("p128b","Anti-overconfidence: subtract regression intercept from residual (#128)",T128,"C3",2024,"arXiv",AX+"2403.19521","C",
 "last MLP output regressed on head outputs (intercept ≈ mean unembedding, cos 0.933)","forward activation (residual stream)","forward activations","decomposition attribution","dataset-level",
 "closed-form solve (linear regression) → fixed operator at inference","fixed rule","L0","","inference","add / subtract vector","none","factual knowledge (recall confidence)","correlational / qualitative","no",E128,"Same.","Same.","Same.",framing="analysis")
add("p149","Backward Lens: forward pass shifting edit (#149)","Backward Lens: Projecting Language Model Gradients into the Vocabulary Space","C6",2024,"EMNLP 2024",AX+"2402.12865","C",
 "FF2 input of the last token (forward pass) + target-token embedding (VJP approximation)","model parameters (FF2)","model parameters","logit lens–style (gradient projection to vocabulary)","single instance",
 "closed-form solve (W += η·xᵀ·D[t])","fixed rule","L1","per edit","post-hoc one-shot","closed-form weight edit (rank-1)","none","factual knowledge (editing)","correlational / qualitative","yes (WikiText perplexity, neighborhood)",
 "GPT-2, Llama-2; CounterFact, WikiText; baselines ROME, MEMIT, MEND, one-step SGD / Adam. Comparable to ROME on single-fact editing but behind it (paper text); efficacy / paraphrase / neighborhood numbers come from a secondary summary and are not checked against the table.",
 "Gradients have an 'imprint and shift' structure; the main VJP component is the target-token embedding.","Single-fact editing close to ROME.","Weaker paraphrase generalization; authors say the aim is not a new editing method.",framing="analysis")
add("p139","Sens-Merging: sensitivity-guided merging coefficients (#139)","Sens-Merging: Sensitivity-Guided Parameter Balancing for Merging Large Language Models","C6",2025,"ACL 2025 Findings",AX+"2502.12420","B",
 "parameter gradients × weights on calibration data (per layer); output logits of each model vs expert models on other tasks' data","model parameters (merging coefficients per layer)","model parameters","gradient / perturbation attribution (|θᵀ∇L|) + cross-model logit distance","dataset-level + cross-model contrast",
 "continuous proportional (σ = Softmax(τ·α, T) scales each task vector)","fixed rule","L0","","post-hoc one-shot","closed-form weight edit (weighted task-vector merge)","none","general capability (multi-task merging)","none","no",
 "LLaMA-2 7B / 13B and Mistral 7B (Chat, Math, Code); MMLU, HellaSwag, TruthfulQA, GSM8K, MATH, MBPP, HumanEval. LLaMA-2 7B avg: Task Arithmetic 29.03 → 34.78, TIES 34.73 → 35.13, DARE 34.86 → 35.13 (Table 1); Mistral 7B Task Arithmetic 37.51 → 47.85 (Table 2); LLaMA-2 13B 34.52 → 40.20 (Table 3).",
 "Uniform merging coefficients ignore differences in parameter importance.","Gains when added to existing merging methods (Tables 1–3).","Homogeneous merging only, validated mainly on LoRA models; the text reports +5.58 where Table 1 shows +5.75; the 'alignment score' is a distance, so higher-is-better is unclear.")
add("p140","ACM: activation mutual information sets layer-wise merging coefficients (#140)","Activation-Guided Consensus Merging for Large Language Models","C6",2025,"NeurIPS 2025 (from Zhang list; paper states no venue)",AX+"2505.14009","B",
 "layer activations of pretrained and finetuned models on a calibration corpus (s1K subset)","model parameters (layer-wise merging coefficients)","model parameters","activation statistic (mutual information)","cross-model contrast",
 "continuous proportional (λ = 1 − sigmoid(t·MI))","fixed rule","L0","","post-hoc one-shot","closed-form weight edit (weighted task-vector merge)","none","efficiency (long-to-short reasoning)","none","yes (accuracy alongside length)",
 "Qwen2.5-Math 1.5B / 7B, Qwen2.5 14B / 32B with R1-distilled versions; GSM8K, MATH500, Minerva, OlympiadBench, College Math, AIME 2024; also Llama-2-7b / MAmmoTH / CodeLlama. Qwen-7B: ACM-TIES avg 55.8 (+1.3) with 55.3% shorter responses (Table 1); Qwen-1.5B: 43.3 (+2.3), 73.5% shorter (Table 2); LLaMA gains +0.08 / +0.1 (Table 3).",
 "Merging assumes all layers matter equally.","Shorter reasoning with small accuracy gains (Tables 1–2).","MI estimator not specified; t differs across settings (0.7 vs −1.8); gains marginal on LLaMA and smaller for 14B / 32B; Table 5 delta label conflicts with text.")
add("p35","Mechanistic Data Attribution: augment high-influence data (#35)","Mechanistic Data Attribution: Tracing the Training Origins of Interpretable LLM Units","C5",2026,"arXiv",AX+"2601.21996","C",
 "influence-function gradients linking training samples to interpretable-head emergence","training data","training dataset","training data attribution","dataset-level",
 "selection / ranking (high-influence samples)","fixed rule","L0","(one retraining round)","pre-training-data","augment / delete data","indirect via data","efficiency (circuit convergence)","causal validation (vs random interventions)","not verified",
 "Pythia family and its pretraining data. Removing or augmenting a small set of high-influence samples changes interpretable-head emergence while random interventions do not; the augmentation pipeline speeds up circuit convergence (abstract).",
 "Where interpretable circuits come from in training data is unclear.","Claim at abstract level: faster circuit convergence.","Whether faster convergence improves downstream ability is not quantified in the abstract.",framing="analysis")
json.dump(L,open('loops.json','w',encoding='utf-8'),ensure_ascii=False)
import collections; print(len(L),collections.Counter(x['pi3'] for x in L))
