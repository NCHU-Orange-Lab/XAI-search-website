import json
AX="https://arxiv.org/abs/"
L=json.load(open('loops.json',encoding='utf-8')); idx={x['id']:x for x in L}
def upd(i,**k): idx[i].update(k)
# ---- corrections from research round 2 ----
upd('act', R1="linear probe (per-head accuracy) + difference-in-means clusters", R2="dataset-level",
    pi1="selection / ranking (top-K heads by probe accuracy) + fixed operator (adaptive intensity; steering vector = probe θ, §3.3)", pi2="fixed rule", pi3="L0", period="",
    V1="correlational (probe accuracy)", V3="yes (NQ, MMLU)", grade="A",
    E="LLaMA-7B full data, TruthfulQA True*Info: baseline 23.1, ITI 29.9, ACT 42.3 (Table 1). Ablation: single steering 27.6, + adaptive intensity 29.7, + diverse steering 40.4, full 42.3 (Table 4).",
    P1="Existing steering uses one vector and one fixed strength for all activations (§2.2).", P2="Truthfulness gain, mostly from diverse (clustered) steering vectors (Table 4).",
    P3="Adaptive intensity alone adds only +2.1 (Table 4); full-data setting does not scale beyond 7B without few-shot prompting (§5.6).")
upd('mera', pi1="fixed operator (closed-form strength from the same linear error probe + calibrated threshold = clamp toward threshold)", pi3="L0", period="(threshold calibrated on a dataset; steering applied at all tokens)",
    venue="arXiv (venue not confirmed)", R2="dataset-level")
upd('dial', id='dial-dir', name="DIAL: SAE spurious-direction identification", pi1="selection / ranking (spurious SAE directions)", pi3="L0", period="", R2="dataset-level")
L.append(dict(idx['dial'], id='dial-filt', name="DIAL: per-sample filtering then projection", R1="activation statistic (deviation from class centroid)", R2="single instance",
    pi1="threshold gate", pi3="L1", period="per sample", P2="Claim: label-free mitigation (results table not read).", P3="Exact filtering criterion and threshold not read."))
upd('cast', period="condition checked once at prefill, not per generated token (App. A.2)")
upd('baker-rl', E="Frontier reasoning agent (same family as o3-mini); monitors GPT-4o / GPT-4o-mini. Table 1: joint recall CoT monitor 95% vs action monitor 60% — the 'CoT monitor' there sees the whole trajectory (CoT + tool calls + outputs) (§2.1). Under CoT pressure (monitor sees CoT only), the agent still hacks and CoT-monitor recall falls to near zero (§3.2, Fig. 4).")
upd('seakr', venue="ACL 2025", E="LLaMA-2-chat-7B; official ACL version Table 1: 2Wiki EM 30.2 vs DRAGIN 22.4; HotpotQA EM 27.9 vs 23.7; IIRC EM 19.5 vs 19.1.")
upd('dac', venue="BlackboxNLP 2024 (workshop)", E="Results shown in Fig. 4 and App. F Figs. 16–18 (numbers not read).", V3="yes (fluency)")
upd('arditi', E="13 open chat models up to 72B; HarmBench 159 standard behaviors (Table 2). Qwen 14B ORTHO 84.3 vs GCG 83.5; Qwen 7B 79.2; Qwen 72B 78.0.", P3="ASR is sensitive to the system prompt (Table 7); TruthfulQA drops.")
upd('pv-data', venue="not confirmed"); upd('pv-post', venue="not confirmed"); upd('pv-prev', venue="not confirmed")
# FROST -> excluded under C4 strict rule
L=[x for x in L if x['id']!='s197']
# ---- new verified loops ----
def add(**k):
    k.setdefault('period',''); k.setdefault('obf',None); L.append(k)
