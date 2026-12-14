"""由 NR-3 的结果 JSON 生成 paper/generated/nr_numbers.tex（只含 \\newcommand，宏名前缀 \\nr、只用字母）与
results/nr_numbers_map.json（每个宏的全精度值、显示格式、单位、来源文件与字段）。

只为 NR-3 新增的数字生成宏（初值诊断 N2、权重转折括区 N3、收敛与残差 N4、拟合误差 N5），
NR-5 为正文取整显示与补充 S6 收敛表追加的宏（括区的两位小数取整值 `...Apx`、`nrConvNzAllMaxRel` 等、`nrTdinnTolChange`），
NR-6 为补充 S3.1 的初值诊断表追加的宏（`nrICtab…`，六条轨迹各四个量），NR-7 为补充“隔离易感者回流”一节追加的宏（`nrRet…`：L、无回流 t→∞ 值、指数回流的终止时累计感染），NEW-4d 为成本结构定理追加的宏（`nrCost…`：r_cont、r̂、r = 1 的成本差）。既有数字经 N1 核对与显示一致，
不为统一格式改宏。科学记数的宏写成 a\\times10^{b}，须在数学模式中使用。本步不在稿件中 \\input 本文件。

运行：conda run --no-capture-output -n thesis python nr_audit/make_numbers.py
"""
import json
import math
import re

from audit_common import RESULTS, ROOT, dump
from audit_return_endpoint import validate_endpoint_sources

OUT_TEX = ROOT / 'paper' / 'generated' / 'nr_numbers.tex'
CONV = 'new4w/convergence.json'          # NEW-4w：西安 η = 0.001N 后的收敛核验（原 convergence.json 只读保留）
MACROS = []


def load(name):
    return json.loads((RESULTS / name).read_text(encoding='utf-8'))


def fixed(v, d):
    return f'{v:.{d}f}'


def sci(v, sig=2):
    if v == 0:
        return '0'
    e = int(math.floor(math.log10(abs(v))))
    m = v / 10 ** e
    ms = f'{m:.{sig - 1}f}'
    if float(ms) >= 10:
        e += 1
        ms = f'{m / 10:.{sig - 1}f}'
    return f'{ms}\\times10^{{{e}}}'


def sci_up(v, sig=2):
    """科学记数，向上取整到 sig 位有效数字（用于“不超过”的上界）。"""
    e = int(math.floor(math.log10(abs(v))))
    m = math.ceil(round(v / 10 ** (e - sig + 1), 9))
    ms_val = m / 10 ** (sig - 1)
    if ms_val >= 10:
        e += 1
        ms_val /= 10
    return f'{ms_val:.{sig - 1}f}\\times10^{{{e}}}'


def add(name, value, text, unit, src_file, field, meaning):
    assert re.fullmatch(r'nr[A-Za-z]+', name), name
    MACROS.append(dict(macro='\\' + name, value=value, display=text, unit=unit, source=f'nr_audit/results/{src_file}',
                       field=field, meaning=meaning))


def replace(name, value, text, unit, src_file, field, meaning):
    """NEW-4w：以新来源覆盖已登记的宏（宏名不变）。"""
    for m in MACROS:
        if m['macro'] == '\\' + name:
            m.update(value=value, display=text, unit=unit, source=f'nr_audit/results/{src_file}', field=field,
                     meaning=meaning)
            return
    raise KeyError(name)


def new4w_overrides():
    """NEW-4w（N33）：西安设计阈值改为 η = 0.001N 后依赖阈值的宏，取自 results/new4w/xian_theta001.json。"""
    src = 'new4w/xian_theta001.json'
    w = load(src)
    assert w['precheck']['ok'], 'xian_theta001.json 的预检未通过'
    ic = w['initial_condition']
    rows = {(r['law'], r['factor']): r for r in ic['rows']}
    for f, tag in ((0.1, 'Low'), (1.0, 'Fit'), (10.0, 'High')):
        r = rows[('q_only', f)]
        replace(f'nrICtOne{tag}', r['t1'], fixed(r['t1'], 2), 'd', src, f'initial_condition.rows[law=q_only,factor={f}].t1',
                f'西安（η = 0.001N）仅隔离控制的启动时刻 t1，I0 为拟合值的 {f:g} 倍')
        for law, lt in (('q_only', 'Q'), ('opt', 'O')):
            st = rows[(law, f)]
            for key, kt, d in (('t1', 'TOne', 2), ('dt', 'Dt', 4), ('J', 'J', 3), ('t_end', 'Tend', 2)):
                replace(f'nrICtab{lt}{tag}{kt}', st[key], fixed(st[key], d), 'd', src,
                        f'initial_condition.rows[law={law},factor={f}].{key}',
                        f'西安（η = 0.001N）固定人口初值诊断：{law}，I0 为拟合值的 {f:g} 倍，{key}')
    sh = ic['t1_max_abs_shift']
    replace('nrICtOneShift', sh, fixed(sh, 2), 'd', src, 'initial_condition.t1_max_abs_shift',
            'I0 改为 0.1 或 10 倍时 t1 的最大变化（η = 0.001N，两种控制相同）')
    mr = ic['max_abs_relative_change']
    for key, tag in (('S_star', 'Sstar'), ('dt', 'Dt'), ('J', 'J'), ('total_infections_to_clearance', 'Total')):
        replace(f'nrICMaxRel{tag}', mr[key], sci(mr[key]), '', src, f'initial_condition.max_abs_relative_change.{key}',
                f'六条轨迹中 {key} 相对拟合初值的最大相对变化（η = 0.001N）')
    bc = w['weights']['B_to_C']
    replace('nrWtXianBToCLo', bc['lo'], fixed(bc['lo'], 4), '', src, 'weights.B_to_C.lo',
            'xian（η = 0.001N）：结构由 B 变为 C 的 r 括区下端（宽度 < 1e-3）')
    replace('nrWtXianBToCHi', bc['hi'], fixed(bc['hi'], 4), '', src, 'weights.B_to_C.hi',
            'xian（η = 0.001N）：结构由 B 变为 C 的 r 括区上端（宽度 < 1e-3）')
    mid = 0.5 * (bc['lo'] + bc['hi'])
    replace('nrWtXianBToCApx', mid, fixed(mid, 2), '', src, 'mean(weights.B_to_C.lo, hi)',
            'xian（η = 0.001N）：结构由 B 变为 C 的 r 括区中点取两位小数（正文用语“约”）')
    g = w['weights']['r1']['gap_percent']
    replace('nrCostGapOneXian', g, fixed(g, 1), '%', src, 'weights.r1.gap_percent',
            'xian（η = 0.001N）：r = 1 时 100(1 - J_min/J_q-only)')


