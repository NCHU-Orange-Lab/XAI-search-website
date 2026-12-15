"""Derivations for codebook v6 (design_v6 §2.3, §3, §4.1, §4.2 STEP 0, §4.5, §5, §6 D2/D3, §7, §8 B06), v6.0-draft5
(with the user's fifth-batch decisions of 2026-11-23: derive_warn per P3, functional_pi3 per P4, the post-hoc × training data hint per P1).
Input: a row with coded fields (see codebook.ENUMS / codebook.ADMIN_ENUMS). Output: dict of derived fields + list of problems.
Callers: merge_v6.py and integrate_v6.py use derive(r); check_batch.py uses derive(r), validate(r) and strict_checks(r, d).
validate() = enum validity, the uncertain list and required fields (every coded field and codebook_version; exclude when
codebook_version is the current version; only U1, M2, exclude for exclude ≠ none rows; M2 may be [] when exclude = criterion-2); strict_checks() = mechanical draft5 rules that must be fixed (ERROR);
checks() = consistency warnings (explain in notes)."""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import codebook as C


def _lst(v):
    if v is None or v == '':
        return []
    return v if isinstance(v, list) else [v]


def _detail(r, f):
    """Free text for field f: merged rows carry <f>_detail; batch outputs carry detail[f]."""
    v = r.get(f + '_detail')
    if v:
        return v
    det = r.get('detail')
    return (det.get(f) or '') if isinstance(det, dict) else ''


def derive_u6(r):
    """7 節 U6 rules (1)-(7); manual override wins."""
    ov = r.get('U6_override') or ''
    if ov:
        return ('none' if ov == 'none_override' else ov), 'override'
    u1, m2 = r.get('U1'), set(_lst(r.get('M2')))
    if u1 in ('inference', 'post-hoc'):
        return 'none', '(1)'
    if u1 == 'pre-training-data':
        return 'indirect via data', '(2)'
    if u1 == 'training':
        if 'reward / preference signal' in m2:
            return 'RL / preference', '(3)'
        if 'loss term' in m2:
            return 'direct differentiable', '(4)'
        if m2 and m2 <= {'training data', 'input / context'}:
            return 'indirect via data', '(5)'
        if m2 & {'gradient / freeze mask', 'training-time activation operator', 'initialization', 'parameter / optimizer reset',
                 'add-on module', 'model parameters', 'topology'}:
            return 'structural constraint', '(6)'
        return None, '(7)'
    return None, 'no U1'


def derive_mech(r, u6):
    """2.3 steps 1-6. Returns (mech, problems)."""
    u1, m2 = r.get('U1'), _lst(r.get('M2'))
    probs = []
    if not m2:
        if r.get('exclude') == 'criterion-2' and r.get('M2') == []:   # 第八批決定 T02: no direct write -> no mechanism derivation
            return None, []
        return None, ['M2 empty']
    if u1 == 'training':
        bad = [c for c in m2 if c not in C.TRAINING_OK]
        if bad:
            probs.append('training × M2 "—": ' + ', '.join(bad))
        if u6 in ('direct differentiable', 'RL / preference'):
            return 'mech.02', probs
        if u6 == 'indirect via data':
            return 'mech.01', probs
        if u6 == 'structural constraint':
            return 'mech.03', probs
        return None, probs + ['training with U6 none or rule (7)']
    table = C.CELL.get(u1)
    if table is None:
        return None, ['U1 missing']
    cls = []
    for c in m2:
        k = table.get(c)
        if k is None:
            hint = ''
            if u1 == 'post-hoc' and c == 'training data':
                hint = ('（讀數只決定待遺忘集合的成員或內容，含 B20 的蒸餾目標 → 依 B15 的例外不改 post-hoc，依 B19、B20 與 2.2 維持 mech.01，'
                        'U1 依資料產生的時間；只有讀數直接決定對已訓練模型的梯度更新時才記 post-hoc；使用者 2026-11-23 第五批決定 P1）')
            probs.append(f'{u1} × {c} "—"' + hint)
        elif k not in cls:
            cls.append(k)
    if not cls:
        return None, probs
    if len(cls) == 1:
        return cls[0], probs
    if u1 == 'inference':
        return min(cls, key=C.INFER_PRIORITY.index), probs
    return None, probs + ['post-hoc/pre multi-surface: ' + ', '.join(cls)]


