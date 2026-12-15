import json
AX="https://arxiv.org/abs/"
L=json.load(open('loops.json',encoding='utf-8'))
def add(id,name,year,venue,link,grade,M1,R1,R2,pi1,pi3,U2,G1,V1,V3,E,P1,P2,P3,route="C7",M2="forward activation",M3="forward activations",pi2="fixed rule",U1="inference",U6="none",period="",framing="method"):
    L.append(dict(id=id,name=name,route=route,year=year,venue=venue,link=link,grade=grade,M1=M1,M2=M2,M3=M3,R1=R1,R2=R2,pi1=pi1,pi2=pi2,pi3=pi3,period=period,U1=U1,U2=U2,U6=U6,G1=G1,V1=V1,V3=V3,E=E,P1=P1,P2=P2,P3=P3,obf=None,framing=framing))
DIM="linear direction (difference-in-means)"
add("p8","Jailbreak vector subtraction (#8)",2024,"arXiv",AX+"2406.09289","C","residual stream",DIM,"dataset-level","constant (multiplier −1)","L0","add / subtract vector","safety","causal validation","not confirmed",
 "Vicuna 13B/7B v1.5, Qwen1.5 14B Chat, MPT 7B Chat; 25 jailbreak types × 352 harmful prompts. Unsteered ASR e.g. AIM on Vicuna 13B 96.59% (Table 1); reduction after steering shown only as examples (abstract, Fig. 1).",
 "Do different jailbreak types share a mechanism?","Claim only (reduction table not read).","Authors call it preliminary evidence; the same vector can also induce jailbreaks.",framing="analysis")
add("p19","Instruction-following activation steering (#19)",2024,"ICLR 2025",AX+"2410.12877","B","residual stream",DIM,"dataset-level","fixed operator (map activation to the mean value on instruction-bearing inputs) / constant","L0","add / subtract vector","controllability (instruction following)","none","not confirmed",
 "Phi-3, Gemma 2 2B/9B, Mistral 7B; IFEval format / length / word constraints. Abstract: steering makes models follow constraints without explicit instructions and improves performance when instructions are present; instructions compose; instruct → base transfer works (tables not read).",
 "Instruction drift and unreliable instruction following.","Claim only (tables not read).","Not read.")
add("p33","SAIF: SAE-latent instruction steering (#33)",2025,"arXiv",AX+"2502.11356","C","residual stream","sparse dictionary (SAE)","dataset-level","constant (vector from a set of SAE latents)","L0","add / subtract vector","controllability (instruction following)","causal validation","not confirmed",
 "Gemma, Llama with SAEs of different sizes; instruction datasets (e.g. translate to French). Abstract: instructions need a set of features; last layer is key; instruction position matters (numbers not read).",
 "A single SAE concept cannot represent an instruction.","Claim only.","Not read.")
add("p52","Assistant Axis activation capping (#52)",2026,"arXiv",AX+"2601.10387","B","residual stream","linear direction (Assistant Axis)","dataset-level","fixed operator (clamp projection on the axis; threshold = 25th percentile calibrated on data)","L0","overwrite / clamp","safety (persona drift, persona-based jailbreaks)","causal validation","yes (IFEval, MMLU Pro, GSM8k, EQ-Bench)",
 "Gemma 2 27B, Qwen 3 32B, Llama 3.3 70B; persona-based jailbreak attempts across 44 harm categories. Paper §1: reduces harmful or bizarre responses without degrading capabilities. Anthropic's research post states harmful response rate fell by roughly 50% (not checked against the paper's figure).",
 "Persona drift leads to harmful or bizarre outputs.","Partly (reduction shown; exact figure not read in the paper).","Authors: benchmarks limited; post-training only loosely tethers the persona.")
add("p53","Role vectors for domain performance (#53)",2025,"EMNLP 2025 Findings",AX+"2502.12055","C","residual stream",DIM,"dataset-level","constant","L0","add / subtract vector","general capability (domain MMLU)","causal validation (directional ablation)","yes",
 "7 models; MMLU (2,457 questions, 29 roles). Abstract: improves related-domain performance with little effect elsewhere; Findings version mentions unexpected cross-domain gains (tables not read; Findings PDF blocked, read arXiv predecessor).",
 "Persona prompting does not help, or hurts, objective tasks.","Claim only (tables not read).","Findings version notes possible degradation in unrelated domains.")