def new4w_return14():
    """NEW-4w（N33）：补充 S7 与第 8.3 节所用的 14 d 指数回流数值，取自 results/new4w/return14_summary.json（W5）。"""
    src = 'new4w/return14_summary.json'
    d = load(src)
    ctrls = (('Q', 'references.q_only', lambda c: c['references']['q_only'], '仅隔离控制'),
             ('O', 'optimization.cost.final_replay', lambda c: c['optimization']['cost']['final_replay'], '回流下的成本最优控制'),
             ('M', 'references.opt_noreturn', lambda c: c['references']['opt_noreturn'], '无回流成本最优律'),
             ('C', 'references.c_only', lambda c: c['references']['c_only'], '仅减少接触'))
    fmt = dict(base=dict(Dt=2, J=3, Inf=2, scale=1.0, unit='人'), xian=dict(Dt=1, J=2, Inf=4, scale=1e6, unit='10^6 人'))
    for case, tag in (('base', 'Base'), ('xian', 'Xian')):
        c, f = d['cases'][case], fmt[case]
        assert all(v.get('feasible') for v in c['references'].values())
        assert c['optimization']['cost']['final_replay']['feasible'] and c['optimization']['time']['final_replay']['feasible']
        q = c['references']['q_only']
        for ct, path, get, name in ctrls:
            r = get(c)
            add(f'nrRw{tag}{ct}Dt', r['duration'], fixed(r['duration'], f['Dt']), 'd', src, f'cases.{case}.{path}.duration',
                f'{case}，1/ω = 14 d：{name}的控制时长')
            add(f'nrRw{tag}{ct}J', r['J'], fixed(r['J'], f['J']), 'd', src, f'cases.{case}.{path}.J',
                f'{case}，1/ω = 14 d：{name}的成本 J（w_c = 1、w_q = 2）')
            add(f'nrRw{tag}{ct}Inf', r['C_Tcut'] / f['scale'], fixed(r['C_Tcut'] / f['scale'], f['Inf']), f['unit'], src,
                f'cases.{case}.{path}.C_Tcut', f'{case}，1/ω = 14 d：{name}计至 T_cut 的累计新增感染')
        a = c['answers']
        front = c['optimization']['cost']['final']['profile']['first_tau_below_0p99']
        add(f'nrRw{tag}FrontPct', 100 * front, fixed(100 * front, 0), '%', src,
            f'cases.{case}.optimization.cost.final.profile.first_tau_below_0p99',
            f'{case}：回流下成本最优控制 λ 首次低于 0.99 的控制期比例（仅隔离前段）')
        gap = a['Q3_cost']['gap_noreturn_law_percent']
        add(f'nrRw{tag}MigGapPct', gap, fixed(gap, 1), '%', src, f'cases.{case}.answers.Q3_cost.gap_noreturn_law_percent',
            f'{case}：沿用无回流成本最优律比回流下最低成本高出的百分比')
        L = c['L'] / f['scale']
        add(f'nrRw{tag}L', L, fixed(L, 0) if case == 'base' else fixed(L, 2), f['unit'], src, f'cases.{case}.L',
            f'{case}：U(0) - S_c')
        diff = 100 * (c['references']['c_only']['C_Tcut'] / q['C_Tcut'] - 1)
        add(f'nrRw{tag}DiffPct', diff, fixed(diff, 1) if case == 'base' else fixed(diff, 2), '%', src,
            f'cases.{case}.references.{{c_only,q_only}}.C_Tcut', f'{case}，1/ω = 14 d：仅减少接触比仅隔离控制多出的累计感染（%）')
        nr = d['noreturn'][case]['rows']
        diff0 = 100 * (nr['c_only']['total_to_clearance'] / nr['q_only']['total_to_clearance'] - 1)
        add(f'nrRw{tag}DiffPctNoret', diff0, fixed(diff0, 0), '%', src, f'noreturn.{case}.rows.{{c_only,q_only}}.total_to_clearance',
            f'{case}，无回流：仅减少接触比仅隔离控制多出的累计感染（%，计至清零）')
        dt0 = nr['q_only']['dt']
        add(f'nrRw{tag}QDtNoret', dt0, fixed(dt0, 2), 'd', src, f'noreturn.{case}.rows.q_only.dt',
            f'{case}，无回流：仅隔离控制的控制时长')
        us = [v['U_Tcut_over_Sc'] for v in c['references'].values()]
        us += [c['optimization'][o]['final_replay']['U_Tcut_over_Sc'] for o in ('time', 'cost')]
        assert max(us) < 1
        add(f'nrRw{tag}UMin', min(us), fixed(min(us), 2), '', src, f'cases.{case}.*.U_Tcut_over_Sc（最小）',
            f'{case}：各轨迹终止时 (S+S_q)/S_c 的最小值')
        add(f'nrRw{tag}UMax', max(us), fixed(max(us), 2), '', src, f'cases.{case}.*.U_Tcut_over_Sc（最大）',
            f'{case}：各轨迹终止时 (S+S_q)/S_c 的最大值')
        assert a['Q1_time_optimal_vs_q_only']['rel_diff'] < 1e-8 and a['Q1_time_optimal_vs_q_only']['c_only_slowest']
        assert all(v in ('satisfied', 'boundary_roundoff') for v in a['Q4_threshold'].values())


