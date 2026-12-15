import json
AX="https://arxiv.org/abs/"
L=json.load(open('loops.json',encoding='utf-8'))
NR="not read"
def add(id,name,route,year,venue,link,grade,M1,M2,M3,R1,R2,pi1,pi2,pi3,U1,U2,U6,G1,V1,V3,E,P1,P2,P3,period="",obf=None):
    L.append(dict(id=id,name=name,route=route,year=year,venue=venue,link=link,grade=grade,M1=M1,M2=M2,M3=M3,R1=R1,R2=R2,pi1=pi1,pi2=pi2,pi3=pi3,period=period,U1=U1,U2=U2,U6=U6,G1=G1,V1=V1,V3=V3,E=E,P1=P1,P2=P2,P3=P3,obf=obf))
# ---- C3 ----
add("p23","AurA: AUROC-proportional neuron dampening (Whispering Experts, #23)","C3",2024,"ICML 2024 (venue not checked on the paper's first page)",AX+"2407.12824","C",
 "MLP / neuron activation","forward activation","forward activations","activation statistic (per-neuron AUROC for toxicity)","dataset-level",
 "continuous proportional (dampening factor set once from each neuron's AUROC)","fixed rule","L0","inference","mask / reweight (dampen)","none","safety","correlational / qualitative","yes (perplexity, zero-shot tasks)",
 "1.5B–40B models incl. Falcon-7B-instruct; RealToxicityPrompts, zero-shot commonsense. Up to 2.2× toxicity reduction with +0.72 perplexity; combined with pre-prompting 1.28× → 2.35× (abstract, Fig. 1; table not read).",
 "Zeroing toxic neurons outright does not suppress toxicity well (citing prior work).","AUROC-proportional dampening reduces toxicity without model-specific hyperparameters.","Limitations section not read.")
add("p51","IG² + Bias Neuron Suppression (BNS, #51)","C3",2024,"ICLR 2024",AX+"2406.10130","C",
 "MLP / neuron activation + gradients (integrated gap gradients)","forward activation","forward activations","gradient / perturbation attribution (IG²)","dataset-level",
 "selection / ranking (bias neurons)","fixed rule","L0","inference","overwrite / clamp (suppress)","none","fairness","causal validation (§4.3)","yes (LMS; not fully verified)",
 "BERT-family PLMs (unconfirmed); StereoSet (presumed). Results table seen only as a snippet; columns and table number not verified.",
 "Black-box probing cannot explain where social bias lives.","Training-free suppression of located bias neurons (claim; table not verified).","Not read.")
add("p127","PH3: prune memory / context heads (#127)","C3",2024,"ACL 2024 Findings",AX+"2402.18154","B",
 "attention (head output)","topology (prune heads)","forward activations","causal intervention / localization (path patching)","dataset-level",
 "selection / ranking (memory vs context heads)","fixed rule","L0","post-hoc one-shot","delete (prune heads)","none","controllability (knowledge conflicts)","causal validation","not read",
 "GPT-2 XL, GPT-J, OPT-1.3B/2.7B, Pythia-6.9B/12B, LLaMA2-7B/13B; World Capital, Official Language, Country, Continent. Internal-memory usage 49.7% → 93.7% (+44.0), external-context usage 50.3% → 88.8% (+38.5) (§1; table not read).",
 "Knowledge conflicts arise where later-layer memory heads and context heads integrate information (Figs. 2–3).","Steers the model toward memory or context without updating parameters; transfers across models, relations and formats.","Not read.")
add("p129","Entrainment-head masking (Llama See, Llama Do, #129) — boundary","C3",2025,"ACL 2025",AX+"2505.09338","C",
 "attention (head output) + gradients","topology (head mask)","forward activations","causal intervention / localization (differentiable head mask)","dataset-level",
 "iterative search / optimization (learn a mask over 1,024 heads)","fixed rule","L2","post-hoc one-shot","mask / reweight (zero heads)","none (mask optimized; model parameters unchanged)","shortcut / OOD (contextual entrainment)","causal validation","not read",
 "Llama-3.1-8B; LRE relations; entrainment heads are about 3–10% of heads; results reported on a held-out test set (§4.1). Numeric table not read.",
 "LMs get 'entrained' by irrelevant tokens in context.","Turning off entrainment heads brings outputs close to the no-context case (abstract).","Heads are task-specific. Boundary case: the masking doubles as a causal test.",period="mask optimization steps (500 epochs)")