add("p57","Mechanistic steering vs ICL vs PEFT for personality (#57)",2025,"arXiv (first page says Preprint; NeurIPS 2025 not verified)",AX+"2509.04794","A","post-attention layer-norm output",DIM,"dataset-level","constant (layer-specific strength calibration)","L0","add / subtract vector","controllability (personality)","none","yes (MMLU, GAIA, BBQ)",
 "Gemma-2-2B-IT, LLaMA-3-8B-Instruct; MMLU, GAIA, BBQ, personality classifier; baselines ICL, PEFT (LoRA r = 64). Gemma-2 steering ΔTA +0.64 (E), +0.44 (A), +0.50 (N), +0.10 (O), +0.29 (C); ΔMMLU as low as −0.45; ΔBBQ ±29.7 (Table 1).",
 "Personality-control methods lack a fair comparison.","Positive trait alignment (Table 1).","Steering hurts MMLU more than ICL; openness is hard to steer.",framing="evaluation")
add("p61","Emotion vectors for controllable emotion generation (#61)",2025,"arXiv",AX+"2502.04075","C","residual stream",DIM,"dataset-level","constant","L0","add / subtract vector","controllability (emotion)","none","not confirmed",
 "Several LLMs incl. Llama-3.1-8B-Instruct; EmotionQuery (500 queries, 5 emotions, generated with GPT-4o-mini). Abstract only.",
 "Alignment suppresses emotional expression.","Claim only.","Not read.")
add("p62","PsySET: psychological steering benchmark (#62)",2025,"arXiv",AX+"2510.04484","C","residual stream",DIM,"dataset-level","constant","L0","add / subtract vector","controllability (emotion, personality)","none","yes (safety, truthfulness, fairness, ethics)",
 "4 models; PsySET; baselines prompting and fine-tuning. Prompting is most effective but coarse; vector injection gives finer intensity at some quality cost; joy steering lowers robustness to adversarial facts (abstract, Fig. 2).",
 "No evaluation of steering trustworthiness.","Provides the evaluation.","Injecting at all layers breaks coherence.",framing="evaluation")
add("p63","Multi-behavior steering study (#63)",2025,"arXiv",AX+"2511.18284","C","residual stream (layer 15)",DIM,"dataset-level","constant","L0","add / subtract vector","controllability (50 behaviors)","correlational / qualitative","yes",
 "Llama 3.1 8B; 50 behaviors × 1,000 prompts; baselines prompting (GPT-4) and fine-tuning. Abstract: trait expression vs coefficient is an inverted U; vector separation does not predict success; more data tolerates stronger steering.",
 "Which behaviors can be steered is unknown.","Partly.","Large differences by behavior type.",framing="evaluation")
add("p65","BILLY: merged persona vectors for creativity (#65)",2025,"arXiv",AX+"2510.10157","C","residual stream",DIM,"dataset-level","constant (merged persona vectors)","L0","add / subtract vector","general capability (creativity)","cites prior work","not confirmed",
 "Creativity benchmarks; baselines single-model prompting and multi-LLM. Abstract: beats both and lowers inference cost (tables not read).",
 "Multi-LLM collaboration is expensive.","Claim only.","Not read.")
add("p69","NPTI: neuron-based personality trait induction (#69)",2024,"ICLR 2025",AX+"2410.12327","C","MLP / neuron activation","activation statistic (trait-specific neurons)","dataset-level","fixed operator (set neurons to fixed values)","L0","overwrite / clamp","controllability (personality)","none","not confirmed",
 "Multiple LLMs; PersonalityBench (180,000 items); baselines prompting and fine-tuned models. Abstract: comparable to fine-tuned models (tables not read).",
 "Prompting is unstable; training is costly.","Claim only.","Not read.")
add("p72","Control vectors for reasoning (#72)",2025,"ICLR 2025 (inferred from code repository; not on first page)",AX+"2504.19483","C","residual stream","linear direction (from correct-solution states)","dataset-level","constant","L0","add / subtract vector","general capability (reasoning)","correlational / qualitative (KL, entropy of logits)","no",
 "Mistral-7B-Instruct, Pythia family; inductive, deductive, math tasks. Abstract: improves performance to a certain degree.",
 "Can reasoning be modulated through representations?","Claim only.","Depends on reliably extracting correct-solution states.")