def derive_mech2(r, mech, u6):
    """2.5: mech.02 from U6, mech.03 from M2 (SECOND_03 order), others from U2 (draft5: mech.08 adds scale / mask / reweight)."""
    if mech is None:
        return None
    if mech == 'mech.02':
        return 'differentiable loss' if u6 == 'direct differentiable' else 'RL／preference reward'
    if mech == 'mech.03':
        m2 = _lst(r.get('M2'))
        for code, label in C.SECOND_03:
            if code in m2:
                return label
        return '其他'
    for code, label in C.SECOND.get(mech, []):
        if r.get('U2') == code:
            return label
    return '其他'


def derive_r4(r):
    """3 節: R4 only from the R1 primary value."""
    r1 = r.get('R1')
    if r1 == 'read.04':
        return 'contrastive direction'
    if r1 in ('read.10', 'read.11'):
        return 'internal statistic'
    return 'explicit method' if r1 else None


def derive_d2(r):
    u1, m2 = r.get('U1'), _lst(r.get('M2'))
    kinds = set()
    for c in m2:
        if c == 'add-on module':
            kinds.add('add-on')
        elif u1 == 'inference':
            kinds.add('transient')
        elif c in C.PERMANENT:
            kinds.add('permanent')
        else:
            kinds.add('transient')
    if not kinds:
        return None
    return kinds.pop() if len(kinds) == 1 else 'mixed'


def derive_d3(r):
    rd = [C.D3_READ.get(c) for c in _lst(r.get('M1')) if c in C.D3_READ]
    wr = [C.D3_WRITE.get(c, 4) for c in _lst(r.get('M2'))]
    return (C.D3_READ_NAMES[max(rd)] if rd else None, C.D3_WRITE_NAMES[max(wr)] if wr else None)


def derive_m3(r):
    """4.2 STEP 0: the M3 values the step allows (U1 = inference allows two: generation / single forward)."""
    u1, m2 = r.get('U1'), set(_lst(r.get('M2')))
    if r.get('pi2') in ('human (real)', 'human (simulated)'):
        return {'human-in-the-loop system'}
    if u1 == 'inference':
        return {'add-on memory'} if r.get('M3') == 'add-on memory' else {'generation state', 'forward activations'}   # STEP 0 exception before (2): memory written at inference time (§1 工具建構不計入, Q01 補充; 第九批決定 R71；X12); the §1 premise is not machine-checked, verify such rows manually
    if u1 == 'pre-training-data' or (u1 == 'training' and m2 and m2 <= {'training data', 'input / context'}):
        return {'training dataset'}
    if u1 in ('training', 'post-hoc'):
        if 'add-on module' in m2 and not (m2 & {'model parameters', 'topology', 'initialization', 'parameter / optimizer reset'}):
            return {'add-on memory'}
        return {'model parameters'}
    return set()


def unit_periods(r):
    """4.1 unit table: (allowed L1 periods, allowed L2 time axes) for the coded M3 and U1; None when M3/U1 do not fit a row."""
    m3, u1 = r.get('M3'), r.get('U1')
    if m3 in ('forward activations', 'generation state') or (m3 == 'add-on memory' and u1 == 'inference'):   # 4.1 add-on memory, U1 = inference row (第九批決定 R71；X11、X12)
        return C.UNIT_ROWS['memory_inf' if m3 == 'add-on memory' else 'forward']
    if m3 == 'training dataset':
        return C.UNIT_ROWS['data']
    if m3 in ('model parameters', 'add-on memory') and u1 in ('training', 'post-hoc'):
        return C.UNIT_ROWS[C.U1_ROW[u1]]
    if m3 == 'human-in-the-loop system':
        extra = C.UNIT_ROWS[C.U1_ROW[u1]][1] if u1 in C.U1_ROW else []
        return ['once per case'], ['human round'] + list(extra)
    return None