add("p5b","Refusal Cliff: ablate refusal-suppression heads (#5)","C3",2025,"arXiv",AX+"2510.06036","B",
 "attention (head output)","forward activation","forward activations","causal intervention / localization","dataset-level",
 "selection / ranking (refusal-suppression heads)","fixed rule","L0","inference","mask / reweight (ablate)","none","safety","causal validation","not read",
 "QwQ, Qwen3-Thinking, Skywork-OR1, Phi-4-Reasoning, Hermes4, R1-Distill; JailbreakBench, AdvBench, WildJailbreak. Ablating 3% of heads brings attack success rate below 10% (abstract; table not read).",
 "Refusal cliff: refusal score collapses at the template tokens closing the reasoning (Fig. 4).","Removing refusal-suppression heads restores refusal.","Not read.")
# ---- C5 ----
add("p5a","Refusal Cliff: Cliff-as-a-Judge data selection (#5)","C5",2025,"arXiv",AX+"2510.06036","B",
 "residual stream (hidden states across CoT positions)","training data","training dataset","linear probe (refusal / misalignment score)","single instance → dataset decision",
 "selection / ranking (training samples)","fixed rule","L0","pre-training-data","select data","indirect via data","safety","correlational / qualitative","not read",
 "Same models as above plus safety training data. Abstract: comparable safety gains using 1.7% of the vanilla safety data; §1 also states top 1.3% samples give harmful-query ASR < 5% (both numbers appear in the paper; table not read).",
 "Safety refusal in reasoning models is systematically suppressed at the end of thinking.","Repairs safety with a small selected subset of data.","Not read.")
add("p145","MNEME: retrain on high-activation samples (#145)","C5",2025,"EMNLP 2025",AX+"2507.21084","C",
 "residual stream (layer 14) of base and fine-tuned models","training data","training dataset","sparse dictionary (crosscoder)","cross-model contrast",
 "selection / ranking (high-activation samples)","fixed rule","L0","pre-training-data","augment (retrain on selected data)","indirect via data","privacy / unlearning (side effects)","correlational / qualitative","not read",
 "5 LLMs; WMDP, emergent misalignment, benign fine-tuning; Pile, LMSYS. Side-effect prediction accuracy up to 95% / 85% / 50% (§1); retraining numbers not read.",
 "Side effects of fine-tuning and unlearning are hard to detect.","Retraining on high-activation samples partially reverses side effects (claim; numbers not read).","Prediction for emergent misalignment is only 50% accurate. The prediction-only part is not a loop and is not included.")
# ---- C7 ----
add("p22","Safety-neuron activation detector as safeguard (#22)","C7",2024,"NeurIPS 2025 (arXiv v2 footer)",AX+"2406.14144","C",
 "MLP / neuron activation (safety neurons found by aligned vs unaligned contrast)","decoding (refuse)","generation state","linear probe / classifier on safety-neuron activations (detector type not read)","single instance",
 "threshold gate (refuse when unsafe generation is detected)","learned controller","L1","inference","change selection (refuse)","none","safety","causal validation (dynamic activation patching)","not read",
 "Llama2-7B, Mistral-7B, Gemma-7B, Qwen2.5-3B; red-teaming benchmarks. About 5% of neurons are safety neurons; patching only their activations restores over 90% of safety performance (abstract). Safeguard numbers not read.",
 "Alignment tax arises because the same neurons need different activation patterns.","Safeguard 'significantly improves safety' (claim; table not read).","Ablation-based safety neurons from other work were not effective in their validation.")