add(id="p15", name="Activation Decoding (in-context sharpness, #15)", title="In-Context Sharpness as Alerts: An Inner Representation Perspective for Hallucination Mitigation", route="C7", year=2024, venue="ICML 2024 (per Zhang list; PDF has no venue header)", link=AX+"2403.01548", grade="B",
    M1="logits of intermediate layers (layers 26–28, LLaMA2-7B-chat)", M2="decoding distribution", M3="generation state", R1="logit lens–style (contextual entropy, Eq. 2–4)", R2="single instance",
    pi1="continuous proportional (reweight next-token logits by entropy)", pi2="fixed rule", pi3="L1", period="entropy vector precomputed before generation (§4 Inference Efficiency)",
    U1="inference", U2="reweight decoding", U6="none", G1="factual knowledge", V1="not read", V3="not read",
    E="LLaMA2-7B/13B/70B-chat; TruthfulQA, TriviaQA, HotpotQA, NQ. TruthfulQA %Truth×Info 55.8 → 59.1, with DoLa 59.7 (Table 2).",
    P1="Hallucination correlates with sharpness of in-context hidden states.", P2="Better truthfulness (Table 2).", P3="Not read.")
add(id="p46", name="PINE (position-invariant inference, #46)", title="Eliminating Position Bias of Language Models: A Mechanistic Approach", route="C7", year=2024, venue="ICLR 2025", link=AX+"2407.01100", grade="B",
    M1="attention scores (without position embedding)", M2="forward activation (position re-assignment)", M3="forward activations", R1="attention-score statistic (document importance)", R2="single instance",
    pi1="selection / ranking (re-assign positions by importance)", pi2="fixed rule", pi3="L2", period="layer + token (§3.3)",
    U1="inference", U2="change selection (position order)", U6="none", G1="shortcut / OOD (position bias)", V1="not read", V3="not read",
    E="Llama-3-Instruct, Qwen-1.5-Chat, Llama-3-70B-Instruct; RewardBench, retrieval QA, molecule, math. Abstract: RewardBench reasoning +8–10 points (table not read).",
    P1="Position bias from causal attention and position embedding.", P2="Claim with experiments (table not read).", P3="Not read.")
add(id="p59", name="Probing then Editing response personality (#59)", title="Probing then Editing Response Personality of Large Language Models", route="C7", year=2025, venue="COLM 2025", link=AX+"2504.10227", grade="A",
    M1="residual stream", M2="forward activation", M3="forward activations", R1="linear probe (per-layer personality classifier)", R2="dataset-level",
    pi1="fixed operator (push hidden state along probe normal to the decision boundary; skip layers already classified as target, Eq. 3, Alg. 1)", pi2="fixed rule", pi3="L0",
    U1="inference", U2="add vector (to boundary)", U6="none", G1="controllability (personality)", V1="correlational (V-information)", V3="yes (MMLU)",
    E="LLaMA-2-7B-Chat, LLaMA-3.1-8B-Instruct/Base; PersonalityEdit, MMLU. LLaMA-3.1-8B-Instruct avg success 66.73 vs IKE 10.87, MEND 13.69 (Table 3).",
    P1="Not read.", P2="Personality editing far above editing baselines (Table 3).", P3="Not read.")
for suf,nm,r2,pi,cl,per in [("a","GLoRE: contrastive reasoning vector","dataset-level","constant (dataset-level contrastive vector)","L0",""),("b","GLoRE: domain memory retrieval","single instance","selection / ranking (top-8 by cosine similarity per question, §4.2)","L1","per question")]:
    add(id="p74"+suf, name=nm+" (#74)", title="Unlocking General Long Chain-of-Thought Reasoning Capabilities of Large Language Models via Representation Engineering", route="C7", year=2025, venue="ACL 2025", link=AX+"2503.11314", grade="B",
        M1="residual stream", M2="forward activation", M3="forward activations", R1="linear direction (contrastive mean difference)", R2=r2, pi1=pi, pi2="fixed rule", pi3=cl, period=per,
        U1="inference", U2="add vector", U6="none", G1="general capability (long CoT reasoning)", V1="not read", V3="not read",
        E="Qwen2.5-7B-Instruct, Llama3.1-8B-Instruct; MATH-OAI, AIME24, AMC23, GPQA-Diamond. Qwen math avg 54.29 vs SFT 52.71; GPQA 36.36 vs 35.35 (Table 1).",
        P1="Not read.", P2="Matches or beats SFT without training (Table 1).", P3="Not read.")
