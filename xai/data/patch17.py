import json
L=json.load(open('loops.json')); D={l['id']:l for l in L}
U={
'duo':dict(grade='B',
 E='Llama-2-7B-32K-Instruct (MHA, 25% retrieval heads), Llama-3-8B-Instruct-Gradient-1048K (GQA, 50%), Llama-3-70B, Mistral-7B, Llama-2-7B-chat. Per-KV-head gate α ∈ [0, 1] trained (weights frozen) with L2 distillation on synthetic passkey recall + L1 (λ = 0.05), 2,000 steps; binarized by a sparsity quantile. Streaming heads keep sink (16–64) + recent (64–256) tokens. LongBench Llama-3-8B-1048K (50%): full 40.08, DuoAttention 40.21, H2O 35.76, StreamingLLM 32.26, TOVA 35.55; Llama-2-7B-32K (25%): 37.52 vs 34.49. Llama-3-70B MMLU 79.35 vs 79.38. Memory up to 2.55× (MHA) / 1.67× (GQA) lower, decoding 2.18× / 1.50× faster; 3.30M tokens on one A100 with quantization.',
 V3='yes (MMLU, MBPP, MT-Bench)',
 P3='Retrieval-head ratio fixed by hand; Llama-2-7B LongBench still below full attention; identification needs a multi-GPU training run on synthetic data; adapted baselines.'),
'superw':dict(grade='B',
 E='Llama-7B (and other Llama, Mistral, OLMo, Phi-3 models). Super weights found data-free by one forward pass: activation spikes at mlp.down_proj input / output give row and column (Llama-7B layer 2, [3968, 7003]); ≤ 3 per model in most cases. Table 1 (Llama-7B): pruning the super weight drops average zero-shot accuracy 70.11 → 35.14, Wikitext-2 PPL 5.67 → 1211.11; pruning the next 7,000 largest outliers instead keeps 69.22. Quantization: super activation replaced by median then restored (W8A8 sim.) Wikitext-2 5.74 vs naive 5.83, SmoothQuant 5.71 (OLMo-7B 8.70 → 7.80); weight clipping with super weight held in FP16 allows larger RTN block sizes (figure only).',
 V3='yes (zero-shot accuracy, perplexity)',
 P2='Holding out one or a few super weights / activations makes simple quantization close to SmoothQuant without calibration data.',
 P3='Restoring the super activation recovers only part of the loss (text 49.94 vs Table 1 50.09); Mistral gains small; activation results simulated; block-size results graphical only.'),
'pasta':dict(grade='B',
 E='LLaMA-7B, GPT-J-6B; JSON Formatting, Pronouns Changing, BiasBios, CounterFact. Profiling: steer each head alone on ~1,000 examples per task, rank, intersect top-k across tasks (50–100 heads for LLaMA-7B); unmarked-token attention × α = 0.01 then renormalized. Average score (zero-shot / few-shot / PASTA task-agnostic / multi-task): LLaMA-7B 67.29 / 73.45 / 85.89 / 95.46; GPT-J 44.96 / 59.65 / 77.80 / 85.22. JSON format accuracy 60.00% → 96.64%.',
 V3='yes (fluency)',
 P3='Steering all heads hurts; more heads trade compliance for quality; needs attention access and labelled profiling samples; two models, four tasks.'),
'stream':dict(grade='B',
 E='Llama-2, MPT, Falcon, Pythia. Attention maps show initial tokens absorb attention beyond the bottom two layers; replacing the first 4 tokens with newlines keeps the pattern. Keep ~4 sink tokens + rolling window, positions assigned within the cache. PG-19 (Llama-2-13B): 0+1024 window PPL 5158.07 vs 4+1020 5.40. Stable up to 4M tokens; ≈ sliding-window-with-recomputation PPL on 20K texts at up to 22.2× faster decoding. One or two sinks insufficient, four roughly enough. 160M models pre-trained with a learnable sink token match vanilla convergence and stream with one sink.',
 V3='yes (StreamEval, LongBench)',
 P3='No context extension: StreamEval accuracy drops to zero beyond cache distance; 4+3496 underperforms truncation on LongBench. Sinks are a training artifact.'),
'r3-rm':dict(grade='B',
 E='ProtoPNet on CUB-200 (also Stanford Cars, ProtoPFormer, SDFA/SA variants). 700 prototype–image pairs rated 1–5 by 6 Mechanical Turk workers; reward model (Bradley-Terry, 500 pairs) 90.09% test ranking accuracy. Reweighing nudges low-reward prototypes toward high-reward patches; reselection replaces still-low prototypes with sampled patches above an acceptance threshold; retraining with the ProtoPNet loss. Accuracy (Table 1): VGG-19 77.58% → R2 50.41% → R3 79.60%; ResNet-50 78.52% → 80.25%; DenseNet-161 79.75% → 79.48%; ensemble 82.92% → 84.37%. Reward 0.47 → 0.60; activation precision 73.22 → 86.83.',
 V3='yes (classification accuracy)',
 P2='Reward-guided reweighing / reselection plus retraining makes prototypes focus on the bird (activation precision 73.22 → 86.83) and slightly raises accuracy.',
 P3='Reweighing and reselection alone sharply cut accuracy until retraining; reward scores single pairs, not cross-image consistency; duplicates remain; may penalize non-obvious but predictive features.'),
'r3-sel':dict(grade='B',
 E='Same experiments as the reward-model loop: reselection replaces prototypes whose reward stays below threshold with sampled training patches above an acceptance threshold; contributes to reward 0.47 → 0.60 and activation precision 73.22 → 86.83 together with reweighing and retraining.',
 V3='yes (classification accuracy)',
 P3='Effect of reselection alone is not separated from reweighing in the read text (R2 combines both); accuracy drops until retraining.'),
'p98':dict(grade='B'),'p114':dict(grade='B'),'ssae':dict(grade='B'),
'p128a':dict(grade='B'),'p128b':dict(grade='B'),'p97':dict(grade='B'),'chmcorr':dict(grade='B'),
}
for k,v in U.items():
    assert k in D, k
    D[k].update(v)
json.dump(L,open('loops.json','w'),ensure_ascii=False,indent=1)
import collections
print('ok',len(U),collections.Counter(l['grade'] for l in L))
print([l['id'] for l in L if l['grade']=='C'])
print(collections.Counter(l['V1'].split(' (')[0] for l in L).most_common(12))
print(sum(1 for l in L if l['V1'] in ('not read','not recorded','not reported','uncertain')), 'V1 unknown')
print(sum(1 for l in L if l['V3'] in ('not read','not recorded','not reported','not confirmed','not verified')), 'V3 unknown')
print(sum(1 for l in L if l.get('V2') in ('not recorded',None,'?')), 'V2 unknown')

