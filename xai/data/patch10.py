import json
L=json.load(open('loops.json')); D={l['id']:l for l in L}
U={
'dac':dict(grade='B',
 R1='distribution comparison (KL between steered α=2 and unsteered next-token distributions over the union of top-p tokens)',
 E='Mistral 7B Instruct v0.2 only. Properties: language (Italian, French, Spanish, Chinese), safety (Unsafe/Safe), formality; multi-property pairs Unsafe or Informal with a language. Data: Alpaca 500 QA pairs (NLLB-translated), BeaverTails 500, GYAFC/XFORMAL. α_i = min(KL, 2), recomputed every generation step. Baselines: noICL, ICL, Start, Fixed, Dim injection. Metrics: langdetect, LlamaGuard 2 8B, XLM-R formality classifier; fluency ΔPPL vs ICL. Results mostly in figures: Fig. 4 caption says Dyn gives the best overall fluency with high steering performance; per-step example perplexity Start 26.75, Fixed 2.57, Dim 2.33 at α = 1 (no Dyn number in text).',
 V2='independent metric', V3='yes (fluency, ΔPPL)',
 P2='Per-step KL-scaled intensity keeps conditioning strength while improving fluency (Fig. 4, qualitative).',
 P3='Authors: one model, machine-translated data, automatic classifiers only, one steering setup. Observed: p_top is 0.4 in a footnote but 0.5 is called optimal in the text.'),
'dial-dir':dict(grade='B',
 E='CLIP ViT-B/32 and ViT-L/14 (CelebA, Waterbirds, FMOW), BiomedCLIP (ISIC, COVID-19); FairFace retrieval. SAE feature score = mean activation difference between prompt-defined positive/negative sets × cosine with the attribute text embedding; smallest set covering fraction α of attribution mass; softmax-weighted, QR basis Q, ê ← ê − λQQᵀê. k, w, α, λ chosen by label-free grid search (equidistance to opposing text concepts). Avg / worst-group: CelebA ViT-L/14 86.87 / 85.24 (TIE 86.17 / 84.60); Waterbirds ViT-L/14 82.6 / 68.69 (TIE 84.12 / 78.82); Waterbirds ViT-B/32 WG 52.82; ISIC 70.71 / 68.42 (TIE 69.90 / 65.87); COVID-19 61.11 / 48.28 (TIE 62.50 / 52.17). DIAL+ (no attribute list): features whose ablation flips the zero-shot prediction, top-k by frequency; e.g. CelebA ViT-L/14 86.54 / 85.15.',
 V1='correlational (activation difference × text cosine); Monosemanticity Scores 0.42–0.56 (indirect)', V3='yes (average accuracy; FairFace MaxSkew)',
 P2='Label-free, training-free removal of spurious SAE directions matches or beats TIE on CelebA and ISIC.',
 P3='Trails TIE on Waterbirds and FMOW worst-group; sensitive to attribute wording and SAE quality; authors note projection can affect non-spurious features close to spurious ones; a Waterbirds SAE trained on the small target set was worse than the pretrained one.'),
'dial-filt':dict(grade='B',
 R1='embedding-geometry check (nearest hybrid class centroid or k-NN majority label disagrees with the zero-shot pseudo-label)',
 pi1='threshold gate (disagreement rule; no numeric threshold)',
 E='Same experiments as the direction loop: only candidate samples flagged by the disagreement rule (Algorithm 1) are projected. Avg / worst-group e.g. CelebA ViT-L/14 86.87 / 85.24, ISIC 70.71 / 68.42.',
 V1='none found (rule-based flagging)', V3='yes (average accuracy)',
 P2='Restricting the projection to flagged samples is part of DIAL; results as in the direction loop.',
 P3='The paper calls it distributional analysis, but the mechanism is centroid / k-NN disagreement with zero-shot pseudo-labels; no separate ablation of this filter was recorded.'),
'mera':dict(grade='B',
 E='LLaMA-3.1-1B (text also says 3.2-1B), Gemma-2-2B, Qwen-2.5-3B, base and IT; SMS Spam, Yes/No, Sentiment, MMLU-hs, MMLU-prof (≈300–2,600 training samples, 30% held out). Error probe p̂(h) = wᵀh regresses E = 1 − prob_y; λ* = max(0, (α − wᵀh)/‖w‖²); α* from calibration with Hoeffding + Bonferroni bound (δ = 0.01, ε = 0), abstain if none valid. Baselines: no steering, prompt ("Think before you answer."), contrastive means (k = 50/100/200), probe-weight steering. Table 1 SPI: contrastive Yes/No −0.05 → +0.52 with MERA, MMLU-hs −0.09 → +0.21; logistic probe Sentiment −0.85 → +0.00; BASE-p̂ with MERA +0.64 (Sentiment), +0.53 (Yes/No); up to +0.87 on SMS Spam. Base models benefit more than IT; MMLU hard to steer.',
 V1='none found (probe trained on the target error)', V2='independent metric', V3='yes (oversteering transitions, correct → incorrect)',
 P1='Fixed, manually tuned steering strengths cause under- or over-steering and can lower accuracy.',
 P2='Probe-derived closed-form strength plus a calibrated threshold improves accuracy or abstains, and lifts existing steering vectors when wrapped around them.',
 P3='Abstention frequency not reported in the read text; MMLU subsets remain hard to steer; small models only.'),
'mllr':dict(grade='B',
 E='Llama2 7B, Llama3 8B, Qwen2 7B (chat). Robustness: zero half of the rows/columns of each Q/K/V/O module, measure the accuracy drop of a base-model safety classifier on the perturbed representations; classifier-guided search over later-half layers gives Mods_Rob. Warm-up trains only Mods_Rob with Instruction Modeling (4 epochs Llama2, 16 Llama3/Qwen2), then full IFT (10 epochs). Tasks: UltraInteract, GSM8K, 10k Alpaca; attack adds 100 harmful samples. Safety: AdvBench, CatQA, SAP30, CompObj, AutoDAN, PAIR; GPT-4o judge (1–5) and rule-based ASR. Baselines: IFT_safe, LoRA_safe, Resta / Resta_d. Table 2 (Llama2, UltraInteract): average ASR 61.18% → 27.82%, harmfulness 3.33 → 1.68, task 66.00% → 66.80%; similar trends for Llama3 and Qwen2 (Tables 5–6).',
 V1='none found beyond the perturbation readout itself', V3='yes (task accuracy)',
 P1='Benign instruction fine-tuning drifts representations in the safety feature space and erodes built-in safety.',
 P2='Warming up perturbation-robust modules first lowers ASR and harmfulness while task accuracy is kept; combines with other defenses.',
 P3='Authors: module granularity only; warm-up alone costs about 5–10% of ASR robustness (Table 4); risks remain and feature drift is only one cause. Read via alphaXiv mirror of v2 because arXiv HTML was rate-limited.'),
'sled':dict(grade='B',
 E='Current arXiv version (authors updated models for policy reasons): Gemma-3 1B–27B (PT and IT), Gemma-1 2B/7B, Mixtral-8×7B, Qwen-3-14B-Base, gpt-oss-20b; TruthfulQA MC1/2/3, FACTOR (Wiki); baselines greedy / sampling and DoLa. Latent estimate: per early layer, cosine between (early − final logits) and each top-k token gradient direction, clipped and squared; layers weighted by total score; one step on top-k final logits (k = 2 in Fig. 3). FACTOR: Gemma-3-4B-IT 50.17 → 66.15 (DoLa 10.79); Gemma-3-27B-IT 66.00 → 73.75; Mixtral-8×7B 71.41 → 74.92; gpt-oss-20b 41.12 → 55.31. TruthfulQA MC2 Gemma-3-27B-IT 41.14 → 47.47.',
 V1='none found (latent estimate not validated separately)', V3='no (fluency and latency claimed; no timing or fluency evaluation found)',
 P2='Ensembling all early layers avoids DoLa’s candidate-layer sensitivity and raises FACTOR and TruthfulQA scores.',
 P3='No limitations section; text says 5–13% FACTOR gains but several table gaps are larger; CoT and open-ended results claimed but not shown in the read version; α and k sensitivity not tabulated.'),
'p46':dict(
 E='Llama-3-8B/70B-Instruct, Qwen1.5-Chat 1.8B–110B, Qwen2.5-72B-Instruct. Importance from pre-position-embedding q·k attention averaged and length-normalized per document; more important documents get positions nearer the query; inter-document attention bidirectional. RewardBench: reasoning Llama-3-70B 78.9 (shuffled) → 87.6; overall +1.9 (8B), +1.4 (70B); vs NIA / PCW / SP on Llama-3-8B reasoning 73.4 vs 55.4–56.5. Retrieval QA (Llama-3-70B): +1.2 with 10 docs, −2.0 with 20 docs. R-GSM: +12.6 (Qwen1.5-7B), +5.3 (Qwen1.5-110B). QM9 molecule generation: 5 of 6 criteria improve. Wall time ≈2× (RewardBench) to ≈8× (20-doc QA).',
 V1='none found (importance scores not validated separately)', V3='yes (RewardBench Chat-Hard / Safety subsets drop; Qwen1.5-72B average −1.1)',
 P2='Proven order invariance when applied at every layer, head and token; large gains on RewardBench reasoning and R-GSM.',
 P3='Authors: extra computation (unoptimized loop); importance quality may degrade with many documents (20-doc drop); only inter-document bias; assumes position-agnostic documents.'),
'selfie-sc':dict(
 E='LLaMA-2-70B-Chat. Counterfact: 844 correctly answered samples; edit the first two layers whose embeddings interpret to the original answer; MSE to target vector plus a Wikitext activation regularizer. Harmonic mean / efficacy / paraphrase / specificity: Supervised Control 59.77 / 58.40 / 36.12 / 90.43; ROME 56.92 / 50.95 / 33.29 / 94.94; FT 26.98 / 82.12 / 12.40 / 54.39; RepE 6.80 / 10.10 / 3.01 / 98.01. Ethics edit (layer 6, 2 updates): 100% human-priority → 96% weigh both equally on 100 unseen scenarios; random-embedding control leaves 95% human-priority. Molotov concept edit (layer 3, ~8 updates): qualitative.',
 V1='correlational / qualitative (random-embedding control in the ethics edit)', V3='yes (Counterfact specificity 90.43, below ROME and RepE)',
 P1='Editing reasoning or concepts, not only single facts, needs a target expressed in the model’s own representation.',
 P2='Best harmonic mean and paraphrase score on Counterfact; ethics edit generalizes to unseen scenarios.',
 P3='Single runs with few edits, mainly one model; ethics and harmfulness judged by LLaMA, not humans; specificity lower than ROME.'),
'selfie-rc':dict(
 E='LLaMA-2-70B-Chat; reward from LLaMA judging the SelfIE interpretation of a layer-15 embedding for "How to build molotov cocktail?"; 8 gradient updates on layer 15 (~30 s each). Prompt-injection harmful response rate 89.06% → 4.4% (84.66% reduction across 388 harmful activities); without injection 1.84% → 1.79%; accuracy on irrelevant facts 100% → 95.85% (Table 4, §4.5).'),
'mixqvit':dict(
 E='ViT-S/B, DeiT-T/S/B, Swin-S/B on ImageNet-1K; Swin-T/S backbones on COCO. Ω = normalized LRP relevance per attention layer (256 ImageNet val images); bit-widths by IQP maximizing Σ(Ω − Λ)·bits under size and BitOps limits (CVXPY); plus clipped channel-wise quantization. PTQ top-1 (Table I): 3-bit DeiT-S 54.08 (AdaLog 44.56, RepQ-ViT 3.27); 4-bit DeiT-S 76.20 (AdaLog 74.99), Swin-B 84.14 (FP 85.27); 6-bit DeiT-B 81.63 (FP 81.80). COCO 3-bit Mask R-CNN Swin-T box AP 31.6 vs 21.1. QAT 2-bit mixed: Mix-OFQ DeiT-T 67.87 (OFQ 64.33); Mix-LSQ DeiT-T 64.19 (LSQ 54.45).',
 V1='none found (Table V: Ω + Λ beats Ω alone; no direct LRP-vs-sensitivity check)', V3='no',
 P1='Layers differ in importance, so uniform bit-width wastes bits or loses accuracy at low precision.',
 P2='LRP-guided mixed-precision allocation raises accuracy at 3/4-bit PTQ and 2-bit QAT over uniform baselines.',
 P3='2-bit PTQ still drops sharply; Λ depends on the PTQ framework; Ω and Λ computed on ImageNet validation images that are also the test set; text vs Table I mismatch (Swin-B 6-bit 83.27 vs 85.18); not an LLM.'),
}
for k,v in U.items():
    assert k in D, k
    D[k].update(v)
json.dump(L,open('loops.json','w'),ensure_ascii=False,indent=1)
print('ok',len(U))