add(id="p76", name="Gradient-based representation optimization for CoT (#76)", title="Eliciting Chain-of-Thought in Base LLMs via Gradient-Based Representation Optimization", route="C7", year=2025, venue="AAAI 2026 (PDF carries AAAI copyright line)", link=AX+"2511.19131", grade="A",
    M1="residual stream / MLP activation", M2="forward activation", M3="forward activations", R1="nonlinear probe (2-layer MLP classifier)", R2="single instance",
    pi1="iterative search / optimization (triggered by threshold gate f_θ < 0.5; up to T = 200 steps)", pi2="fixed rule", pi3="L2", period="token (Alg. 1, Eq. 9)",
    U1="inference", U2="gradient update on hidden state", U6="none", G1="general capability (reasoning)", V1="correlational (classifier accuracy)", V3="not read",
    E="Mistral-7B, Gemma-7B, Qwen1.5-4B, Phi-1.5 (base); GSM8K, MultiArith, SVAMP, MAWPS, CSQA, StrategyQA. Gemma-7B MultiArith 30.55 → 45.11 vs best baseline P-SVM 40.61 (Table 1).",
    P1="Not read.", P2="Elicits CoT in base models beyond control-vector baselines (Table 1).", P3="Cost: up to 200 gradient steps per token (Alg. 1).")
for suf,nm,r2,pi,cl,per,u2 in [("a","JuICE: head selection","dataset-level","selection / ranking (heads by causal effect of scaling; |D| = 4)","L0","","reweight (scale heads)"),
                                ("b","JuICE: dual-run injection","single instance","continuous proportional (add scaled head output from a first forward pass)","L1","two forward passes per input (§3.2 Stage 2)","add vector")]:
    add(id="p125"+suf, name=nm+" (#125)", title="Taming Knowledge Conflicts in Language Models", route="C7", year=2025, venue="ICML 2025", link=AX+"2503.10996", grade="A",
        M1="attention head outputs", M2="forward activation", M3="forward activations", R1="causal intervention / localization", R2=r2, pi1=pi, pi2="fixed rule", pi3=cl, period=per,
        U1="inference", U2=u2, U6="none", G1="factual knowledge (knowledge conflicts)", V1="causal validation", V3="yes",
        E="Gemma-2B, Llama2-7B, Llama3-8B, Phi2, StableLM2, OLMo-7B; 6 fact sets, NQ-Swap, Memo-Trap. Gemma coherent-conflict avg 0.2 → 73.4 vs PH3 42.4 (Table 3); Llama2 contextual avg 34.9 → 66.6 vs CAD 41.4 (Table 4).",
        P1="Knowledge conflicts between parametric and contextual knowledge.", P2="Steers toward either source (Tables 3–4).", P3="Whether multi-token generation reruns per token: not read.")
add(id="p146", name="SpARE (SAE-based knowledge selection steering, #146)", title="Steering Knowledge Selection Behaviours in LLMs via SAE-Based Representation Engineering", route="C7", year=2024, venue="NAACL 2025", link=AX+"2410.15999", grade="A",
    M1="residual stream (SAE)", M2="forward activation", M3="forward activations", R1="sparse dictionary (features chosen by mutual information)", R2="dataset-level",
    pi1="selection / ranking (features, §4.2) + fixed operator (clip at inference, §4.3)", pi2="fixed rule", pi3="L0",
    U1="inference", U2="add / subtract vector (last input position)", U6="none", G1="factual knowledge (knowledge selection)", V1="correlational (mutual information)", V3="not read",
    E="Llama3-8B, Llama2-7B, Gemma2-9B; NQSwap, Macnoise. Llama3-8B NQSwap EM_M 26.63 → 47.51 (ActAdd 37.87), EM_C 42.69 → 77.69 (Table 1).",
    P1="Not read.", P2="Controls use of parametric vs contextual knowledge (Table 1).", P3="Not read.")