def derive_pi3(r):
    """4.5: L2 is coded by hand; non-L2 L0/L1 by rules (1),(1'),(2),(2'),(3). Returns (pi3, rule, needs_manual).
    draft5: rule (1) also covers U1 = training with M2 training-time activation operator (gap step2-causal-downstream (b));
    a mech.06 write computed from the current state, marked realization = run-time operator, goes like (1') to manual, L1
    (gap attention-bias-mech06-state-reads (b))."""
    if r.get('pi3') == 'L2':
        return 'L2', 'coded', False
    u1, u2, m2 = r.get('U1'), r.get('U2'), set(_lst(r.get('M2')))
    # §4.2: a draft5 outer loop schedules an operator whose state reads belong to the inner row.
    is_nested_outer = r.get('codebook_version') == C.VERSION and r.get('N') == 'outer'
    if (not is_nested_outer
            and (u1 == 'inference' or (u1 == 'training' and 'training-time activation operator' in m2))
            and u2 in C.STATE_DEP_U2):
        return 'L1', '(1)', False
    if u1 == 'inference' and not is_nested_outer:
        if u2 == 'other':
            return r.get('pi3'), "(1')", True
        if u2 in C.MECH06_U2 and r.get('realization') == 'run-time operator':
            return 'L1', "(1') mech.06", True
    if u1 == 'post-hoc':
        er = r.get('edit_read')
        if er == 'per-unit':
            return 'L1', '(2)', False
        if er == 'shared':
            return 'L0', '(2)', False
    go = r.get('gen_operator')
    if go and go != 'n/a' and go in C.STATE_DEP_U2:
        return 'L1', "(2')", False
    r2 = r.get('R2')
    if r2 == 'single instance':
        return 'L1', '(3)', False
    if r2 in ('dataset-level', 'cross-model contrast'):
        return 'L0', '(3)', False
    return r.get('pi3'), '(3) mixed', True


def derive_views(r, mech):
    v = []
    if mech in ('mech.02', 'mech.03'):
        v.append('view.01')
    if r.get('pi2') in ('human (real)', 'human (simulated)') and r.get('pi3_derived') in ('L1', 'L2'):
        v.append('view.02')
    if r.get('remove_target') == 'yes':
        v.append('view.03')
    if r.get('G1') == 'efficiency':
        v.append('view.04')
    if mech == 'mech.01':
        v.append('view.05')
    if r.get('localize_only') == 'yes' and mech in ('mech.02', 'mech.03', 'mech.04'):
        v.append('view.06')
    if mech in ('mech.05', 'mech.06'):
        v.append('view.07')
    if r.get('R5') == 'safety monitor':
        v.append('view.08')
    if mech == 'mech.07':
        v.append('view.09')
    return v


_CONSTR = re.compile(re.escape(C.CONSTRUCTION_REREAD_MARK) + r'\s*[:：]\s*(' + '|'.join(re.escape(k) for k in C.CONSTRUCTION_REREAD_KINDS) + ')')
# the marker text alone (post-P5 check): any occurrence not matched by _CONSTR (no 「：<kind>」, kind not in the list) is warned in checks
_CONSTR_ANY = re.compile(re.escape(C.CONSTRUCTION_REREAD_MARK))


def construction_reread_kinds(r):
    """all well-formed boundary markers 「建構階段的重讀：<kind>」 (4.2 STEP 2, 4.5, 6 節 boundary; fifth batch P4): list of kinds."""
    return _CONSTR.findall(r.get('boundary') or '')


def construction_reread(r):
    """the first well-formed marker kind whose U1 matches the row's U1 (CONSTRUCTION_REREAD_U1), or None.
    Malformed markers, kinds not in the list and kinds that do not match U1 do not count (checks warns; post-P5 check)."""
    u1 = r.get('U1')
    for k in construction_reread_kinds(r):
        if C.CONSTRUCTION_REREAD_U1[k] == u1:
            return k
    return None