def new4am_readings():
    """NEW-4am（N41）：第 7.2 节新写出的两个西安读数，取自已登记的 results/new4w/xian_theta001.json，不新增计算。"""
    src = 'new4w/xian_theta001.json'
    w = load(src)
    assert w['precheck']['ok'], 'xian_theta001.json 的预检未通过'
    cut = 100 * w['region']['contact_line']
    assert abs(w['region']['contact_line'] - (1 - 1 / w['start']['z_star'])) < 1e-12
    add('nrXianCutContactPct', cut, fixed(cut, 1), '%', src, 'region.contact_line',
        'xian（η = 0.001N）：仅减少接触在启动时须把接触率降低的百分比，100(1 - S_c/S^*)')
    laws = w['laws']
    d_inf = (laws['c_only']['total_to_clearance'] - laws['q_only']['total_to_clearance']) / 1e6
    d_sq = (laws['q_only']['dSq'] - laws['c_only']['dSq']) / 1e6
    assert abs(d_inf - d_sq) < 1e-6, (d_inf, d_sq)   # 控制期每少一例感染就多隔离一名未感染者；启动前与退出后两者相同
    add('nrXianSingleDiffM', d_inf, fixed(d_inf, 2), '10^6 人', src,
        'laws.c_only.total_to_clearance - laws.q_only.total_to_clearance（= laws.q_only.dSq - laws.c_only.dSq）',
        'xian（η = 0.001N）：仅减少接触比仅隔离控制多出的总累计新增感染，也等于后者多隔离的未感染者人数')


def new4ap_readings():
    """NEW-4ap（N44）：第 7.2 节图 8(b)(c) 的剖面读数，取自 plot_new4ap_fig8.py 写出的 results/new4ap_fig8.json。"""
    src = 'new4ap_fig8.json'
    d = load(src)
    by = {r['r']: r for r in d['readings']}
    j4 = by[4.0]['jumps']
    assert len(j4) == 1 and j4[0]['kind'] == 'endpoint' and j4[0]['x_right'] == 1.0
    z4 = j4[0]['z']
    add('nrXianWtFourSwitch', z4, fixed(z4, 2), '', src, 'readings[r=4].jumps[0].z',
        'xian：r = 4 时仅隔离段结束（由仅隔离控制跳入两者并用）处的 S/S_c')
    cut4 = 100 * (1 - j4[0]['x_left'])
    add('nrXianWtFourCutPct', cut4, fixed(cut4, 0), '%', src, '100(1 - readings[r=4].jumps[0].x_left)',
        'xian：r = 4 时跳变后接触率比常规水平降低的百分比')
    r10 = by[10.0]
    assert not r10['quarantine_only_at_start'] and not r10['jumps']
    cut10 = 100 * (1 - r10['start_c_over_c0'])
    add('nrXianWtTenCutPct', cut10, fixed(cut10, 0), '%', src, '100(1 - readings[r=10].start_c_over_c0)',
        'xian：r = 10 时启动时接触率比常规水平降低的百分比（没有仅隔离段）')
    add('nrXianWtTenStartQ', r10['start_q'], fixed(r10['start_q'], 2), '', src, 'readings[r=10].start_q',
        'xian：r = 10 时启动时的隔离比例')


