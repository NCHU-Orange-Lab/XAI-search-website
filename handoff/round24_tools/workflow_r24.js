export const meta = {
  name: 'r24-read-verify-judge',
  description: 'Round 24: per batch, reader -> independent verifier -> judge (if needed), each a fresh agent (RUNBOOK_R24.md §4.3-4.5)',
  whenToUse: 'Run the round-24 reading pipeline over batches prepared by prep_read_r24.py. args: {root, batches, model?}',
  phases: [
    { title: 'Read', detail: 'READ_V6.md, one agent per batch' },
    { title: 'Verify', detail: 'VERIFY_V6.md, one fresh agent per batch' },
    { title: 'Judge', detail: 'JUDGE_V6.md, only papers with proposed changes' },
  ],
}
// args: {root: "<OUT_ROOT>", batches: ["r000", ...], model: null | "sonnet" | "opus" | ...}
const B = (args.repo || '.') + '/handoff/round24_tools/briefs'   // args.repo: absolute path of the workspace
const ROOTDIR = args.root
const opts = args.model ? { model: args.model } : {}
const VSUM = { type: 'object', properties: { papers: { type: 'array', items: { type: 'object', properties: {
  paper: { type: 'string' }, needs_judge: { type: 'boolean' }, errors: { type: 'number' } }, required: ['paper', 'needs_judge'] } } },
  required: ['papers'] }

const res = await pipeline(args.batches,
  b => agent(`你是第二十四輪的讀者（READER）。只依下列文件工作，不需要其他背景：
${B}/READ_V6.md（先完整讀，照它做）。
OUT_ROOT = ${ROOTDIR}
你的批次檔：${ROOTDIR}/batches/${b}.json（papers 列出要讀的論文與全文路徑）。
每篇寫 ${ROOTDIR}/rows/<arXiv id>.json，最後照 READ_V6.md §4 回覆。`, { ...opts, label: `read:${b}`, phase: 'Read' }),
  (r, b) => r === null ? null : agent(`你是第二十四輪的獨立核對者（VERIFIER）。只依下列文件工作：
${B}/VERIFY_V6.md（先完整讀，照它做）。
OUT_ROOT = ${ROOTDIR}
你的批次檔：${ROOTDIR}/batches/${b}.json；讀者輸出在 ${ROOTDIR}/rows/。
每篇寫 ${ROOTDIR}/verify/<arXiv id>.json。結束時以結構化結果回傳每篇：paper、needs_judge（有 severity = error 或 escalate = true 的 row_check、proposed_verdict、verdict_debatable = true、split_ok = false 或 rule_questions 不為空時為 true）、errors（error 數）。`,
    { ...opts, label: `verify:${b}`, phase: 'Verify', schema: VSUM }),
  (v, b) => {
    if (!v) return { batch: b, verified: false }
    const need = v.papers.filter(p => p.needs_judge).map(p => p.paper)
    if (!need.length) return { batch: b, verified: true, judged: [] }
    return agent(`你是第二十四輪的裁判（JUDGE）。只依下列文件工作：
${B}/JUDGE_V6.md（先完整讀，照它做）。
OUT_ROOT = ${ROOTDIR}
需要裁定的論文：${need.join(', ')}（讀者檔 ${ROOTDIR}/rows/、核對檔 ${ROOTDIR}/verify/）。
每篇寫 ${ROOTDIR}/judge/<arXiv id>.json，最後照 JUDGE_V6.md §3 回覆。`, { ...opts, label: `judge:${b}`, phase: 'Judge' })
      .then(t => ({ batch: b, verified: true, judged: need, judge_reply: t }))
  })
const failed = args.batches.filter((b, i) => !res[i] || !res[i].verified)
log(`batches ${args.batches.length}, verified ${args.batches.length - failed.length}, judged papers ${res.filter(Boolean).flatMap(x => x.judged || []).length}`)
return { failed_batches: failed, judged: res.filter(Boolean).map(x => ({ batch: x.batch, papers: x.judged || [] })) }