def functional_pi3(r, pi3):
    """4.5 依功能計數: static_equivalent = yes → label of the folded-in version, from M1 (user 2026-11-23);
    exception (fifth batch P4): an L2 that comes from a construction-stage reread (boundary marker whose kind matches U1,
    construction_reread) stays L2 — also when π3 is L2 through a run-time path as well."""
    if r.get('static_equivalent') == 'yes' and r.get('realization') == 'run-time operator':
        if pi3 == 'L2' and construction_reread(r):
            return 'L2'
        m1 = set(_lst(r.get('M1')))
        return 'L0' if m1 and m1 <= {'other model state'} else 'L1'
    return pi3


def derive_b06(r):
    """8 節 B06 (draft5: derived by program): G1 = efficiency and R1 = read.10 and V1 not causal validation / cites prior work → efficiency evidence flag."""
    return bool(r.get('G1') == 'efficiency' and r.get('R1') == 'read.10' and r.get('V1') not in ('causal validation', 'cites prior work'))


def derive_warn(r, pi3, u6):
    """7 節 ⚠ (draft5 gap warning-flag-add-on-memory; user 2026-11-23 fifth batch P3): π3 = L2, M3 ∈ {model parameters, add-on memory},
    M2 contains loss term or reward / preference signal, U1 ∈ {training, post-hoc}; U1 = training also requires U6 direct differentiable
    or RL / preference (post-hoc U6 is always none, so post-hoc does not look at U6)."""
    if pi3 != 'L2' or r.get('M3') not in ('model parameters', 'add-on memory'):
        return False
    if not (set(_lst(r.get('M2'))) & {'loss term', 'reward / preference signal'}):
        return False
    u1 = r.get('U1')
    if u1 == 'training':
        return u6 in ('direct differentiable', 'RL / preference')
    return u1 == 'post-hoc'


_SPLIT = re.compile(r'-s(\d+)$')
_OLD_SPLIT = re.compile(r'-(\d+)$')        # -2, -3 … ids of earlier versions (same paper, second row on)
_MECH05_NONREMOVE = {'hidden-state optimization', 'clamp / overwrite', 'rotation', 'affine map / adapter / flow', 'scale / mask / reweight',
                     'add / subtract vector'}