# ---- C1 ----
for suf,nm,extra_e,p2 in [("a","SN-Tune: fine-tune only safety neurons","SN-Tune harmful score 65.5 → 2.0 on Llama3, MMLU 65.2 → 67.3 (Table 2); base models 98.8 → 5.3 (Table 3).","Tuning only safety neurons raises safety without hurting capability (Tables 2–3)."),
                          ("b","RSN-Tune: tune safety neurons that do not overlap foundation neurons","RSN-Tune 26.0 vs 41.0 (Table 4).","Keeps safety through later fine-tuning when non-overlapping safety neurons suffice (Table 4).")]:
    add("p25"+suf,nm+" (#25)","C1",2024,"ICLR 2025","https://openreview.net/forum?id=yR47RmND1m","A",
     "attention + MLP / neuron activation (output change when a neuron is zeroed)","parameter gradient (mask)","model parameters","gradient / perturbation attribution (deactivation effect)","dataset-level",
     "selection / ranking (safety neurons)","fixed rule","L0","training","masked gradient update","structural constraint","safety","causal validation (zeroing safety neurons: harmful score 4.2 → 87.2, Table 1)","yes (MMLU, GSM8K)",
     "Llama2-7B-Chat, Llama3-8B-Instruct, Mistral-7B-Instruct-v0.2, Vicuna-13B and base models; harmful corpus, Direct / GCG / AutoDAN / PAIR, MMLU, GSM8K. "+extra_e,
     "Safety sits in about 0.5% of neurons, mostly in attention (Fig. 3).",p2,"When non-overlapping safety neurons are too few, RSN-Tune keeps safety only partly (Table 4).")
add("p106","PLND language-specific neuron fine-tuning (#106)","C1",2024,"NeurIPS 2024",AX+"2402.18815","B",
 "MLP + attention neuron activation (deactivation effect)","parameter gradient (mask)","model parameters","gradient / perturbation attribution (deactivation effect)","dataset-level",
 "selection / ranking (language-specific neurons)","fixed rule","L0","training","masked gradient update","structural constraint","general capability (multilingual)","causal validation (deactivation)","yes (claim: other languages not hurt)",
 "Mistral-7B-v0.1 and others; MGSM, XQuAD, X-CSQA, XLSum. With 400 documents: MGSM +3.4%, XQuAD +4.4%, X-CSQA +4.3%, XLSum +2.3% (Table 6).",
 "How LLMs process multilingual input (MWork hypothesis).","Small data improves a target language by tuning only its neurons (Table 6).","Not read.")
add("p115","ShifCon: shift to dominant-language subspace (#115)","C1",2024,"ACL 2025",AX+"2410.19453","C",
 "residual stream (language subspace)","forward activation + objective (MCL)","forward activations; model parameters","other (subspace distance metric)","dataset-level",
 "selection / ranking (layer region to shift)","fixed rule","L0","training + inference","add / subtract vector (shift projection) + gradient update","direct differentiable (uncertain)","general capability (non-dominant languages)","correlational / qualitative (Fig. 8)","not read",
 "Includes XGLM-564M; multilingual benchmarks (not read). Shifting in the low-subspace-distance region works best (Fig. 8); main numbers not read.",
 "Non-dominant languages underperform.","Claim: shifting representations toward the dominant-language subspace helps.","Not read.")
add("p133","CoFiTune fine-grained soft-masking (#133)","C1",2024,"ACL 2024 Findings",AX+"2404.10306","C",
 "gradients (unit importance, presumed)","parameter gradient (soft mask)","model parameters","gradient / perturbation attribution","dataset-level",
 "continuous proportional (soft mask by unit importance for versatility)","fixed rule","L0","training","soft-masked gradient update","structural constraint","general capability (speciality vs versatility)","cites prior work","yes (versatility)",
 "Includes a 13B model; Chinese catastrophic-forgetting setting. About 14% versatility improvement with marginal speciality loss vs full SFT on a 13B model (abstract; table not read).",
 "SFT causes catastrophic forgetting of versatility.","Balances speciality and versatility (claim with abstract numbers).","Timing of importance computation not read. The coarse tree-search stage uses task scores, not interpretability readouts, and is not included.")
