"""五地区参数情景的阈值控制结构对照实验（基于 He 等 2023 表 1、表 3 参数）。

本脚本为独立实验入口，不修改既有核验结果或论文源码；复用了 nr_audit 中的既有精确求解器
（params、allocation、state_integrals），对海南、西安、广州、扬州、新疆五组参数进行：
1. 最佳拟合参数下的结构阈值（b、S_sw/S_c、r_*、r_hat）、启动状态（S*/S_c）与内部拐点（定理 3.4）计算；
2. 共同权重 r = 2.63 下的切换与跳变位置精确求解（根法 + 闭式/等值残差 + 网格交叉核对）；
3. 仅隔离前段消失的临界权重比及 r = 5 下的起始控制措施计算；
4. 候选隔离函数（q_1, q_2, q_3）及初始感染比例（I_0/N）的敏感性核查；
5. 西安统一初值（I_0/N = 1e-10）与现稿拟合初值（I_0 ≈ 1.00659e-3, N = 13163000）的一致性核对。

运行：
    E:/anaconda/envs/thesis/python.exe nr_audit/multi_region_experiment/run_multi_region.py
输出：
    同目录下 results.json 与 results_summary.md。
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

THIS_DIR = Path(__file__).resolve().parent
NR_AUDIT_DIR = THIS_DIR.parent
if str(NR_AUDIT_DIR) not in sys.path:
    sys.path.insert(0, str(NR_AUDIT_DIR))

import allocation as AL
import params as PR
import state_integrals as SI

# ---------------------------------------------------------------- 参数表（He 等 2023 表 1、表 3）
# 各地区最佳组合见 He 等 2023 第 16 页：
#   海南: (c3, q3), 西安: (c2, q2), 广州: (c3, q2), 扬州: (c3, q2), 新疆: (c2, q1)
HE_REGIONS = [
    dict(
        key='hainan',
        cn='海南',
        best_pair=('c3', 'q3'),
        data_note='含不完整分类数据（54 d 总新增，其中 23 d 有两类明细）',
        beta=0.1281,
        gamma=0.2830,
        delta_q=0.2737,
        c0_all=dict(c1=10.3253, c2=9.0234, c3=10.0992),
        q0_all=dict(q1=0.2020, q2=0.2854, q3=0.2483),
    ),
    dict(
        key='xian',
        cn='西安',
        best_pair=('c2', 'q2'),
        data_note='完整双源分类数据（40 d 观测窗口）',
        beta=0.1498,
        gamma=0.2953,
        delta_q=0.3531,
        c0_all=dict(c1=14.6054, c2=12.8872, c3=15.2903),
        q0_all=dict(q1=0.2299, q2=0.3230, q3=0.3070),
    ),
    dict(
        key='guangzhou',
        cn='广州',
        best_pair=('c3', 'q2'),
        data_note='完整双源分类数据（29 d 观测窗口）',
        beta=0.1893,
        gamma=0.2337,
        delta_q=0.2507,
        c0_all=dict(c1=12.7988, c2=10.0039, c3=10.8316),
        q0_all=dict(q1=0.2912, q2=0.4199, q3=0.3870),
    ),
    dict(
        key='yangzhou',
        cn='扬州',
        best_pair=('c3', 'q2'),
        data_note='完整双源分类数据（30 d 观测窗口）',
        beta=0.1493,
        gamma=0.2994,
        delta_q=0.1950,
        c0_all=dict(c1=14.2205, c2=11.7293, c3=13.2506),
        q0_all=dict(q1=0.3383, q2=0.4416, q3=0.3972),
    ),
    dict(
        key='xinjiang',
        cn='新疆',
        best_pair=('c2', 'q1'),
        data_note='含不完整分类数据（54 d 总新增，其中 24 d 有两类明细）',
        beta=0.1977,
        gamma=0.1773,
        delta_q=0.3519,
        c0_all=dict(c1=14.5078, c2=13.0733, c3=14.5899),
        q0_all=dict(q1=0.7210, q2=0.7219, q3=0.7149),
    ),
]

THETA_COMMON = 0.001
I0_FRAC_COMMON = 1e-10
R_SWITCH = 2.63
R_START = 5.0


# ---------------------------------------------------------------- 闭式理论量
def z_sw_formula(b):
    return 0.5 * (3.0 + math.sqrt(9.0 - 8.0 * b))


def r_star_formula(b):
    return 16.0 / (b + math.sqrt(b * b - 8.0 * b + 8.0)) ** 2


def r_hat_formula(b):
    t = z_sw_formula(b)
    return (t / (t - 1.0)) ** 2


def zeta_j_formula(b, r):
    return 2.0 * (b + (1.0 - b) * math.sqrt(r))


def tie_roots_formula(b, r):
    zj = zeta_j_formula(b, r)
    k = math.sqrt(r) * zj
    if k <= 4.0:
        return None
    d = math.sqrt(k * (k - 4.0))
    return 0.5 * (k - d), 0.5 * (k + d)


def make_params(reg, c_key=None, q_key=None, theta=THETA_COMMON, i0_frac=I0_FRAC_COMMON, N=1.0):
    ck = reg['best_pair'][0] if c_key is None else c_key
    qk = reg['best_pair'][1] if q_key is None else q_key
    i0 = i0_frac * N
    return PR.Params(
        name=f"{reg['key']}_{ck}_{qk}",
        N=N,
        S0=N - i0,
        I0=i0,
        beta=reg['beta'],
        gamma=reg['gamma'],
        delta_q=reg['delta_q'],
        c0=reg['c0_all'][ck],
        q0=reg['q0_all'][qk],
        eta=theta * N,
        wc=1.0,
        wq=2.0,
    )


def find_zeta0(b, r):
    """对 r >= r_hat，精确求解使仅隔离控制（p = zeta）与内部最优值并列的跳变状态 zeta_0。"""
    rh = r_hat_formula(b)
    t = z_sw_formula(b)
    if r < rh - 1e-15:
        return None
    if abs(r - rh) <= 1e-15:
        return t

    def gap(z):
        # >0 表示内部最小点严格优于右端点 p = z；<0 表示右端点严格优于所有内部点
        x_star, v_star, _ = AL.argmin_state(float(z), b, 1.0, float(r))
        v_end = AL.objective_x(1.0, float(z), b, 1.0, float(r))
        return v_end - v_star

    lo = max(t, b + r * (1.0 - b))
    # 确保 lo 处右端点不是严格全局最优（必要时向左微退），hi 处右端点严格最优
    while gap(lo) <= 0.0 and lo > t:
        lo = 0.5 * (lo + t)
    hi = max(lo * 1.1, b + r * (1.0 - b) + 1.0)
    while gap(hi) > 0.0:
        hi = lo + 2.0 * (hi - lo)

    # 二分至 1e-14 相对精度（gap 在 zeta_0 右侧恒为 0，不能直接 brentq）
    while hi - lo > 1e-14 * hi:
        mid = 0.5 * (lo + hi)
        if gap(mid) > 0.0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def find_r_front_vanish(b, z_star):
    """在固定启动状态 z_star = S*/S_c 下，精确求仅隔离前段消失的临界权重比 r_dis。
    若 z_star <= z_sw，任意正权重下均无仅隔离段，返回 0.0。
    """
    t = z_sw_formula(b)
    if z_star <= t:
        return 0.0
    rh = r_hat_formula(b)
    upper = (z_star - b) / (1.0 - b)  # 补充材料 S3.2 显式上界

    def is_q_only(r):
        x_star, v_star, info = AL.argmin_state(float(z_star), b, 1.0, float(r))
        v_end = AL.objective_x(1.0, float(z_star), b, 1.0, float(r))
        return info['label'] == 'hi' or abs(x_star - 1.0) < 1e-12 or v_end <= v_star

    assert is_q_only(rh), f"Expected q-only at r_hat={rh} for z*={z_star} > z_sw={t}"
    assert not is_q_only(upper), f"Expected interior optimal at theoretical upper bound {upper}"

    lo, hi = rh, upper
    while hi - lo > 1e-13 * hi:
        mid = 0.5 * (lo + hi)
        if is_q_only(mid):
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def analyze_weight(P, z_star, r):
    """分析给定参数与权重 r 下，[1, z_star] 上的结构断点、跳变两侧值、起始状态与网格核对。"""
    b = P.z_bar
    t = z_sw_formula(b)
    rs = r_star_formula(b)
    rh = r_hat_formula(b)

    law = AL.make_law_opt(P, wc=1.0, wq=r)

    def poly_at_end(z, end):
        x_e = 1.0 if end == 'hi' else 1.0 / z
        return float(np.polyval(AL.stationary_poly_x(z, b, 1.0, r), x_e))

    scan = AL.scan_structure(law.full, 1.0, z_star, N_z=2001, poly_at_end=poly_at_end)
    bps = scan['breakpoints']

    # 启动状态处的最优控制
    x_start, v_start, info_start = law.full(z_star)
    uc_start = 1.0 - x_start
    q_start = 1.0 - (1.0 - P.q0) / (x_start * z_star)
    has_q_only_front = bool(info_start['label'] == 'hi' and abs(x_start - 1.0) < 1e-10)

    # 理论预期与精确验证
    theory = {}
    if r <= rs:
        regime = 'continuous'
        theory['z_sw'] = t
        theory['switch_inside_trajectory'] = bool(z_star > t)
    elif r < rh:
        regime = 'continuous_then_internal_jump'
        zj = zeta_j_formula(b, r)
        pm, pp = tie_roots_formula(b, r)
        theory.update(
            z_sw=t,
            zeta_j=zj,
            p_minus=pm,
            p_plus=pp,
            x_left=pm / zj,
            x_right=pp / zj,
            uc_left=1.0 - pm / zj,
            uc_right=1.0 - pp / zj,
            q_left=1.0 - (1.0 - P.q0) / pm,
            q_right=1.0 - (1.0 - P.q0) / pp,
            jump_inside_trajectory=bool(z_star > zj),
            switch_inside_trajectory=bool(z_star > t),
        )
    else:
        regime = 'direct_jump_from_q_only'
        z0 = find_zeta0(b, r)
        # 在 z0 两侧极近处读取左右极限
        xl, vl, _ = AL.argmin_state(z0 * (1.0 - 1e-11), b, 1.0, r)
        xr, vr, _ = AL.argmin_state(z0 * (1.0 + 1e-11), b, 1.0, r)
        v_end_z0 = AL.objective_x(1.0, z0, b, 1.0, r)
        v_int_z0 = AL.objective_x(xl, z0, b, 1.0, r)
        theory.update(
            zeta_0=z0,
            tie_rel_gap=abs(v_end_z0 - v_int_z0) / v_end_z0,
            x_left=xl,
            x_right=xr,
            uc_left=1.0 - xl,
            uc_right=1.0 - xr,
            q_left=1.0 - (1.0 - P.q0) / (xl * z0),
            q_right=1.0 - (1.0 - P.q0) / (xr * z0),
            jump_inside_trajectory=bool(z_star > z0),
        )

    # 在若干代表状态上用网格交叉核对根法
    probe_zs = sorted(set([1.05, 0.5 * (1.0 + z_star), z_star] + [bp['z'] * 0.99 for bp in bps] + [bp['z'] * 1.01 for bp in bps if bp['z'] * 1.01 < z_star]))
    max_grid_gap = max(AL.grid_check(z, b, 1.0, r, N_x=2001)['gap_rel'] for z in probe_zs)

    # 校验扫描断点与理论精确值一致
    checks = dict(grid_ok=bool(max_grid_gap < 1e-12))
    if regime == 'continuous' and z_star > t:
        checks['n_bp_ok'] = len(bps) == 1
        checks['bp_match_ok'] = len(bps) == 1 and bps[0]['continuous'] and abs(bps[0]['z'] - t) < 1e-10
    elif regime == 'continuous_then_internal_jump' and z_star > t:
        checks['n_bp_ok'] = len(bps) == 2
        if len(bps) == 2:
            # bps 按 z 升序排列：bps[0] 为内部跳变 zeta_j，bps[1] 为连续切换 z_sw
            checks['bp_match_ok'] = (
                (not bps[0]['continuous'])
                and abs(bps[0]['z'] - theory['zeta_j']) < 1e-9
                and abs(bps[0]['x_left'] - theory['x_left']) < 1e-7
                and abs(bps[0]['x_right'] - theory['x_right']) < 1e-7
                and bps[1]['continuous']
                and abs(bps[1]['z'] - t) < 1e-10
            )
            checks['jump_both_decrease'] = (
                theory['x_left'] < theory['x_right'] and theory['q_left'] < theory['q_right']
            )
        else:
            checks['bp_match_ok'] = False
            checks['jump_both_decrease'] = False
    elif regime == 'direct_jump_from_q_only':
        if z_star > theory['zeta_0']:
            checks['n_bp_ok'] = len(bps) == 1
            checks['bp_match_ok'] = (
                len(bps) == 1
                and (not bps[0]['continuous'])
                and abs(bps[0]['z'] - theory['zeta_0']) < 1e-9
                and theory['tie_rel_gap'] < 1e-10
            )
            checks['jump_both_decrease'] = (
                theory['x_left'] < theory['x_right'] and theory['q_left'] < theory['q_right']
            )
        else:
            checks['n_bp_ok'] = len(bps) == 0
            checks['bp_match_ok'] = (not has_q_only_front)

    return dict(
        r=r,
        regime=regime,
        has_q_only_front=has_q_only_front,
        start_control=dict(x=float(x_start), uc=float(uc_start), q=float(q_start), label=info_start['label']),
        breakpoints=bps,
        theory=theory,
        max_grid_gap_rel=float(max_grid_gap),
        checks=checks,
        all_ok=all(checks.values()),
    )


def analyze_region_best(reg):
    P = make_params(reg)
    st = SI.start_state(P)
    assert st['status'] == 'ok', st
    b = P.z_bar
    Rc = P.beta * P.c0 * (1.0 - P.q0) / P.gamma
    z_star = st['z_star']
    z_sw = z_sw_formula(b)
    rs = r_star_formula(b)
    rh = r_hat_formula(b)
    r_dis = find_r_front_vanish(b, z_star)

    # 校验 r_dis 两侧严格翻转
    _, _, info_lo = AL.argmin_state(z_star, b, 1.0, r_dis * (1.0 - 1e-7))
    _, _, info_hi = AL.argmin_state(z_star, b, 1.0, r_dis * (1.0 + 1e-7))
    r_dis_bracket_ok = (info_lo['label'] == 'hi') and (info_hi['label'] == 'int')

    # 拐点条件（定理 3.4）
    q_inf = 1.0 - 1.0 / (2.0 * (1.0 - P.beta))
    q1 = st['q_max']
    has_inflection_by_S = bool(1.0 < 2.0 * b < z_star)
    has_inflection_by_q = bool(P.q0 < q_inf < q1)
    assert has_inflection_by_S == has_inflection_by_q

    # 三个代表权重：默认 r=2，切换对比 r=2.63，起始措施对比 r=5
    w2 = analyze_weight(P, z_star, 2.0)
    w263 = analyze_weight(P, z_star, R_SWITCH)
    w5 = analyze_weight(P, z_star, R_START)

    # 同时用 state_integrals 算一下默认 r=2 下的基本指标（供参考，含 Simpson 与 quad 交叉核对）
    pol_q = SI.Policy(P, 'q_only', N_z=2001)
    pol_opt2 = SI.Policy(P, 'opt', wc=1.0, wq=2.0, N_z=2001)
    pol_c = SI.Policy(P, 'c_only', N_z=2001)
    m_q = SI.arc_integrals(pol_q, N_z=2001, with_quad=True)
    m_opt2 = SI.arc_integrals(pol_opt2, N_z=2001, with_quad=True)
    m_c = SI.arc_integrals(pol_c, N_z=2001, with_quad=True)
    assert abs(m_opt2['dt'] - m_opt2['dt_quad']) / m_opt2['dt'] < 1e-10
    assert abs(m_opt2['J'] - m_opt2['J_quad']) / m_opt2['J'] < 1e-10

    return dict(
        key=reg['key'],
        cn=reg['cn'],
        best_pair=list(reg['best_pair']),
        data_note=reg['data_note'],
        params=dict(beta=P.beta, gamma=P.gamma, delta_q=P.delta_q, c0=P.c0, q0=P.q0,
                    theta=THETA_COMMON, i0_frac=I0_FRAC_COMMON),
        derived=dict(
            Rc=Rc,
            b=b,
            two_b=2.0 * b,
            z_star=z_star,
            s_star=z_star / Rc,
            lambertw_vs_brentq_rel=st['lambertw_vs_brentq_rel'],
            z_sw=z_sw,
            r_star=rs,
            r_hat=rh,
            r_front_vanish=r_dis,
            r_front_vanish_upper=(z_star - b) / (1.0 - b),
            r_dis_bracket_ok=r_dis_bracket_ok,
        ),
        inflection=dict(
            q_inf=q_inf,
            q1=q1,
            has_internal_inflection=has_inflection_by_S,
            shape='先凹后凸（反S形，存在唯一内部拐点）' if has_inflection_by_S else '全程严格凹（下降越来越快，无内部拐点）',
        ),
        weights={'2.0': w2, '2.63': w263, '5.0': w5},
        default_r2_reference=dict(
            dt_q=m_q['dt'],
            dt_opt=m_opt2['dt'],
            dt_c=m_c['dt'],
            J_q=m_q['J'],
            J_opt=m_opt2['J'],
            J_c=m_c['J'],
            save_pct=(1.0 - m_opt2['J'] / m_q['J']) * 100.0,
            dt_ratio_c_over_q=m_c['dt'] / m_q['dt'],
            J_ratio_c_over_q=m_c['J'] / m_q['J'],
            J_ratio_c_over_opt=m_c['J'] / m_opt2['J'],
        ),
    )


def candidate_sensitivity():
    """检查五地全部 3 种候选隔离函数 q_1, q_2, q_3（及配合最佳 c_i）的敏感性。"""
    out = {}
    for reg in HE_REGIONS:
        ck_best = reg['best_pair'][0]
        rows = []
        for qk in ('q1', 'q2', 'q3'):
            P = make_params(reg, c_key=ck_best, q_key=qk)
            st = SI.start_state(P)
            b = P.z_bar
            z_star = st['z_star']
            rs = r_star_formula(b)
            rh = r_hat_formula(b)
            r_dis = find_r_front_vanish(b, z_star)
            has_inf = bool(1.0 < 2.0 * b < z_star)
            if R_SWITCH <= rs:
                g263 = '连续转入'
            elif R_SWITCH < rh:
                g263 = '连续后内部跳变'
            else:
                g263 = '直接跳入并用'
            g5 = '先仅隔离' if r_dis > R_START else '启动即并用'
            rows.append(dict(
                q_func=qk,
                is_best=(qk == reg['best_pair'][1]),
                q0=P.q0,
                b=b,
                two_b=2.0 * b,
                z_star=z_star,
                r_star=rs,
                r_hat=rh,
                r_front_vanish=r_dis,
                has_inflection=has_inf,
                regime_263=g263,
                start_5=g5,
            ))
        out[reg['key']] = dict(
            cn=reg['cn'],
            c_func=ck_best,
            rows=rows,
            inflection_all_same=len({r['has_inflection'] for r in rows}) == 1,
            inflection_always_true=all(r['has_inflection'] for r in rows),
            inflection_always_false=all(not r['has_inflection'] for r in rows),
            regime_263_all_same=len({r['regime_263'] for r in rows}) == 1,
            start_5_all_same=len({r['start_5'] for r in rows}) == 1,
        )
    return out


def i0_sensitivity():
    """检查 I0/N 在 1e-12 到 1e-6 间变化对 z_star 和 r_front_vanish 的影响，以及西安与拟合初值的一致性。"""
    out = dict(grid={}, xian_fit_vs_uniform={})
    for reg in HE_REGIONS:
        rows = []
        for i0f in (1e-12, 1e-10, 1e-8, 1e-6):
            P = make_params(reg, i0_frac=i0f)
            z_star = SI.start_state(P)['z_star']
            r_dis = find_r_front_vanish(P.z_bar, z_star)
            rows.append(dict(i0_frac=i0f, z_star=z_star, r_front_vanish=r_dis))
        out['grid'][reg['key']] = dict(
            cn=reg['cn'],
            rows=rows,
            max_z_star_diff=max(r['z_star'] for r in rows) - min(r['z_star'] for r in rows),
            max_r_dis_diff=max(r['r_front_vanish'] for r in rows) - min(r['r_front_vanish'] for r in rows),
        )

    # 西安拟合初值 vs 统一初值
    P_fit = PR.Params(
        name='xian_fit_theta001',
        N=PR.XIAN.N,
        S0=PR.XIAN.S0,
        I0=PR.XIAN.I0,
        beta=PR.XIAN.beta,
        gamma=PR.XIAN.gamma,
        delta_q=PR.XIAN.delta_q,
        c0=PR.XIAN.c0,
        q0=PR.XIAN.q0,
        eta=0.001 * PR.XIAN.N,
        wc=1.0,
        wq=2.0,
    )
    P_uni = make_params(HE_REGIONS[1])
    z_fit = SI.start_state(P_fit)['z_star']
    z_uni = SI.start_state(P_uni)['z_star']
    r_fit = find_r_front_vanish(P_fit.z_bar, z_fit)
    r_uni = find_r_front_vanish(P_uni.z_bar, z_uni)
    out['xian_fit_vs_uniform'] = dict(
        i0_frac_fit=PR.XIAN.I0 / PR.XIAN.N,
        i0_frac_uniform=I0_FRAC_COMMON,
        z_star_fit=z_fit,
        z_star_uniform=z_uni,
        z_star_rel_diff=abs(z_fit - z_uni) / z_fit,
        r_dis_fit=r_fit,
        r_dis_uniform=r_uni,
        r_dis_rel_diff=abs(r_fit - r_uni) / r_fit,
    )
    return out


def format_markdown(res):
    lines = [
        '# 五地区参数情景实验结果汇总',
        '',
        '运行脚本：`nr_audit/multi_region_experiment/run_multi_region.py`',
        f"共同比较设定：$\\eta/N = {THETA_COMMON}$，$I_0/N = 10^{{-10}}$，$S_0 = N - I_0$。",
        f"全部核验通过：**{res['all_checks_ok']}**。",
        '',
        '## 1. 最佳拟合参数下的主对照表',
        '',
        '| 地区 | 最佳函数 | $\\beta$ | $\\gamma$（$\\mathrm{d}^{-1}$） | $c_0$（$\\mathrm{d}^{-1}$） | $q_0$ | $b$ | $r_*$ | $\\hat{r}$ | $S^*/S_c$ | $S_{\\mathrm{sw}}/S_c$ | $r=2.63$ 切换位置（$S/S_c$）与方式 | 仅隔离段消失临界权重 | $r=5$ 启动措施 | 仅隔离内部拐点 |',
        '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|',
    ]
    for item in res['regions']:
        p = item['params']
        d = item['derived']
        w263 = item['weights']['2.63']
        w5 = item['weights']['5.0']
        if w263['regime'] == 'continuous':
            s263 = f"在 {d['z_sw']:.3f} 连续转入"
        elif w263['regime'] == 'continuous_then_internal_jump':
            s263 = f"在 {d['z_sw']:.3f} 连续转入，在 {w263['theory']['zeta_j']:.3f} 内部跳变"
        else:
            s263 = f"在 {w263['theory']['zeta_0']:.3f} 直接跳入并用"
        if w5['has_q_only_front']:
            s5 = '仅隔离'
        else:
            sc = w5['start_control']
            s5 = f"两者并用（$u_c^*\\approx{sc['uc']*100:.1f}\\%$, $q_c^*\\approx{sc['q']:.3f}$）"
        inf_str = '有（反S形）' if item['inflection']['has_internal_inflection'] else '无（严格凹）'
        pair = f"$({item['best_pair'][0]},{item['best_pair'][1]})$"
        lines.append(
            f"| {item['cn']} | {pair} | {p['beta']:.4f} | {p['gamma']:.4f} | {p['c0']:.4f} | {p['q0']:.4f} "
            f"| {d['b']:.4f} | {d['r_star']:.4f} | {d['r_hat']:.4f} | {d['z_star']:.3f} | {d['z_sw']:.3f} "
            f"| {s263} | {d['r_front_vanish']:.2f} | {s5} | {inf_str} |"
        )

    iv = res['group_intervals']
    lines += [
        '',
        '## 2. 维持分组的权重开区间与跳变两侧详情',
        '',
        f"- 保持 **$r = 2.63$ 三分组**（海南连续、西安连续后内部跳变、广/扬/新直接跳入并用）的权重开区间：$(\\,{iv['switch_three_group'][0]:.5f},\\ {iv['switch_three_group'][1]:.5f}\\,)$（由扬州 $\\hat{{r}}$ 至海南 $r_*$）。",
        f"- 保持 **$r = 5$ 二分组**（海/西/广先仅隔离、扬/新启动即并用）的权重开区间：$(\\,{iv['start_two_group'][0]:.4f},\\ {iv['start_two_group'][1]:.4f}\\,)$（由扬州至海南的临界权重）。",
        '',
        '### $r = 2.63$ 跳变处两侧控制值（检验接触率与隔离比例同时下降）',
        '',
        '| 地区 | 跳变状态 $S/S_c$ | 跳前 $u_c$（降接触） | 跳后 $u_c$（降接触） | 跳前 $q$ | 跳后 $q$ | 网格核对最大相对差 |',
        '|---|---|---|---|---|---|---|',
    ]
    for item in res['regions']:
        w = item['weights']['2.63']
        t = w['theory']
        if w['regime'] == 'continuous':
            lines.append(f"| {item['cn']} | 无跳变（{t['z_sw']:.3f} 连续） | — | — | — | — | {w['max_grid_gap_rel']:.2e} |")
        else:
            zj = t['zeta_j'] if 'zeta_j' in t else t['zeta_0']
            lines.append(
                f"| {item['cn']} | {zj:.4f} | {t['uc_right']*100:.2f}% | {t['uc_left']*100:.2f}% "
                f"| {t['q_right']:.4f} | {t['q_left']:.4f} | {w['max_grid_gap_rel']:.2e} |"
            )

    lines += [
        '',
        '## 3. 候选隔离函数敏感性核查（固定最佳 $c_i$，遍历 $q_1, q_2, q_3$）',
        '',
        '| 地区 | 候选 $q_i$ | $q_0$ | $b$ | $r_*$ | $\\hat{r}$ | $S^*/S_c$ | 临界权重 $r_{\\mathrm{dis}}$ | 内部拐点 | $r=2.63$ 分组 | $r=5$ 起始 |',
        '|---|---|---|---|---|---|---|---|---|---|---|',
    ]
    for key, block in res['candidate_sensitivity'].items():
        for row in block['rows']:
            mark = f"{row['q_func']}*" if row['is_best'] else row['q_func']
            inf_s = '有' if row['has_inflection'] else '无'
            lines.append(
                f"| {block['cn']} | {mark} | {row['q0']:.4f} | {row['b']:.4f} | {row['r_star']:.4f} | {row['r_hat']:.4f} "
                f"| {row['z_star']:.3f} | {row['r_front_vanish']:.2f} | {inf_s} | {row['regime_263']} | {row['start_5']} |"
            )

    xf = res['i0_sensitivity']['xian_fit_vs_uniform']
    lines += [
        '',
        '## 4. 初始感染比例敏感性与西安口径一致性',
        '',
        f"- 西安拟合初值（$I_0/N \\approx {xf['i0_frac_fit']:.3e}$）与统一初值（$I_0/N = 10^{{-10}}$）对照：",
        f"  - $S^*/S_c$：`{xf['z_star_fit']:.10f}` 对 `{xf['z_star_uniform']:.10f}`（相对差 `{xf['z_star_rel_diff']:.2e}`）",
        f"  - 仅隔离段消失临界权重：`{xf['r_dis_fit']:.6f}` 对 `{xf['r_dis_uniform']:.6f}`（相对差 `{xf['r_dis_rel_diff']:.2e}`）",
        '- 五地在 $I_0/N \\in [10^{-12}, 10^{-6}]$ 上 $S^*/S_c$ 的最大极差与临界权重最大极差：',
        '',
        '| 地区 | $\\max \\Delta(S^*/S_c)$ | $\\max \\Delta r_{\\mathrm{dis}}$ |',
        '|---|---|---|',
    ]
    for key, g in res['i0_sensitivity']['grid'].items():
        lines.append(f"| {g['cn']} | {g['max_z_star_diff']:.2e} | {g['max_r_dis_diff']:.2e} |")

    return '\n'.join(lines) + '\n'


def main():
    regions_out = [analyze_region_best(reg) for reg in HE_REGIONS]
    by_key = {r['key']: r for r in regions_out}

    # 校验分组开区间
    iv_switch = (
        max(by_key[k]['derived']['r_hat'] for k in ('guangzhou', 'yangzhou', 'xinjiang')),
        by_key['hainan']['derived']['r_star'],
    )
    iv_start = (
        max(by_key[k]['derived']['r_front_vanish'] for k in ('yangzhou', 'xinjiang')),
        min(by_key[k]['derived']['r_front_vanish'] for k in ('hainan', 'xian', 'guangzhou')),
    )

    cand = candidate_sensitivity()
    i0s = i0_sensitivity()

    checks = dict(
        all_weights_ok=all(
            w['all_ok'] for r in regions_out for w in r['weights'].values()
        ),
        all_r_dis_bracket_ok=all(r['derived']['r_dis_bracket_ok'] for r in regions_out),
        switch_interval_valid=bool(iv_switch[0] < R_SWITCH < iv_switch[1]),
        start_interval_valid=bool(iv_start[0] < R_START < iv_start[1]),
        xian_fit_consistent=bool(
            i0s['xian_fit_vs_uniform']['z_star_rel_diff'] < 1e-8
            and i0s['xian_fit_vs_uniform']['r_dis_rel_diff'] < 1e-8
        ),
        hainan_always_inflection=cand['hainan']['inflection_always_true'],
        xinjiang_never_inflection=cand['xinjiang']['inflection_always_false'],
    )

    result = dict(
        script='nr_audit/multi_region_experiment/run_multi_region.py',
        settings=dict(theta=THETA_COMMON, i0_frac=I0_FRAC_COMMON, r_switch=R_SWITCH, r_start=R_START),
        regions=regions_out,
        group_intervals=dict(switch_three_group=list(iv_switch), start_two_group=list(iv_start)),
        candidate_sensitivity=cand,
        i0_sensitivity=i0s,
        checks=checks,
        all_checks_ok=all(checks.values()),
    )

    (THIS_DIR / 'results.json').write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + '\n',
        encoding='utf-8',
        newline='\n',
    )
    (THIS_DIR / 'results_summary.md').write_text(
        format_markdown(result),
        encoding='utf-8',
        newline='\n',
    )
    print(json.dumps(dict(all_checks_ok=result['all_checks_ok'], checks=checks,
                          group_intervals=result['group_intervals']), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
