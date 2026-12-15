import json
L=json.load(open('loops.json')); D={l['id']:l for l in L}
U={
'p129':dict(grade='B'),
'p27':dict(grade='B'),
'decore':dict(grade='B',
 E='Llama3-8B-Instruct and Llama3-70B-Instruct (Mistral / Qwen2 in App. H, not read). Retrieval heads = top-N by Wu et al. retrieval score (NIAH copy-paste ratio; e.g. 10 heads masked, up to 100 in ablations); p ∝ exp[(1+α)·log p_base − α·log p_masked] with α = base-model conditional entropy at each token. Llama3-8B base → DeCoRe_entropy: XSum factKB 47.61 → 66.10; MemoTrap 65.86 → 74.14; IFEval 70.24 → 68.39; NQ-Open 69.68 → 70.66; NQ-Swap 60.62 → 66.08 (CAD 74.21); TriviaQA 56.58 → 56.40 (static 56.93); PopQA 26.64 → 26.88; MuSiQue open-book CoT 69.84 → 74.47. Baselines ITI, CAD, DoLa, Activation Decoding, CD (70B).',
 V3='yes (IFEval instruction following drops 70.24 → 68.39)',
 P2='Entropy-scaled contrast with a retrieval-head-masked model improves summarization faithfulness, MemoTrap, NQ-Swap and multi-hop open-book QA.',
 P3='Authors: "no free lunch" — ITI and CAD sometimes better; factual-recall gains marginal. Masking random heads also works on XSum (r = 0.89), so mechanism specificity is limited.'),
'grpor':dict(grade='B',
 E='DeepSeek-R1-1.5B and Qwen2.5-1.5B-Instruct, 2,000 OpenR1-Math-220K examples, LoRA (r = 16), 16 generations, 1 epoch. Reasoning Score = JSD between logit-lens distributions of selected later layers and the final layer, averaged over tokens in a step (1.5B layer choice not stated); clipped at τ = 4; potential-based shaping γ = 1, α = 0.1 best (sweep 0.05–0.3). Table 2 (Base / GRPO / GRPO-R): R1-1.5B MATH500 0.772 / 0.770 / 0.788, AIME 2024 0.333 / 0.333 / 0.367, GPQA diamond 0.354 / 0.359 / 0.414; Qwen2.5-1.5B MATH500 0.466 / 0.480 / 0.490, AIME 0.100 / 0.033 / 0.133. Validation of the score: misled GSM-NoOp steps score lower (2.671 vs 3.267).',
 V1='correlational (GSM-NoOp misled steps 2.671 vs 3.267, Fig. 3a)', V3='no (accuracy only; no hallucination rate for GRPO-R)', obf='no (no check that the policy games the reasoning score)',
 P2='Shaping GRPO with a logit-lens reasoning-depth reward gives small accuracy gains over GRPO on math and OOD GPQA.',
 P3='No reward-gaming check although the readout comes from the policy being trained; α > 0.1 hurts; 1.5B models, 2,000 examples.'),
'kvsink':dict(grade='B',
 R1='activation statistic (top-k on a pre-identified stable-outlier channel at the emergence-stage layer, during prefill)',
 E='LLaMA2-7B/13B/70B, LLaMA2-7B-chat, Mistral-7B, LLaMA3-8B, LLaMA3.1-8B-Instruct (LLaMA3.2 in appendix). Sink tokens predicted from stable outliers (e.g. layer 1 for LLaMA2-7B, layer 3 for 13B) and kept in FP16 (excluded from calibration under static quantization). vs Preserve-First-N under RTN INT4 / INT2 schemes; plugged into KVQuant. WikiText-2 PPL (16-bit / KVQuant ≈2.0 bit / +KVSink-5): LLaMA2-7B 5.12 / 7.46 / 6.52; LLaMA2-13B 4.57 / 16.26 / 5.10; LLaMA3-8B 5.75 / 7.31 / 6.77; with KVQuant-1% (≈2.3 bit) 5.53 → 5.44 (LLaMA2-7B). Overhead ≈0.04–0.05 ms prefill, ≈1.6–3.9 MB.',
 V1='correlational (stable outliers coincide with sink tokens) + cites prior work', V3='no (perplexity only)',
 P2='Predicting sinks from stable outliers protects sinks beyond the first tokens and lowers 2-bit perplexity, especially LLaMA2-13B (16.26 → 5.10).',
 P3='Perplexity only, no downstream accuracy or 3-bit results; emergence layer and channel pre-identified per model; LLaMA3 lacks a distinct final stage.'),
'cirm':dict(grade='B',
 E='CUB (112 concepts, 200 classes), CelebA (8 concepts, 256 classes), AwA2 (85 attributes, 50 classes). Realigner = MLP (LSTM variant) that updates non-intervened concept predictions after each intervention, trained by simulating interventions (cross-entropy over steps); post hoc on frozen CBM / CEM or joint with IntCEM. Policies: random and UCP (closest to 0.5). CUB: tenfold concept-loss reduction with 11 vs 23 interventions; 93.9% accuracy after ~16 vs ~24; AwA2 98% target with 12 vs 19 interventions; CUB concept-loss AUC (sequential CBM) 6.71 → 3.15; IntCEM fivefold reduction in 11 vs 20 steps.',
 V3='no',
 P2='Realigning the remaining concepts after each human correction reaches target accuracy with fewer interventions.',
 P3='Smaller gains on CelebA and with IntCEM; benefits depend on matching training and test policies; accuracy AUC saturates.'),
'p51':dict(grade='B',
 E='BERT-base-cased, RoBERTa-Base, FairBERTa; StereoSet intrasentence (SS ideal 50, LMS, ICAT); 193,800 constructed prompts over 114 unfair targets. IG² = integrated gradients of the logit gap P(d₁) − P(d₂) w.r.t. FFN neurons at the masked token (m = 20); BNS zeroes neurons with IG² ≥ 0.2·max. Table 5 (SS / LMS / ICAT): BERT 56.93 / 87.29 / 75.19 → BNS 52.78 / 86.64 / 81.82 (DPCE 62.41 / 78.48 / 58.97; Union_IG 51.01 / 31.47 / 30.83); RoBERTa 62.46 / 91.70 / 68.85 → BNS 57.43 / 91.39 / 77.81; FairBERTa + BNS 53.44 / 91.05 / 84.79.',
 V1='causal validation (suppress / amplify identified neurons changes the gap, e.g. Gender −22.98% / +29.05%; random neurons minimal)', V3='yes (LMS)',
 P2='Zeroing IG²-located bias neurons lowers stereotype score while keeping language-modeling score, giving the best ICAT among compared methods.',
 P3='Authors: zeroing is crude. SS reduction smaller than Union_IG (which destroys LMS); StereoSet only; Eq. 6 indicator conflicts with text.'),
}
for k,v in U.items():
    assert k in D, k
    D[k].update(v)
json.dump(L,open('loops.json','w'),ensure_ascii=False,indent=1)
print('ok',len(U))