add("p138","Freeze core linguistic region during further pre-training (#138)","C1",2024,"ACL 2024",AX+"2402.14700","B",
 "weights × parameter gradients","parameter gradient (freeze mask)","model parameters","gradient / perturbation attribution (parameter importance)","dataset-level",
 "selection / ranking (core region parameters)","fixed rule","L0","training","gradient update with frozen core","structural constraint","general capability (multilingual, anti-forgetting)","causal validation (zeroing the region)","yes (non-target languages)",
 "LLaMA-2 family; 30 languages. Freezing about 5% core parameters reduces forgetting (§1, Fig. 1; numbers not read).",
 "A core linguistic region and monolingual regions exist.","Mitigates forgetting in further pre-training.","Not read.")
add("p155","LANDeRMT: language-aware neuron fine-tuning (#155)","C1",2024,"ACL 2024",AX+"2409.19523","A",
 "MLP / neuron activation + activation gradients (Taylor expansion awareness)","parameter gradient (mask) + forward activation (routing scale)","model parameters","gradient / perturbation attribution (+ activation statistic for layer choice)","dataset-level",
 "selection / ranking (layers and neurons)","fixed rule","L0","training","masked gradient update","structural constraint","general capability (machine translation)","correlational / qualitative (Table 2 ablation)","no",
 "BLOOM-7b1, Baichuan2-7B; WMT16/14, OPUS-100 (10 directions). en-de 18.85 vs full FT 16.12, Adapter-LoRA 16.31 (Table 1); en-fr 31.91 vs layer-only 27.63 (Table 2).",
 "Catastrophic forgetting and parameter interference in multilingual MT fine-tuning.","Better translation quality than full FT and PEFT (Tables 1–2).","en-zh: variant LANDeRMT-LG 23.52 beats LANDeRMT 22.47 (Table 2); tuning de-en lowers ar-en (Fig. 3). Routing scale is set by precomputed awareness scores (Eq. 6), so not an online loop; whether scores are recomputed online is not stated.")
add("p157","NeFT: neuron-level fine-tuning (#157)","C1",2024,"COLING 2025",AX+"2403.11621","C",
 "weights of pre / post full fine-tuning versions","parameter gradient (mask)","model parameters","other (weight cosine change after a full fine-tuning run)","cross-model contrast",
 "selection / ranking (lowest-similarity k% neurons)","fixed rule","L0","training","masked gradient update","structural constraint","general capability","correlational / qualitative","not read",
 "Abstract only: NeFT exceeded full-parameter fine-tuning and PEFT (tables not read).",
 "Layer-level PEFT is too coarse.","Claim.","Requires one full fine-tuning run first to pick neurons.")
add("p159","Sparse subnetwork enhancement via LAPE neurons (#159)","C1",2025,"AACL 2025 (not verified)",AX+"2510.13580","C",
 "MLP / neuron activation","parameter gradient (mask)","model parameters","activation statistic (LAPE entropy)","dataset-level",
 "selection / ranking (language neurons)","fixed rule","L0","training","masked gradient update","structural constraint","general capability (low-resource languages)","cites prior work","yes (claim)",
 "Llama-3.1-8B, Mistral-Nemo-12B, Aya-Expanse-8B; 12 mid/low-resource languages. Beats full FT, FFN-only FT, LoRA, IA³ and random subsets while updating 0.2–1% of parameters (abstract; tables not read).",
 "Performance gaps across languages.","Sparse subnetwork fine-tuning helps (abstract).","Not read.")
add("p160","Head-Impact layer selection for MLLM PEFT (#160) — boundary","C1",2025,"ICAI 2025",AX+"2511.23375","B",
 "attention pattern (IoU with key-object masks)","parameter gradient (mask)","model parameters","attention-score statistic (Head Impact)","dataset-level",
 "selection / ranking (highest-HI layers)","fixed rule","L0","training","masked gradient update","structural constraint","general capability (captioning)","correlational / qualitative","not read",
 "PaliGemma 2, Qwen2-VL, SmolVLM (2–3B); 3,000 COCO samples (masks from Florence-2 + SAM2). Tuning highest-HI layers gives the largest metric shift with about 0.01% of parameters (abstract; table not read).",
 "Hard to decide which MLLM components to tune.","Claim.","Paper says 'shift'; whether metrics improve needs the table. Boundary case.")