def new4bv_overrides():
    """NEW-4bv：西安设计阈值更新为 θ_max ≈ 0.1258%（陕西 2021 ICU 3.57/10 万，Delta 1.8%）后刷新依赖阈值的西安宏。"""
    src = 'new4bv/xian_theta_delta1p8.json'
    w = load(src)
    assert w['precheck']['ok'], 'xian_theta_delta1p8.json 的预检未通过'
    ic = w['initial_condition']
    rows = {(r['law'], r['factor']): r for r in ic['rows']}
    for f, tag in ((0.1, 'Low'), (1.0, 'Fit'), (10.0, 'High')):
        r = rows[('q_only', f)]
        replace(f'nrICtOne{tag}', r['t1'], fixed(r['t1'], 2), 'd', src, f'initial_condition.rows[law=q_only,factor={f}].t1',
                f'西安（θ_max ≈ 0.126%）仅隔离控制的启动时刻 t1，I0 为拟合值的 {f:g} 倍')
        for law, lt in (('q_only', 'Q'), ('opt', 'O')):
            st = rows[(law, f)]
            for key, kt, d in (('t1', 'TOne', 2), ('dt', 'Dt', 4), ('J', 'J', 3), ('t_end', 'Tend', 2)):
                replace(f'nrICtab{lt}{tag}{kt}', st[key], fixed(st[key], d), 'd', src,
                        f'initial_condition.rows[law={law},factor={f}].{key}',
                        f'西安（θ_max ≈ 0.126%）固定人口初值诊断：{law}，I0 为拟合值的 {f:g} 倍，{key}')
    sh = ic['t1_max_abs_shift']
    replace('nrICtOneShift', sh, fixed(sh, 2), 'd', src, 'initial_condition.t1_max_abs_shift',
            'I0 改为 0.1 或 10 倍时 t1 的最大变化（θ_max ≈ 0.126%，两种控制相同）')
    mr = ic['max_abs_relative_change']
    for key, tag in (('S_star', 'Sstar'), ('dt', 'Dt'), ('J', 'J'), ('total_infections_to_clearance', 'Total')):
        replace(f'nrICMaxRel{tag}', mr[key], sci(mr[key]), '', src, f'initial_condition.max_abs_relative_change.{key}',
                f'六条轨迹中 {key} 相对拟合初值的最大相对变化（θ_max ≈ 0.126%）')
    bc = w['weights']['B_to_C']
    replace('nrWtXianBToCLo', bc['lo'], fixed(bc['lo'], 4), '', src, 'weights.B_to_C.lo',
            'xian（θ_max ≈ 0.126%）：结构由 B 变为 C 的 r 括区下端（宽度 < 1e-3）')
    replace('nrWtXianBToCHi', bc['hi'], fixed(bc['hi'], 4), '', src, 'weights.B_to_C.hi',
            'xian（θ_max ≈ 0.126%）：结构由 B 变为 C 的 r 括区上端（宽度 < 1e-3）')
    mid = 0.5 * (bc['lo'] + bc['hi'])
    replace('nrWtXianBToCApx', mid, fixed(mid, 2), '', src, 'mean(weights.B_to_C.lo, hi)',
            'xian（θ_max ≈ 0.126%）：结构由 B 变为 C 的 r 括区中点取两位小数（正文用语“约”）')
    g = w['weights']['r1']['gap_percent']
    replace('nrCostGapOneXian', g, fixed(g, 1), '%', src, 'weights.r1.gap_percent',
            'xian（θ_max ≈ 0.126%）：r = 1 时 100(1 - J_min/J_q-only)')

    cut = 100 * w['region']['contact_line']
    assert abs(w['region']['contact_line'] - (1 - 1 / w['start']['z_star'])) < 1e-12
    replace('nrXianCutContactPct', cut, fixed(cut, 1), '%', src, 'region.contact_line',
            'xian（θ_max ≈ 0.126%）：仅减少接触在启动时须把接触率降低的百分比，100(1 - S_c/S^*)')
    laws = w['laws']
    d_inf = (laws['c_only']['total_to_clearance'] - laws['q_only']['total_to_clearance']) / 1e6
    d_sq = (laws['q_only']['dSq'] - laws['c_only']['dSq']) / 1e6
    assert abs(d_inf - d_sq) < 1e-6, (d_inf, d_sq)
    replace('nrXianSingleDiffM', d_inf, fixed(d_inf, 2), '10^6 人', src,
            'laws.c_only.total_to_clearance - laws.q_only.total_to_clearance',
            'xian（θ_max ≈ 0.126%）：仅减少接触比仅隔离控制多出的总累计新增感染，也等于后者多隔离的未感染者人数')

    ex = w['extra']
    replace('nrXianWtFourSwitch', ex['r4_jump_z'], fixed(ex['r4_jump_z'], 2), '', src, 'extra.r4_jump_z',
            'xian（θ_max ≈ 0.126%）：r = 4 时仅隔离段结束处的 S/S_c')
    replace('nrXianWtFourCutPct', ex['r4_jump_cut_pct'], fixed(ex['r4_jump_cut_pct'], 0), '%', src, 'extra.r4_jump_cut_pct',
            'xian（θ_max ≈ 0.126%）：r = 4 时跳变后接触率比常规水平降低的百分比')
    replace('nrXianWtTenCutPct', ex['r10_start_cut_pct'], fixed(ex['r10_start_cut_pct'], 0), '%', src, 'extra.r10_start_cut_pct',
            'xian（θ_max ≈ 0.126%）：r = 10 时启动时接触率比常规水平降低的百分比')
    replace('nrXianWtTenStartQ', ex['r10_start_q'], fixed(ex['r10_start_q'], 2), '', src, 'extra.r10_start_q',
            'xian（θ_max ≈ 0.126%）：r = 10 时启动时的隔离比例')

    # 14 天解除隔离西安项（base 仍保持原 new4w 不变）
    rsrc = 'new4bv/return14_summary.json'
    d = load(rsrc)
    c = d['cases']['xian']
    assert all(v.get('feasible') for v in c['references'].values())
    assert c['optimization']['cost']['final_replay']['feasible'] and c['optimization']['time']['final_replay']['feasible']
    ctrls = (('Q', 'references.q_only', lambda x: x['references']['q_only'], '仅隔离控制'),
             ('O', 'optimization.cost.final_replay', lambda x: x['optimization']['cost']['final_replay'], '回流下的成本最优控制'),
             ('M', 'references.opt_noreturn', lambda x: x['references']['opt_noreturn'], '无回流成本最优律'),
             ('C', 'references.c_only', lambda x: x['references']['c_only'], '仅减少接触'))
    for ct, path, get, name in ctrls:
        r = get(c)
        replace(f'nrRwXian{ct}Dt', r['duration'], fixed(r['duration'], 1), 'd', rsrc, f'cases.xian.{path}.duration',
                f'xian（θ_max ≈ 0.126%），1/ω = 14 d：{name}的控制时长')
        replace(f'nrRwXian{ct}J', r['J'], fixed(r['J'], 2), 'd', rsrc, f'cases.xian.{path}.J',
                f'xian（θ_max ≈ 0.126%），1/ω = 14 d：{name}的成本 J（w_c = 1、w_q = 2）')
        replace(f'nrRwXian{ct}Inf', r['C_Tcut'] / 1e6, fixed(r['C_Tcut'] / 1e6, 4), '10^6 人', rsrc,
                f'cases.xian.{path}.C_Tcut', f'xian（θ_max ≈ 0.126%），1/ω = 14 d：{name}计至 T_cut 的累计新增感染')
    a = c['answers']
    front = c['optimization']['cost']['final']['profile']['first_tau_below_0p99']
    replace('nrRwXianFrontPct', 100 * front, fixed(100 * front, 0), '%', rsrc,
            'cases.xian.optimization.cost.final.profile.first_tau_below_0p99',
            'xian（θ_max ≈ 0.126%）：回流下成本最优控制 λ 首次低于 0.99 的控制期比例（仅隔离前段）')
    gap = a['Q3_cost']['gap_noreturn_law_percent']
    replace('nrRwXianMigGapPct', gap, fixed(gap, 1), '%', rsrc, 'cases.xian.answers.Q3_cost.gap_noreturn_law_percent',
            'xian（θ_max ≈ 0.126%）：沿用无回流成本最优律比回流下最低成本高出的百分比')
    L = c['L'] / 1e6
    replace('nrRwXianL', L, fixed(L, 2), '10^6 人', rsrc, 'cases.xian.L', 'xian：U(0) - S_c')
    q = c['references']['q_only']
    diff = 100 * (c['references']['c_only']['C_Tcut'] / q['C_Tcut'] - 1)
    replace('nrRwXianDiffPct', diff, fixed(diff, 2), '%', rsrc,
            'cases.xian.references.{c_only,q_only}.C_Tcut', 'xian（θ_max ≈ 0.126%），1/ω = 14 d：仅减少接触比仅隔离控制多出的累计感染（%）')
    nr = d['noreturn']['xian']['rows']
    diff0 = 100 * (nr['c_only']['total_to_clearance'] / nr['q_only']['total_to_clearance'] - 1)
    replace('nrRwXianDiffPctNoret', diff0, fixed(diff0, 0), '%', rsrc, 'noreturn.xian.rows.{c_only,q_only}.total_to_clearance',
            'xian（θ_max ≈ 0.126%），无回流：仅减少接触比仅隔离控制多出的累计感染（%，计至清零）')
    dt0 = nr['q_only']['dt']
    replace('nrRwXianQDtNoret', dt0, fixed(dt0, 2), 'd', rsrc, 'noreturn.xian.rows.q_only.dt',
            'xian（θ_max ≈ 0.126%），无回流：仅隔离控制的控制时长')
    us = [v['U_Tcut_over_Sc'] for v in c['references'].values()]
    us += [c['optimization'][o]['final_replay']['U_Tcut_over_Sc'] for o in ('time', 'cost')]
    assert max(us) < 1
    replace('nrRwXianUMin', min(us), fixed(min(us), 2), '', rsrc, 'cases.xian.*.U_Tcut_over_Sc（最小）',
            'xian（θ_max ≈ 0.126%）：各轨迹终止时 (S+S_q)/S_c 的最小值')
    replace('nrRwXianUMax', max(us), fixed(max(us), 2), '', rsrc, 'cases.xian.*.U_Tcut_over_Sc（最大）',
            'xian（θ_max ≈ 0.126%）：各轨迹终止时 (S+S_q)/S_c 的最大值')
    assert a['Q1_time_optimal_vs_q_only']['rel_diff'] < 1e-8 and a['Q1_time_optimal_vs_q_only']['c_only_slowest']
    assert all(v in ('satisfied', 'boundary_roundoff') for v in a['Q4_threshold'].values())