def checks(r, d):
    """Consistency warnings (7 節一致性檢查 and mechanically checkable draft5 rules)."""
    p = []
    u1, u6, mech = r.get('U1'), d.get('U6'), d.get('mech')
    u2 = r.get('U2')
    if u1 == 'inference' and u6 != 'none': p.append('U1=inference ⇒ U6=none')
    if u1 == 'post-hoc' and u6 != 'none': p.append('U1=post-hoc ⇒ U6=none')
    if u1 == 'pre-training-data' and u6 != 'indirect via data': p.append('U1=pre ⇒ U6=indirect')
    if u1 == 'training' and u6 in (None, 'none'): p.append('U1=training ⇒ U6≠none')
    if u1 == 'post-hoc' and r.get('edit_read') in (None, '', 'n/a'): p.append('post-hoc ⇒ edit_read')
    if u1 not in (None, '', 'post-hoc') and r.get('edit_read') not in (None, '', 'n/a'): p.append('edit_read only for U1=post-hoc（§6 edit_read）')
    if r.get('pi1') == 'becomes objective' and u1 != 'training': p.append('becomes objective ⇒ training')
    m2 = set(_lst(r.get('M2')))
    if r.get('pi1') == 'becomes objective' and not (m2 & {'loss term', 'reward / preference signal'}):
        p.append('becomes objective ⇒ M2 含 loss term 或 reward / preference signal（§6 π1 (4)；B19 training data 與 B20 的列不用此值）')
    if m2 and m2 <= {'training data', 'input / context', 'decoding distribution', 'output selection'} and r.get('U4') != 'non-structural':
        p.append('data/input/decoding-only ⇒ U4 non-structural')
    if u1 == 'training' and m2 and m2 <= {'loss term', 'reward / preference signal'} and r.get('U4') not in ('whole model', 'non-structural'):
        p.append('training 且讀數只在 loss / reward 中：U4、U5 描述被更新的參數範圍（讀數只決定樣本、token 或 advantage 的權重 → non-structural；全部參數可更新 → whole model；U5 N/A），'
                 'loss 掛的位置（head、層輸出、SAE latent）寫 U4_detail；只有依設計（不由讀數）選定的部分參數可更新時記該單元並在 notes 說明（§6 U4、U5 訓練期；§7 一致性檢查）')
    form, prod = _lst(r.get('R3_form')), r.get('R3_producer')
    if (form == ['none']) != (prod == 'none'): p.append('R3 form none ⇔ producer none')
    if form in ([], ['none']) and ({r.get('R1'), r.get('R1b')} & {'read.05', 'read.06'}):
        p.append('read.05／read.06 的訓練標籤記入 R3（annotation / score；使用者 2026-11-23 決定）')
    pi3, per = d.get('pi3'), r.get('period')
    if pi3 == 'L2' and per not in C.PERIOD_L2: p.append('L2 ⇒ L2 period')
    if pi3 == 'L1' and per not in C.PERIOD_L1: p.append('L1 ⇒ once-per period')
    if pi3 == 'L0' and per not in (None, '', 'n/a'): p.append('L0 ⇒ period n/a')
    up = unit_periods(r)
    if up and pi3 == 'L1' and per in C.PERIOD_L1 and per not in up[0]:
        p.append(f'period {per} 不在 4.1 單位表 M3={r.get("M3")} 的 L1 值（{" / ".join(up[0])}）')
    if up and pi3 == 'L2' and per in C.PERIOD_L2 and per not in up[1]:
        p.append(f'period {per} 不在 4.1 單位表 M3={r.get("M3")}（U1={u1}）的 L2 時間軸')
    if r.get('pi3') and pi3 and r.get('pi3') != pi3: p.append(f'coded pi3 {r.get("pi3")} ≠ derived {pi3}')
    exp = derive_m3(r)
    if r.get('M3') and exp and r.get('M3') not in exp: p.append(f'M3 {r.get("M3")} ≠ STEP 0 {" / ".join(sorted(exp))}（§4.2 STEP 0）')
    go = r.get('gen_operator')
    if go not in (None, '', 'n/a') and mech != 'mech.01': p.append('gen_operator only for B20 (mech.01)')
    if go not in (None, '', 'n/a') and (u2 != 'augment data' or m2 != {'training data'}):
        p.append('B20 ⇒ M2 只記 training data、U2 augment data（§8 B20）')
    if mech != 'mech.05' and r.get('site') not in (None, '', 'n/a'): p.append('site only for mech.05')
    if r.get('U4') in ('whole model', 'non-structural') and r.get('U5') not in (None, 'N/A'): p.append('U4 whole/non-structural ⇒ U5 N/A')
    # U2 from the mechanism's second layer (§6 U2, §2.5)
    if mech in C.SECOND and u2 not in (None, '', 'other') and u2 not in {c for c, _ in C.SECOND[mech]}:
        p.append(f'U2 {u2} 不在 {mech} 第二層的 U2 值中（§2.5、§6 U2：都不符合記 other）')
    if u1 == 'training' and mech in ('mech.02', 'mech.03') and u2 in C.U2_MECH05 \
            and not (m2 & {'training-time activation operator', 'add-on module'}) and not (u2 == 'delete / prune' and 'topology' in m2):
        p.append('訓練期 mech.05 算子值只用於前向張量（training-time activation operator、外掛模組）；參數或梯度上的運算記 gradient update（§6 U2 訓練期）')
    # SAE latent edits (§6 U2 SAE, U4, site)
    if r.get('site') == 'dictionary latent':
        if r.get('U4') != 'individual weight / feature' or r.get('U5') not in (None, 'N/A'):
            p.append('site dictionary latent ⇒ U4 individual weight / feature、U5 N/A（§6 SAE latent 編輯 (2)）')
        if u2 == 'add / subtract vector':
            p.append('SAE latent 常數加法（add / subtract vector）⇒ site residual stream、U4 residual stream（§6 SAE latent 編輯 (2)）')
    # realization / static_equivalent (§6, §4.5)
    rz, se = r.get('realization'), r.get('static_equivalent')
    if rz == 'run-time operator':
        if u1 != 'inference' or pi3 not in ('L1', 'L2'):
            p.append('realization run-time operator ⇒ U1 inference 且 π3 L1／L2（§6 realization）')
        elif u2 not in C.STATE_DEP_U2 and u2 != 'other' and u2 not in C.MECH06_U2:
            p.append(f'realization run-time operator 只用於 STATE_DEP_U2 或規則 (1′) 的列；U2 {u2} → n/a（§6 realization）')
    elif rz == 'folded into weights' and u1 != 'post-hoc':
        p.append('realization folded into weights ⇒ U1 post-hoc（§6 realization）')
    if u1 == 'inference' and pi3 in ('L1', 'L2') and u2 in C.STATE_DEP_U2 and rz != 'run-time operator':
        p.append('U1 inference、π3 L1／L2、U2 屬 STATE_DEP_U2 ⇒ realization run-time operator（§6 realization）')
    if rz == 'run-time operator' and se not in ('yes', 'no'):
        p.append('realization run-time operator ⇒ static_equivalent yes／no（§6 static_equivalent）')
    if rz != 'run-time operator' and se in ('yes', 'no'):
        p.append('static_equivalent 只在 realization = run-time operator 時填 yes／no，其餘 n/a（§6 static_equivalent）')
    # flags (§5)
    if r.get('localize_only') == 'yes' and r.get('U5') not in ('single location', 'multiple locations'):
        p.append('localize_only yes ⇒ U5 single／multiple locations（§5）')
    if r.get('remove_target') == 'yes' and u2 in _MECH05_NONREMOVE and r.get('G1') not in ('privacy / unlearning', 'safety'):
        p.append(f'remove_target yes 只限 U2 projection removal、ablate、delete / prune，或以 unlearning 抹除（G1 privacy / unlearning，或 G1 safety 的抹除危險知識或有害概念）；U2 {u2}（§5）')
    # ⚠ and O1 (§6 O1, §7 ⚠; fifth batch P3: post-hoc rows whose readout enters the edit loss or reward and π3 = L2 are ⚠ too)
    o1 = r.get('O1')
    if d.get('warn') and o1 not in ('yes', 'no'):
        p.append('⚠ loop ⇒ O1 yes／no（§7 ⚠' + ('：post-hoc 的列也是 ⚠，第五批決定 P3' if u1 == 'post-hoc' else '') + '）')
    if not d.get('warn') and o1 in ('yes', 'no'): p.append('非 ⚠ loop ⇒ O1 N/A')
    # construction-stage reread marker (4.2 STEP 2, 4.5, §6 boundary; fifth batch P4)
    bd = r.get('boundary') or ''
    kinds = construction_reread_kinds(r)
    kind = construction_reread(r)
    if len(_CONSTR_ANY.findall(bd)) > len(kinds):
        p.append(f'boundary 有「{C.CONSTRUCTION_REREAD_MARK}」但格式不是「{C.CONSTRUCTION_REREAD_MARK}：<種類>」或種類不在清單；種類要照抄 {"、".join(C.CONSTRUCTION_REREAD_KINDS)} 之一，不符的標記依功能計數時不採計（§6 boundary、§4.5）')
    if kinds and pi3 != 'L2':
        p.append(f'boundary 記「{C.CONSTRUCTION_REREAD_MARK}：{kinds[0]}」⇒ π3 = L2（4.2 STEP 2 建構階段的重讀）')
    for k in kinds:
        if u1 and u1 != C.CONSTRUCTION_REREAD_U1[k]:
            p.append(f'「{C.CONSTRUCTION_REREAD_MARK}：{k}」只用於 U1 = {C.CONSTRUCTION_REREAD_U1[k]}，與 U1 不符的標記依功能計數時不採計（4.2 STEP 2、§4.5）')
    if u1 == 'post-hoc' and pi3 == 'L2' and r.get('period') in ('layer', 'iteration') and not kind:
        p.append(f'post-hoc 的 L2（{r.get("period")}）是同一作業內的重讀：boundary 記「{C.CONSTRUCTION_REREAD_MARK}：post-hoc 作業內」或「{C.CONSTRUCTION_REREAD_MARK}：沿用方法的逐層程序」（4.2 STEP 2、§6 boundary；第五批決定 P4）')
    # V1 and B03 (§6 V1 (5), §8 B03)
    if 'B03' in (r.get('boundary') or '') and r.get('V1') not in ('cites prior work', 'causal validation'):
        p.append('B03 ⇒ V1 cites prior work（本文另有合格對照時 causal validation）')
    # criterion 1 (§1 第 1 條, §3 read.11)
    m1 = set(_lst(r.get('M1')))
    if m1 == {'logits / output distribution'} and 'read.09' not in (r.get('R1'), r.get('R1b')) and r.get('exclude') in (None, '', 'none'):
        p.append('M1 只有 logits / output distribution（R1、R1b 都不是 read.09）：讀數只來自最後輸出分布時 exclude = criterion-1（§1 第 1 條）')
    if r.get('modality') == 'other' and not _detail(r, 'modality'): p.append('modality other ⇒ modality_detail')
    if r.get('N_parent') and r.get('N') == 'single': p.append('N_parent 有值 ⇒ N 不是 single')
    rid = r.get('id') or ''
    if not r.get('N_parent') and (r.get('N') == 'inner' or (_OLD_SPLIT.search(rid) and r.get('N') in ('variant', 'parallel', 'outer'))):
        p.append('同篇第二列起（含 -2、-3 等編號；N 為 variant、parallel 或 outer）N_parent 記原 id；N = inner 時記外層 id（§1「N 與 N_parent 的記法」、§6 N_parent）')
    return p