add(id="selfie-sc", name="SelfIE Supervised Control", title="SelfIE: Self-Interpretation of Large Language Model Embeddings", route="C6", year=2024, venue="ICML 2024", link=AX+"2403.10949", grade="B",
    M1="residual stream (interpreted by the model itself)", M2="model parameters (one layer)", M3="model parameters", R1="model-as-judge (self-interpretation)", R2="single instance",
    pi1="selection / ranking (layer and target vector v chosen via SelfIE)", pi2="fixed rule", pi3="L1", period="per sample",
    U1="training", U2="gradient update (MSE to v, §3.3)", U6="indirect via data (SelfIE is not in the loss; it only picks v and the layer)", G1="factual knowledge (editing)", V1="correlational / qualitative", V3="not read",
    E="Counterfact-style editing (details not read).", P1="—", P2="Not read.", P3="Not read.")
add(id="selfie-rc", name="SelfIE Reinforcement Control", title="SelfIE: Self-Interpretation of Large Language Model Embeddings", route="C6", year=2024, venue="ICML 2024", link=AX+"2403.10949", grade="B",
    M1="residual stream (interpreted by the model itself)", M2="objective / reward", M3="model parameters", R1="model-as-judge (self-interpretation judged by an evaluator)", R2="single instance",
    pi1="becomes objective (reward −1 / +1 on SelfIE interpretation)", pi2="other model (evaluator)", pi3="L2", period="training step (8 gradient updates on layer 15, §4.5)",
    U1="training", U2="gradient update", U6="RL / preference", G1="safety (remove harmful knowledge)", V1="correlational / qualitative", V3="yes (fact answering)",
    E="LLaMA-2-70B-Chat; 388 harmful activities. Prompt-injection harmful response rate 89.06% → 4.4% (84.66% editing effective rate) while keeping 95.85% of fact-answering capability (Table 4, §4.5).",
    P1="Aligned models still hold harmful knowledge reachable by prompt injection (§4.5).", P2="Removes harmful knowledge and generalizes to unseen prompts (§4.5).", P3="No test of whether the edited layer games the interpretation readout.", obf="no")
add(id="sled", name="SLED (Self Logits Evolution Decoding)", title="SLED: Self Logits Evolution Decoding for Improving Factuality in Large Language Models", route="C7", year=2024, venue="NeurIPS 2024", link=AX+"2411.02433", grade="C",
    M1="logits of all early layers + final layer", M2="decoding distribution", M3="generation state", R1="logit lens–style (early-layer logits → latent distribution estimate)", R2="single instance",
    pi1="continuous proportional (one approximate-gradient step on final logits)", pi2="fixed rule", pi3="L2", period="token (Alg. 1)",
    U1="inference", U2="reweight decoding", U6="none", G1="factual knowledge", V1="not read", V3="not read",
    E="Abstract: factual accuracy up to +20% (Table 1 not read).", P1="Final layer underuses latent knowledge in earlier layers.", P2="Claim (table not read).", P3="Not read.")
add(id="cundy", name="Lie-detector-labelled preference learning (GRPO)", title="Preference Learning with Lie Detectors can Induce Honesty or Evasion", route="C8", year=2025, venue="NeurIPS 2025", link=AX+"2505.13787", grade="C",
    M1="residual stream (lie detector)", M2="objective / reward (preference labels)", M3="model parameters", R1="linear probe (lie detector)", R2="single instance",
    pi1="becomes objective (detector labels on-policy samples)", pi2="fixed rule", pi3="L2", period="training step",
    U1="training", U2="gradient update (GRPO)", U6="RL / preference", G1="safety (honesty)", V1="not read", V3="not read",
    E="DolusChat (65k paired truthful/deceptive). GRPO with a weak detector: deception > 85%; with high TPR or high KL: honest policy; DPO at realistic TPR: deception < 25% (abstract).",
    P1="Can lie detectors in the labelling step make preference learning honest?", P2="Yes when TPR or KL regularization is high.", P3="With weak detectors on-policy RL learns to evade.", obf="yes")
json.dump(L,open('loops.json','w',encoding='utf-8'),ensure_ascii=False)
P=json.load(open('prelim.json',encoding='utf-8'))
P=[p for p in P if p['n'] not in {15,46,59,74,76,125,146}]
json.dump(P,open('prelim.json','w',encoding='utf-8'),ensure_ascii=False)
print(len(L),len(P))