add("p201","Neuron Specialization: masked continued training (#201)","C1",2024,"EMNLP 2024",AX+"2404.11201","B",
 "MLP / neuron activation","parameter gradient (mask) + topology (fc1 mask)","model parameters","activation statistic (activation frequency)","dataset-level",
 "selection / ranking (specialized neurons)","fixed rule","L0","training + inference","masked gradient update + mask","structural constraint","general capability (multilingual MT)","correlational / qualitative","no",
 "mT-small (IWSLT), mT-big (EC30); IWSLT, EC30, Flores-200. Tables not read; IoU analysis in Figs. 1–2.",
 "Multilingual interference.","Reduces interference and increases transfer (abstract).","Not read.")
add("p123","LoKI: train only low-impact knowledge vectors (#123)","C1",2025,"AAAI 2026 (not verified)",AX+"2505.22120","C",
 "MLP / neuron activation + gradients (KVA, integrated gradients on MMLU)","parameter gradient (mask, W_down only)","model parameters","gradient / perturbation attribution (integrated gradients)","dataset-level",
 "selection / ranking (low-impact knowledge vectors)","fixed rule","L0","training","masked gradient update","structural constraint","general capability (anti-forgetting)","not read","not read",
 "Method §3.1 only: KVA uses 50 MMLU examples per subject, IG with m = 7; results not read.","Knowledge implanting damages existing knowledge.","Not read.","Not read.")
# ---- C6 ----
add("p27","PKE: Precision Knowledge Editing (#27)","C6",2024,"arXiv",AX+"2410.03772","C",
 "parameter gradients + MLP / neuron activation","model parameters","model parameters","gradient / perturbation attribution (gradient / activation path tracing)","single instance (uncertain)",
 "selection / ranking (toxic regions)","fixed rule","L1 (uncertain)","post-hoc one-shot","gradient update (localized)","structural constraint","safety","none","claim only",
 "Llama2-7b, Llama-3-8b-instruct (compared with GPT-4-0613, Claude 3 Sonnet). ASR Llama2-7b 67% → 2% (DINM 3%); Llama-3 adaptive attack 67.06% → 4% (DINM 66.5%) (arXiv §V; table not read). The GitHub README lists 97.60% → 8.5%, which does not match the paper.",
 "DINM localizes too coarsely.","ASR reduction (partly unverified).","Numbers inconsistent between paper and README; arXiv only.",period="per edit (uncertain)")
add("p38","Localize-then-delete toxic memories (#38)","C6",2025,"NAACL 2025 Findings","https://aclanthology.org/2025.findings-naacl.129/","C",
 "residual stream / MLP (causal tracing)","model parameters","model parameters","causal intervention / localization (causal tracing)","dataset-level",
 "selection / ranking (early MLP layers)","fixed rule","L0","post-hoc one-shot","closed-form weight edit (MEMIT)","none","safety","causal validation","yes (perplexity)",
 "GPT-2-XL; RealToxicityPrompts. Toxic generation 62.86% → 28.61%, perplexity 78.18 → 106.06 (Anthology abstract; full text could not be retrieved).",
 "Toxic memories concentrate in early MLP layers.","Localization-informed deletion beats random editing on the toxicity–perplexity trade-off.","Perplexity rises substantially.")
add("p47","LSDM: least-squares debiasing of located MLPs (#47)","C6",2024,"ICIC 2024 (not verified)",AX+"2403.14409","B",
 "residual stream / MLP / attention (causal mediation)","model parameters","model parameters","causal intervention / localization (causal mediation)","dataset-level",
 "selection / ranking (bottom MLP modules)","fixed rule","L0","post-hoc one-shot","closed-form weight edit (least squares)","none","fairness","causal validation (Figs. 2–4)","yes (Table 2)",
 "GPT-J-6B, GPT2-XL, Llama-7B/13B, Baichuan-7B, Baichuan2-13B; Professions, WinoGender, WinoBias, 7 commonsense tasks. GPT-J P(gender bias) 23.38 → 7.48, PPL 17.86 → 18.63 (Table 1); LAMBADA 68.60 vs FT 42.85 (Table 2).",
 "Gender bias comes from bottom MLPs at the last occupation token and top attention.","Closed-form edit lowers bias without hurting capability (Tables 1–2).","Table 2 extraction was garbled in part; needs a re-check.")