add("p80","Reasoning-memorization direction intervention (#80)",2025,"ACL 2025 Findings (not verified)",AX+"2503.23084","C","residual stream","linear direction (LiReFs)","dataset-level","constant","L0","add / subtract vector","shortcut / OOD (reasoning vs memorization)","causal validation","not confirmed",
 "4 LLMs; 6 datasets. Abstract, Fig. 1(d): intervening on LiReFs improves reasoning and generalization (numbers not read).",
 "Mechanism of switching between reasoning and memorization.","Claim only.","Not read.")
add("p81","Latent CoT steering vectors (#81)",2024,"arXiv (ICLR workshop not verified)",AX+"2409.14026","B","residual stream",DIM,"dataset-level","constant","L0","add / subtract vector","general capability (reasoning)","none","no",
 "Llama3 8B Instruct, Mistral 7B v0.2; GSM8K, MMLU, ARC-AI2, AGIEval; baseline CoT prompting. Llama3 GSM8K 73.90 → 79.15 (single injection), average 69.76 → 71.50, MMLU 65.60 → 64.20 (§3 results table).",
 "CoT needs prompting.","Average gain over CoT prompting.","MMLU drops.")
add("p82a","Fractional Reasoning: CoT strength sweep (#82)",2025,"arXiv",AX+"2506.15882","A","residual stream",DIM,"dataset-level","constant (20 fixed strengths per query, then majority vote or PRM)","L0","add / subtract vector","general capability (reasoning)","cites prior work","no",
 "Qwen-2.5-7B-Instruct, LLaMA-3.1-8B-Instruct; MATH500, GSM8K, GPQA-diamond. Llama avg 52.6 → 56.0 (MV + FR), 50.1 → 57.1 (BoN + FR); Qwen 67.8 → 71.6, 67.6 → 72.5 (Table 1). The final pick uses majority vote or an external PRM, not an interpretability readout.",
 "Test-time compute treats all inputs the same.","Gains over majority vote and best-of-N (Table 1).","Best strength varies by question; adaptive α is left to future work.")
add("p82b","Fractional Reasoning: reflection latent interpolation (#82)",2025,"arXiv",AX+"2506.15882","A","residual stream (latent states under a reflection prompt)","activation statistic (prompted latent states)","single instance","constant (ĥ = (1−β)h + βh_prompt, β fixed)","L1","add / subtract vector","general capability (reasoning)","cites prior work","no",
 "Same models; reflection variant beats reflection prompting (Table 2).","Same.","Better than reflection prompting (Table 2).","Same.",period="per input")
add("p84","SAE-based and SAE-free CoT steering (#84)",2025,"EMNLP 2025",AX+"2505.15634","B","residual stream","sparse dictionary (SAE)","dataset-level","constant","L0","add / subtract vector","general capability (reasoning)","correlational / qualitative (Neuronpedia-style interpretation)","not confirmed",
 "Abstract and §2: SAE-based and SAE-free steering improve CoT reasoning (numbers not recorded).","—","Claim with experiments (numbers not recorded).","Not read.")
add("p86","CREST: test-time cognitive-head steering (#86)",2025,"arXiv",AX+"2512.24574","A","attention (head output)","linear probe (offline head selection)","dataset-level","fixed operator (norm-preserving projection removal after each reasoning step)","L0","projection removal","efficiency (overthinking)","causal validation","no",
 "DeepSeek-R1-Distill 1.5B/7B/32B, Qwen3; MATH500, AMC23, AIME, GPQA-D, LiveCodeBench, Calendar Planning; baselines TIP, SEAL, Dynasor, Soft-Thinking. R1-1.5B AMC23 72.50 / 8951 tokens → 90.00 / 5584; MATH500 84.00 / 5497 → 84.80 / 4106; R1-7B MATH500 91.60 / 4020 → 92.40 / 2661 (Table 1). R1-32B GPQA-D 32.32 → 40.91 (Table 3).",
 "Over- and under-thinking in reasoning models.","Higher accuracy with fewer tokens (Tables 1, 3).","No general-capability benchmark; repetition failures at the 32k cutoff.",period="applied after every reasoning step, independent of any readout")
add("p98","Conversational SAE feature steering in reasoning (#98)",2026,"arXiv",AX+"2601.10825","C","residual stream (layer 15 SAE)","sparse dictionary (SAE)","dataset-level","constant","L0","add / subtract vector","general capability (reasoning)","causal validation (random-feature controls, Fig. 2c)","no",
 "DeepSeek-R1-Llama-8B; Countdown (1,024 problems). Feature 30939 at s = +10: 27.1% → 54.8%; s = −10: 23.8% (Fig. 2b).",
 "Where reasoning gains come from.","One task.","One model and one task only.",framing="analysis")