def strict_checks(r, d=None):
    """draft5 mechanical rules that must be fixed (reported as ERROR by check_batch.py)."""
    p = []
    beh = _lst(r.get('behavior'))
    if 'other' in beh and not _detail(r, 'behavior'):
        p.append('behavior other ⇒ behavior_detail 必填（§6 behavior；使用者 2026-11-23 決定）')
    if 'none' in beh and len(beh) > 1:
        p.append('behavior none 只用於沒有指名行為，不與其他值並列（§6 behavior）')
    if r.get('exclude') not in (None, '', 'none') and not _detail(r, 'exclude'):
        p.append('exclude ≠ none ⇒ exclude_detail 必填（§6 exclude）')
    if r.get('U6_override') and not r.get('U6_override_reason'):
        p.append('U6 人工覆寫 ⇒ U6_override_reason 必填（§6 U6_override_reason、§2.3 第 3 步）')
    rid = r.get('id') or ''
    m = _SPLIT.search(rid)
    if m and int(m.group(1)) >= 2:
        base, npar = rid[:m.start()], r.get('N_parent')
        if r.get('N') == 'inner':
            # §1、§6 N_parent: an inner row records its outer row's id, which may itself be a split row of the same paper
            sm = _SPLIT.search(npar or '')
            same_paper = npar == base or (sm and npar[:sm.start()] == base and int(sm.group(1)) >= 2 and npar != rid)
            if not same_paper:
                p.append(f'N = inner 的拆列 N_parent 記外層 id（同篇的 {base} 或 {base}-sK，不是本列）（§1、§6 N_parent）')
        elif npar != base:
            p.append(f'拆列第二列起 N_parent 記原 id {base}（N = inner 時記外層 id）（§1、§6 N_parent）')
        if r.get('N') in (None, '', 'single'):
            p.append('拆列的列 N 記 variant 或 parallel（§1；巢狀記 outer／inner）')
    return p