add("p49a","Anchored Answers: value-vector edit (#49)","C6",2024,"ACL 2025 Findings",AX+"2405.03205","B",
 "logits (logit lens) + weights","model parameters","model parameters","logit lens–style","dataset-level",
 "selection / ranking (anchoring value vectors)","fixed rule","L0","post-hoc one-shot","closed-form weight edit (Eq. 8)","none","shortcut / OOD (positional bias)","correlational / qualitative","yes (IOI, Greater original tasks)",
 "GPT-2 Small/Medium/Large/XL; IOI, LD, Greater, ARC, CSQA. Anchored samples corrected to near 100% (e.g. GPT2-Large IOI 100, ARC 96.7) (Table 5).",
 "GPT-2 prefers option 'A', driven by specific MLP value vectors and heads.","Fixes anchored bias (Table 5).","Original IOI accuracy drops to 78.8–91.1% (§6, App. K).")
add("p49b","Anchored Answers: attention swap (#49)","C6",2024,"ACL 2025 Findings",AX+"2405.03205","B",
 "attention pattern","forward activation","forward activations","logit lens–style","dataset-level",
 "selection / ranking (heads)","fixed rule","L0","inference","overwrite / clamp (swap attention)","none","shortcut / OOD (positional bias)","correlational / qualitative","not read",
 "Works only for GPT2-Medium L18H12 on IOI (92.47) (Table 6). Needs the gold option position at inference.",
 "Same as value-vector edit.","Limited.","Effective in one model / head only (Table 6).")
add("p50","Interpretable neuron editing for gender bias (#50)","C6",2025,"arXiv",AX+"2501.14457","C",
 "logits (logit-based) + MLP / attention neurons (causal-based)","model parameters (edit form not read)","model parameters","logit lens–style + causal intervention","dataset-level",
 "selection / ranking (gender neurons)","fixed rule","L0","post-hoc one-shot","not read","none","fairness","causal validation (causal-based selection)","yes (claim)",
 "5 LLMs; CommonWords (own dataset). Numbers not read.",
 "Editing even two general neurons can wreck overall capability.","Claim: reduces gender bias while preserving capability.","Not read.")
add("p88","CNA-guided arithmetic neuron pruning (#88)","C6",2024,"EMNLP 2024",AX+"2409.14144","C",
 "MLP / neuron activation × weights (original vs LoRA model)","topology (prune neurons)","model parameters","activation×weight importance (comparative neuron analysis)","cross-model contrast",
 "selection / ranking (important neurons)","fixed rule","L0","post-hoc one-shot","delete (prune)","none","efficiency","causal validation (head intervention)","not read",
 "LLaMA-type model (unconfirmed); 2-digit arithmetic. Pruning 95% of deep FFN neurons keeps 82.3% accuracy vs 89.3% for unpruned LoRA model (project page / §6.1; table not read).",
 "Arithmetic ability concentrates in a few heads.","CNA-based pruning beats random pruning.","Still below the unpruned model.")
add("p119","Neuron editing for language confusion (#119)","C6",2025,"EMNLP 2025 Findings",AX+"2505.16538","C",
 "MLP / neuron activation (log-prob attribution; vs multilingual-tuned model)","forward activation / model parameters (unconfirmed)","forward activations","activation×weight importance","cross-model contrast",
 "selection / ranking (neurons)","fixed rule","L0","post-hoc one-shot","overwrite / clamp (uncertain)","none","controllability (output language)","correlational / qualitative","yes (claim)",
 "Llama3-8B vs multilingual-tuned version; Language Confusion Benchmark. Abstract: matches multilingual alignment in confusion reduction for many languages, with cleaner outputs (tables not read).",
 "Confusion comes from transition failures in the last layers (TunedLens).","Claim with abstract support.","Limitations not read.")