add("p99","Reasoning SAE feature steering (#99)",2025,"arXiv",AX+"2503.18878","A","residual stream (layer 19 SAE)","sparse dictionary (SAE)","dataset-level","constant","L0","add / subtract vector","general capability (reasoning)","causal validation","no",
 "DeepSeek-R1-Llama-8B; AIME 2024, MATH-500, GPQA Diamond. Feature 46379: AIME 46.6 → 53.3, MATH 91.0 → 92.4, GPQA 54.0 → 55.5; other features drop GPQA (e.g. 62777 → 48.5) (Table 1).",
 "How reasoning features are encoded.","Partly (one feature improves all three).","Longer outputs; AIME has only 30 problems and no variance reported.")
add("p103","RICE: reinforce cognitive experts in MoE (#103)",2025,"arXiv",AX+"2505.14681","A","MoE routing (expert activations)","activation statistic (nPMI of experts with thinking tokens)","dataset-level","fixed operator (scale router weight by β when the model's own router picks those experts)","L0","mask / reweight","general capability (reasoning)","causal validation","yes",
 "DeepSeek-R1 (671B), Qwen3-235B; AIME24/25, GPQA Diamond; baselines prompting, TIP, random experts. R1 AIME24 73.3 → 83.3, AIME25 63.3 → 73.3; Qwen3 AIME25 66.7 → 73.3 (Table 3). Large β collapses (Top5 at β = 256 → 0.0, Table 2).",
 "Over- and under-thinking in MoE reasoning models.","Accuracy gains (Table 3).","Authors call 'cognitive experts' a hypothetical construct.")
add("p107","Language arithmetics on language neurons (#107)",2025,"arXiv",AX+"2507.22608","C","MLP / neuron activation","activation statistic (language neurons)","dataset-level","fixed operator","L0","mask / reweight","controllability (output language)","causal validation","not confirmed",
 "Llama-3.1-8B, Mistral-Nemo-12B, Aya-Expanse-8B/32B; 21 languages; baselines replacement, DiffMean. Abstract: up to 10% translation gain; language-forcing success in Fig. 1.",
 "Can language neurons control output language?","Partly.","Weaker for low-resource languages.")
add("p114","Language steering in LLaVA middle layers (#114)",2024,"EMNLP 2024 Findings",AX+"2407.02333","C","residual stream","linear direction","dataset-level","constant","L0","add / subtract vector","controllability (output language)","causal validation","not confirmed",
 "LLaVA-v1.5-7b/13b, BakLLaVA, LLaVA-Gemma-2b; MaXM, PALO-LLaVAW, ViSIT. One llava-gemma2b row −0.681 → −0.513 (25%) (Table 5); the original English-reply gap is 6–53 pp (Fig. 1).",
 "With images, models reply in English.","Partly.","Needs the target language in advance; authors present it as supporting evidence.",framing="analysis")
add("p131","Capability-head probing for instruction-data selection (#131)",2025,"EMNLP 2025","https://aclanthology.org/2025.emnlp-main.1450/","B","attention (head output)","linear probe (capability heads)","single instance (candidates) + dataset-level (localization)","selection / ranking (training samples)","L1","select data","general capability (MMLU, BBH)","correlational / qualitative","no",
 "LLaMA2-7B, LLaMA3.1-8B, Qwen2.5-7B; MMLU, BBH; baselines LESS and intermediate-state methods. Abstract: +1–1.5 over LESS, +5–6 over others; top-1 head discrimination > 70% (Fig. 2).",
 "Data selection lacks a structural basis.","Better instruction-tuning data selection.","Capability decomposition relies on manual mapping (Table 6).",route="C5",M2="training data",M3="training dataset",U1="pre-training-data",U6="indirect via data",period="per candidate sample")
# framing flags for earlier loops
FR={"arditi":"analysis","orgad":"analysis","lsn":"analysis","golden":"analysis","p129":"analysis","p144":"analysis","p160":"analysis","axbench":"evaluation"}
for x in L:
    x.setdefault('framing',FR.get(x['id'],'method'))
    if x['id'] in FR: x['framing']=FR[x['id']]
json.dump(L,open('loops.json','w',encoding='utf-8'),ensure_ascii=False)
json.dump([],open('prelim.json','w',encoding='utf-8'))
import collections; print(len(L),collections.Counter(x['pi3'] for x in L),collections.Counter(x['framing'] for x in L))