# CODE_V6〈每一列要填的欄位〉: every coded field is filled (n/a, N/A or none where the field does not apply)
REQUIRED = ('U1', 'M1', 'M2', 'M3', 'R1', 'R1b', 'R2', 'R3_form', 'R3_producer', 'R5', 'pi1', 'pi2', 'pi3', 'period', 'U2', 'U3', 'U4', 'U5',
            'site', 'G1', 'modality', 'behavior', 'V1', 'V2', 'V3', 'O1', 'F1', 'N', 'realization', 'static_equivalent', 'edit_read',
            'gen_operator', 'remove_target', 'localize_only')
REQUIRED_EXCLUDED = ('U1', 'M2', 'exclude')   # exclude ≠ none (§1「不收的判定」(1)): other fields only when known
# exclude is a draft5 field: required for rows coded with the current codebook version; rows coded with an earlier
# version get the check_batch warning instead (their codebook_version already keeps them out of the draft5 statistics, §9)


def is_excluded(r):
    return r.get('exclude') not in (None, '', 'none')


def validate(r):
    """Enum validity (ENUMS + draft5 ADMIN_ENUMS), the uncertain list, and required fields (fewer for exclude ≠ none rows)."""
    p = []
    for k, (vals, multi) in C.ALL_ENUMS.items():
        v = r.get(k)
        if v in (None, ''):
            continue
        for x in (v if multi else [v]):
            if multi and not isinstance(v, list):
                p.append(f'{k} must be a list'); break
            if x not in vals:
                p.append(f'{k}: invalid value {x!r}')
    unc = r.get('uncertain')
    if unc not in (None, '', []):
        if not isinstance(unc, list):
            p.append('uncertain must be a list of field codes')
        else:
            bad = [x for x in unc if x not in C.UNCERTAIN_OK]
            if bad:
                p.append(f'uncertain: not a field code {bad!r}')
    req = REQUIRED_EXCLUDED if is_excluded(r) else REQUIRED + (('exclude',) if r.get('codebook_version') == C.VERSION else ())
    if r.get('exclude') == 'criterion-2' and r.get('M2') == []:   # 第八批決定 T02: criterion-2 rows with no direct write code M2 = []
        req = tuple(k for k in req if k != 'M2')
    for k in ('codebook_version',) + req:
        if r.get(k) in (None, '', []):
            p.append(f'{k} missing')
    return p