def main():
    ic = load('initial_condition.json')
    rows = {(r['law'], r['factor']): r for r in ic['rows']}
    for f, tag in ((0.1, 'Low'), (1.0, 'Fit'), (10.0, 'High')):
        r = rows[('q_only', f)]
        add(f'nrICtOne{tag}', r['state']['t1'], fixed(r['state']['t1'], 2), 'd', 'initial_condition.json',
            f'rows[law=q_only,factor={f}].state.t1', f'西安仅隔离控制的启动时刻 t1，I0 为拟合值的 {f:g} 倍')
    sh = max(abs(r['change_vs_fit']['t1_abs_days']) for r in ic['rows'])
    add('nrICtOneShift', sh, fixed(sh, 2), 'd', 'initial_condition.json', 'max |rows[].change_vs_fit.t1_abs_days|',
        'I0 改为 0.1 或 10 倍时 t1 的最大变化（两种控制相同）')
    span = ic['max_abs_relative_change']
    for key, tag in (('S_star', 'Sstar'), ('dt', 'Dt'), ('J', 'J')):
        v = max(span[l][key] for l in span)
        add(f'nrICMaxRel{tag}', v, sci(v), '', 'initial_condition.json', f'max over laws of max_abs_relative_change[*].{key}',
            f'六条轨迹中 {key} 相对拟合初值的最大相对变化')
    v = max(span[l]['total_infections_to_clearance'] for l in span)
    add('nrICMaxRelTotal', v, sci(v), '', 'initial_condition.json',
        'max over laws of max_abs_relative_change[*].total_infections_to_clearance', '六条轨迹中计至清零的总累计新增感染的最大相对变化')

    # NR-6：六条固定人口初值诊断的表（补充 S3.1）：t1、Δt、J、清零时间
    for law, lt in (('q_only', 'Q'), ('opt', 'O')):
        for f, tag in ((0.1, 'Low'), (1.0, 'Fit'), (10.0, 'High')):
            st = rows[(law, f)]['state']
            for key, kt, d, unit in (('t1', 'TOne', 2, 'd'), ('dt', 'Dt', 4, 'd'), ('J', 'J', 3, 'd'), ('t_end', 'Tend', 2, 'd')):
                add(f'nrICtab{lt}{tag}{kt}', st[key], fixed(st[key], d), unit, 'initial_condition.json',
                    f'rows[law={law},factor={f}].state.{key}', f'西安固定人口初值诊断表：{law}，I0 为拟合值的 {f:g} 倍，{key}')

    fit = load('fit_reconstruction.json')['at_fit_I0']
    for key, tag in (('community_new', 'CommNew'), ('quarantine_new', 'QuarNew'), ('community_cum', 'CommCum'),
                     ('quarantine_cum', 'QuarCum')):
        add(f'nrFitMse{tag}', fit['mse'][key], fixed(fit['mse'][key], 2), '例²', 'fit_reconstruction.json',
            f'at_fit_I0.mse.{key}', f'拟合初值下 {key} 的均方误差')
    add('nrFitObjective', fit['objective'], fixed(fit['objective'], 2), '例²', 'fit_reconstruction.json',
        'at_fit_I0.objective', '四项均方误差之和（拟合准则）')

    wb = load('weight_brackets.json')['cases']
    code = {'A': 'A', "A'": 'Ap', 'B': 'B', 'C': 'C', '?': 'Q'}
    for case, res in wb.items():
        cname = case.capitalize()
        for c in res['changes']:
            for b in c['brackets']:
                if b['status'] != 'resolved':
                    continue
                base = f"nrWt{cname}{code[b['from_']]}To{code[b['to']]}"
                for end in ('lo', 'hi'):
                    add(base + end.capitalize(), b[end], fixed(b[end], 4), '', 'weight_brackets.json',
                        f"cases.{case}.changes[grid {c['grid'][1]:.6f}–{c['grid'][2]:.6f}].brackets[{b['from_']}->{b['to']}].{end}",
                        f"{case}：结构由 {b['from_']} 变为 {b['to']} 的 r 括区{'下' if end == 'lo' else '上'}端（宽度 < 1e-3，所检验网格上）")
                mid = 0.5 * (b['lo'] + b['hi'])
                rd = round(mid, 2)
                assert b['lo'] - 0.005 <= rd <= b['hi'] + 0.005, (case, b)
                add(base + 'Apx', rd, fixed(rd, 2), '', 'weight_brackets.json',
                    f"cases.{case}.changes[grid {c['grid'][1]:.6f}–{c['grid'][2]:.6f}].brackets[{b['from_']}->{b['to']}].(lo+hi)/2 取两位小数",
                    f"{case}：结构由 {b['from_']} 变为 {b['to']} 的 r 括区中点取两位小数（正文用语“约”，不是括区端点）")

    cv = load(CONV)
    # NEW-4ap（N44）：稿件删去能力约束后，收敛宏只统计仍在稿中的轨迹，不计两组能力代表点（kind=cap、capacity=true 的行）；
    # 结果文件本身不改。去掉后 nrConvPlateauMax、nrConvExitMax 变小，其余收敛宏不变。
    cv['control_grid'] = [r for r in cv['control_grid'] if r['kind'] != 'cap']
    cv['state_grid'] = [r for r in cv['state_grid'] if r['kind'] != 'cap']
    cv['tolerance_tiers'] = [r for r in cv['tolerance_tiers'] if not r['capacity']]
    # NEW-4at（N48）：显式控制族删去后，也不计两组参数的 alpha = 0.5（law=alpha 的行）；结果文件不改。
    # 去掉后 nrConvTolMaxRel 由 3e-12 变为 2e-12，其余收敛宏不变。
    cv['tolerance_tiers'] = [r for r in cv['tolerance_tiers'] if r['law'] != 'alpha']
    assert len(cv['control_grid']) == len(cv['state_grid']) == 10
    tol = max(max(r['max_rel_change_vs_base'].values()) for r in cv['tolerance_tiers'] if r['law'] not in ('tdinn', 'routine'))
    add('nrConvTolMaxRel', tol, sci(tol, 1), '', CONV, 'max tolerance_tiers[阈值策略].max_rel_change_vs_base',
        '积分容差三档间核心量的最大相对变化（阈值策略的全部轨迹）')
    nz = max(max(r['vs_8001']['4001']['dt_rel'], r['vs_8001']['4001']['J_rel']) for r in cv['state_grid'])
    add('nrConvNzMaxRel', nz, sci(nz, 1), '', CONV, 'max state_grid[].vs_8001[4001].{dt_rel,J_rel}',
        'N_z = 4001 与 8001 的 Δt、J 最大相对差')
    gap = max(max(r['max_gap_rel'].values()) for r in cv['control_grid'])
    add('nrConvNxMaxGap', gap, sci(gap, 1), '', CONV, 'max control_grid[].max_gap_rel',
        '控制网格上网格值低于根法值的最大相对量')
    for case, tag in (('base', 'Base'), ('xian', 'Xian')):
        r = next(r for r in cv['tolerance_tiers'] if r['case'] == case and r['law'] == 'q_only' and not r['capacity'])
        v = r['residuals']['base']['plateau_abs_dev']
        add(f'nrPlateauDev{tag}', v, sci(v), '人', CONV,
            f'tolerance_tiers[{case},q_only].residuals.base.plateau_abs_dev', f'{case} 仅隔离控制开环完整方程阈值控制期的 max|I-η|（基准档）')
    nzall = max(max(r['vs_8001'][k]['dt_rel'], r['vs_8001'][k]['J_rel']) for r in cv['state_grid'] for k in ('1001', '2001', '4001'))
    add('nrConvNzAllMaxRel', nzall, sci_up(nzall), '', CONV, 'max state_grid[].vs_8001[1001,2001,4001].{dt_rel,J_rel}',
        'N_z = 1001、2001、4001 与 8001 的 Δt、J 最大相对差')
    nzq = max(max(abs(r['values']['8001']['dt'] - r['values']['8001']['dt_quad']) / abs(r['values']['8001']['dt_quad']),
                  abs(r['values']['8001']['J'] - r['values']['8001']['J_quad']) / abs(r['values']['8001']['J_quad']))
              for r in cv['state_grid'])
    add('nrConvNzQuadMaxRel', nzq, sci_up(nzq), '', CONV, 'max state_grid[].values[8001] 与 quad 的 Δt、J 相对差',
        'N_z = 8001 的 Simpson 与分段 quad 的 Δt、J 最大相对差')
    thr = [r for r in cv['tolerance_tiers'] if r['law'] not in ('tdinn', 'routine')]
    pl = max(t['plateau_abs_dev'] for r in thr for t in r['residuals'].values())
    add('nrConvPlateauMax', pl, sci_up(pl), '人', CONV, 'max tolerance_tiers[阈值策略].residuals[*].plateau_abs_dev',
        '积分容差三档下阈值控制期 max|I-η| 的最大值')
    ex = max(abs(t['exit_S_error']) for r in thr for t in r['residuals'].values())
    add('nrConvExitMax', ex, sci_up(ex), '人', CONV, 'max |tolerance_tiers[阈值策略].residuals[*].exit_S_error|',
        '积分容差三档下退出时刻 S 与 S_c 之差的最大值')
    ms = max(t['mass_residual_persons'] for r in cv['tolerance_tiers'] for t in r['residuals'].values())
    add('nrConvMassMax', ms, sci_up(ms), '人', CONV, 'max tolerance_tiers[].residuals[*].mass_residual_persons',
        '积分容差三档下人口守恒残差的最大值（含常规控制与 TDINN）')
    reg = load('regression.json')
    tv = reg['old_implementation_numbers']['S6_tdinn_tolerance']['nr_audit']
    add('nrTdinnTolChange', tv, sci_up(tv), '人', 'regression.json', 'old_implementation_numbers.S6_tdinn_tolerance.nr_audit',
        '本模块收紧容差并把最大步长减半后，TDINN 总累计新增感染（清零时间）的变化')
    idr = max(max(t['identity_residual_rel'] for t in r['residuals'].values()) for r in cv['tolerance_tiers'])
    add('nrIdentityMaxRel', idr, sci(idr, 1), '', CONV, 'max tolerance_tiers[].residuals[*].identity_residual_rel',
        '累计新增感染恒等式残差/初始易感者总数的最大值')

    # NR-7（G-N3 方案 B）：补充材料“隔离易感者回流”一节的数字。
    # 无回流 t→∞ 值、L 与计至清零值来自本模块的独立复核（noreturn_inf_crosscheck.json）；
    # 指数回流的终止时累计感染自回流分支固定提交导入（return_import.json，不重算）。西安的人数以 10^6 人为单位。
    cc = load('noreturn_inf_crosscheck.json')
    crow = {(r['case'], r['law']): r for r in cc['rows']}
    for case, tag, scale, dec in (('base', 'Base', 1.0, 2), ('xian', 'Xian', 1e6, 4)):
        L0 = crow[(case, 'q_only')]['L']
        add(f'nrRetL{tag}', L0 / scale, fixed(L0 / scale, dec), '人' if scale == 1 else '10^6 人', 'noreturn_inf_crosscheck.json',
            f'rows[case={case}].L', f'{case}：L = U(0) − S_c = S_0 + S_q(0) − S_c')
        for law, lt in (('q_only', 'Q'), ('alpha', 'A'), ('opt', 'O'), ('c_only', 'C')):
            r = crow[(case, law)]
            add(f'nrRetCinf{tag}{lt}', r['C_inf'] / scale, fixed(r['C_inf'] / scale, dec), '人' if scale == 1 else '10^6 人',
                'noreturn_inf_crosscheck.json', f'rows[case={case},law={law}].C_inf',
                f'{case}：无回流（ω=0）{law} 的 t→∞ 累计新增感染 C_π(0)')
            if law in ('q_only', 'opt', 'c_only'):
                add(f'nrRetClr{tag}{lt}', r['C_to_clearance'] / scale, fixed(r['C_to_clearance'] / scale, 1 if scale == 1 else 4),
                    '人' if scale == 1 else '10^6 人', 'noreturn_inf_crosscheck.json', f'rows[case={case},law={law}].C_to_clearance',
                    f'{case}：无回流 {law} 计至清零时间的累计新增感染（表 2）')
    ri = load('return_import.json')
    for case, tag, scale, dec in (('base', 'Base', 1.0, 2), ('xian', 'Xian', 1e6, 4)):
        for s, st in ((7, 'Seven'), (14, 'Fourteen'), (30, 'Thirty')):
            for law, lt in (('q_only', 'Q'), ('opt_noreturn', 'M'), ('c_only', 'C')):
                v = ri['runs'][f'{case}|{s}|{law}']['C_term']
                add(f'nrRetTerm{tag}{st}{lt}', v / scale, fixed(v / scale, dec), '人' if scale == 1 else '10^6 人',
                    'return_import.json', f'runs[{case}|{s}|{law}].C_term',
                    f'{case}：指数回流 1/ω={s} d，{law}，终止时（退出后首次 I<1）累计新增感染；来源见 source')

    # NEW-2：新增的解析尾界在数值终点上求值；原表值保持。
    ep = validate_endpoint_sources(load('new_return_endpoint.json'))
    for case, tag in (('base', 'Base'), ('xian', 'Xian')):
        for stay, st in ((7, 'Seven'), (14, 'Fourteen'), (30, 'Thirty')):
            row = ep['groups'][case][str(stay)]
            add(f'nrRetTail{tag}{st}', row['B_max_persons'], row['B_display_up'], '人',
                'new_return_endpoint.json', f'groups.{case}.{stay}.B_max_persons',
                f'{case}：平均停留{stay}d三控制的最大剩余感染上界，显示向上取整')
    tol = ep['solver_tolerance_max_rel_tight']
    # 数字源统一由派生审计JSON记录，避免映射指向旧全文宏。
    add('nrRetSolverTolRel', tol, sci_up(tol), '', 'new_return_endpoint.json',
        'solver_tolerance_max_rel_tight', '固定来源54条容差对照中收紧后的核心量最大相对变化')

    # NEW-4d：成本结构定理入稿的闭式阈值与 r = 1 的成本差（audit_cost_structure.py）。
    cs = load('new4d_cost_structure.json')
    assert cs['all_checks_ok'], 'new4d_cost_structure.json 未全部通过'
    for case, tag in (('base', 'Base'), ('xian', 'Xian')):
        o = cs['cases'][case]
        add(f'nrCostRcont{tag}', o['r_cont'], fixed(o['r_cont'], 4), '', 'new4d_cost_structure.json',
            f'cases.{case}.r_cont', f'{case}：连续结构定理的权重界 r_cont(b) = 16/(b+sqrt(b^2-8b+8))^2')
        add(f'nrCostRhat{tag}', o['r_hat'], fixed(o['r_hat'], 4), '', 'new4d_cost_structure.json',
            f'cases.{case}.r_hat', f'{case}：前段仅隔离控制全局最优的权重界 r̂(b) = (S_sw/(S_sw-S_c))^2')
        add(f'nrCostGapOne{tag}', o['r1']['gap_percent'], fixed(o['r1']['gap_percent'], 1), '%',
            'new4d_cost_structure.json', f'cases.{case}.r1.gap_percent',
            f'{case}：r = 1 时 100(1 - J_min/J_q-only)，即成本最优控制比仅隔离控制低的百分比')

    new4w_overrides()
    new4w_return14()
    new4am_readings()
    new4ap_readings()
    new4bv_overrides()

    # 宏名不得与稿件中已有的定义重名
    existing = set()
    for f in list((ROOT / 'paper').glob('*.tex')) + list((ROOT / 'paper').glob('*/*.tex')) + list((ROOT / 'paper').glob('*.cls')):
        if f.resolve() == OUT_TEX.resolve():
            continue
        existing |= set(re.findall(r'\\(?:newcommand|def|renewcommand)\s*\{?\\([A-Za-z]+)', f.read_text(encoding='utf-8', errors='ignore')))
    clash = [m['macro'] for m in MACROS if m['macro'][1:] in existing]
    assert not clash, clash
    assert len({m['macro'] for m in MACROS}) == len(MACROS)
    OUT_TEX.parent.mkdir(parents=True, exist_ok=True)
    lines = ['% 由 nr_audit/make_numbers.py 生成，勿手改。字段映射见 nr_audit/results/nr_numbers_map.json。',
             '% 含 \\times 的宏须在数学模式中使用。']
    lines += [f"\\newcommand{{{m['macro']}}}{{{m['display']}}}  % {m['meaning']}" for m in MACROS]
    OUT_TEX.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    dump('nr_numbers_map.json', dict(tex='paper/generated/nr_numbers.tex', n_macros=len(MACROS), macros=MACROS))
    # NEW-4w（N33）：宏文件经授权更新后的内容身份，供 test_new4h_text_identity 作为基线（NEW-4g 基线只读保留）
    from text_identity import content_sha256
    raw = OUT_TEX.read_bytes()
    (RESULTS / 'new4w').mkdir(parents=True, exist_ok=True)
    (RESULTS / 'new4w' / 'macros_identity.json').write_text(json.dumps(dict(
        path='paper/generated/nr_numbers.tex', raw_sha256=__import__('hashlib').sha256(raw).hexdigest(),
        content_sha256=content_sha256(raw), policy='sha256(bytes.replace(CRLF, LF)); preserve all other bytes',
        authorization='AGENTS.md N33（NEW-4w）；N41（NEW-4am）追加两个宏；N44（NEW-4ap）追加四个宏，收敛宏不再计入能力代表点；N48（NEW-4at）收敛宏不再计入显式族 alpha = 0.5', n_macros=len(MACROS)), ensure_ascii=False, indent=1),
        encoding='utf-8', newline='\n')
    print(f'写出 {OUT_TEX.relative_to(ROOT)}：{len(MACROS)} 个宏')


if __name__ == '__main__':
    main()