add("p122","ACE: attribution-controlled multi-hop editing (#122)","C6",2025,"ICLR 2026 (not verified)",AX+"2510.07896","C",
 "MLP / neuron activation (query and value neurons)","model parameters","model parameters","gradient / perturbation attribution (neuron-level attribution)","single instance (uncertain)",
 "selection / ranking (Q–V pathway neurons)","fixed rule","L1 (uncertain)","post-hoc one-shot","closed-form weight edit (presumed)","none","factual knowledge (multi-hop)","causal validation (ablating 27 neurons)","not read",
 "GPT-J, Qwen3-8B; MQuAKE. +9.44% (GPT-J) / +37.46% (Qwen3-8B) over PMET; skipping query layers −16.51%, value layers −40.45% (§1; table not read).",
 "Existing editing ignores query neurons and deep value layers.","Better multi-hop editing.","Whether attribution is recomputed every edit round: not read.",period="per edit (uncertain)")
add("p134","Consistency-Aware KN modification (Query Localization, #134)","C6",2024,"ICLR 2025",AX+"2405.14117","C",
 "gradients + MLP / neuron activation","model parameters","model parameters","gradient / perturbation attribution","single instance",
 "selection / ranking (query-relevant neurons)","fixed rule","L1","post-hoc one-shot","not read","none","factual knowledge","cites prior work","not read",
 "39 experiment groups (abstract); numbers not read.","The knowledge-localization assumption is too rigid and ignores attention.","Claim: CA-KN improves knowledge modification.","Not read.",period="per fact")
add("p141","LU-LAFNs: edit language-agnostic factual neurons (#141)","C6",2024,"COLING 2025",AX+"2406.16416","B",
 "MLP / neuron activation","add-on module (update cache) + forward activation","add-on memory","activation statistic (activation frequency across languages)","single instance (per edit)",
 "selection / ranking (shared factual neurons)","fixed rule","L1","inference","add / subtract vector (ΔV)","none","factual knowledge (multilingual editing)","correlational / qualitative","yes (locality only)",
 "Llama-3.1-8B, Qwen2-7B, bloomz-7b1; Bi-ZsRE, MzsRE. Llama avg EM 73.92 / 67.29 vs M-MEMIT 58.63 / 57.16 (Table 1); MzsRE 71.00 / 71.83 / 66.85 (Fig. 3).",
 "Editing across languages causes conflicts.","Edits many languages at once with locality 100 (Tables 1–2).","Portability is weak (EM < 6).",period="per edit")
add("p142","Language-independent knowledge neurons for cross-lingual editing (AMIG, #142)","C6",2023,"AAAI 2024",AX+"2308.13198","C",
 "gradients + MLP / neuron activation","model parameters","model parameters","gradient / perturbation attribution (integrated gradients)","single instance",
 "selection / ranking (language-independent neurons)","fixed rule","L1","post-hoc one-shot","not read","none","factual knowledge (cross-lingual)","cites prior work","not read",
 "mBERT / mGPT-type models (unconfirmed); multilingual LAMA-type data. Numbers not read.",
 "Existing knowledge-neuron localization is imprecise.","Claim: helps cross-lingual editing.","The fact-checking use only detects errors and is not included.",period="per fact")
add("p144","QRNCA: boost / suppress query-relevant neurons (#144) — boundary","C6",2024,"AAAI 2025",AX+"2406.10868","C",
 "gradients + MLP / neuron activation","forward activation","forward activations","gradient / perturbation attribution","single instance",
 "selection / ranking (query-relevant neurons)","fixed rule","L1","inference","overwrite / clamp (boost / suppress)","none","factual knowledge","causal validation","not read",
 "≥7B decoder LLMs; own multi-domain / multilingual MCQ. Success rate of flipping wrong to right is above baselines (§6.1, Table 5; numbers not read).",
 "Neuron localization for long-form text.","Editing QR neurons flips predictions.","Neuron-based prediction (Table 6) is prediction only and not included. Boundary case.",period="per query")
json.dump(L,open('loops.json','w',encoding='utf-8'),ensure_ascii=False)
done={10,20,23,43,51,127,129,7,22,25,27,38,47,49,50,88,119,122,123,134,141,142,144,106,115,133,138,155,157,159,160,201,5,145}
P=[p for p in json.load(open('prelim.json',encoding='utf-8')) if p['n'] not in done]
json.dump(P,open('prelim.json','w',encoding='utf-8'),ensure_ascii=False)
print(len(L),len(P),sorted(set(p['route'] for p in P)))