def derive(r):
    d = {}
    u6, rule = derive_u6(r)
    d['U6'], d['U6_rule'] = u6, rule
    mech, pm = derive_mech(r, u6)
    d['mech'] = mech
    d['mech2'] = derive_mech2(r, mech, u6)
    d['R4'] = derive_r4(r)
    d['D2'] = derive_d2(r)
    d['D3_read'], d['D3_write'] = derive_d3(r)
    pi3, prule, manual = derive_pi3(r)
    d['pi3'], d['pi3_rule'], d['pi3_manual'] = pi3, prule, manual
    rr = dict(r, pi3_derived=pi3)
    d['views'] = derive_views(rr, mech)
    d['closed'] = (pi3 == 'L2')
    d['pi3_functional'] = functional_pi3(r, pi3)
    d['warn'] = derive_warn(r, pi3, u6)
    d['B06'] = derive_b06(r)
    if r.get('G1') != 'efficiency':
        d['B06_status'] = 'not applicable'
    elif any(k in (r.get('uncertain') or []) for k in ('G1', 'R1', 'V1')) or not r.get('R1') or not r.get('V1'):
        d['B06_status'] = 'uncertain'
    else:
        d['B06_status'] = 'below threshold' if d['B06'] else 'passes threshold'

    d['problems'] = validate(r) + pm + checks(r, d) + strict_checks(r, d)
    return d


if __name__ == '__main__':
    import json
    rows = json.load(open(sys.argv[1], encoding='utf-8'))
    out = {x['id']: derive(x) for x in rows}
    json.dump(out, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    from collections import Counter
    print(Counter(v['mech'] for v in out.values()))
    print('rows with problems:', sum(1 for v in out.values() if v['problems']))
