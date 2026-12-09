"""NEW-4br：生成补充图 S6（基准参数下五个代表成本权重的时间轨迹与 (S, I) 数值相图）。

计算路径：复用 nr_audit 原生受保护模块 params.BASE、state_integrals.Policy / arc_integrals
与 simulate.run（DOP853 完整五仓室开环方程，不重置 I），并做双路径与残差核验。
样式规范：严格对齐 NEW-4bj / NEW-4bq（Times New Roman + STIX、1:1 版心宽度、图 5(b)(c) 同配色）。

运行（仓库根目录）：
  $env:PYTHONIOENCODING='utf-8'; $env:PYTHONUTF8='1'
  E:/anaconda/envs/thesis/python.exe nr_audit/plot_new4br_s6_trajectories.py

输出：
  paper/figures/new4br/S6_weight_trajectories.pdf
  paper/tmp/new4br/S6_weight_trajectories.png
  nr_audit/results/new4br_s6_trajectories.json
"""
import json
import math
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

import params as PR
import plot_new4bj_figures as B
import simulate as SIM
import state_integrals as SI
from audit_common import ROOT, dump

F2, plt = B.F2, B.plt

REP_R = (1.0, 2.0, 3.17, 5.0, 15.0)
COLORS = {
    1.0: '#E69F00',
    2.0: '#009E73',
    3.17: '#CC79A7',
    5.0: '#0072B2',
    15.0: '#D55E00',
}
RED = '#c00000'
GRAY = '#777777'
INK = '#222222'
LW_MAIN = 1.4
LW_REF = 0.95
LW_VLINE = 0.8
NOTE_PT = 8.5

AUTH = (
    '作者 2026-12-09 确认选项 2 + 做法 A（含常规轨迹全貌小插图）及图例置于 (b) 右上角、'
    '(a)(b) 前后常规控制用黑色实线并在退出时刻 t2 处加同色圆点，同意正式写入正文第 6.3 节与补充第 S3.2 节'
)


def routine_orbit(P):
    """常规控制（始终 c0, q0）在 (S, I) 平面上的首次积分轨道（正文式 (2.5)）。"""
    S = np.linspace(P.S0, 5.0, 6000)
    I = P.I0 + P.kappa0 * (P.S0 - S) + P.rho1 * np.log(S / P.S0)
    mask = I > 0.0
    return S[mask], I[mask]


def sample_run(P, r):
    """用仓库原生 state_integrals + simulate 求解给定权重 r 的完整轨迹并做双路径核验。"""
    pol = SI.Policy(P, 'opt', wc=1.0, wq=r)
    arc = SI.arc_integrals(pol, with_quad=True)
    sim = SIM.run(pol)
    runner = sim['_runner']

    pieces = []
    control_pieces = []
    q_only_duration = 0.0
    for label, sol, ctrl, ta, tb in runner.phases:
        if label == 'post':
            tb = min(tb, sim['t_end'])
        ts = np.linspace(ta, tb, 600)
        Y = sol.sol(ts)
        S = Y[SIM.IS] * P.N
        I = np.exp(Y[SIM.ILI]) * P.N
        if label == 'plateau':
            cq = np.array([ctrl(float(t)) for t in ts])
            c_arr, q_arr = cq[:, 0], cq[:, 1]
            piece = ('control', ts, c_arr, q_arr, S, I)
            control_pieces.append(piece)
            if float(np.min(c_arr)) >= P.c0 - 1e-6:
                q_only_duration += float(tb - ta)
        else:
            c_arr = np.full_like(ts, P.c0)
            q_arr = np.full_like(ts, P.q0)
            piece = (label, ts, c_arr, q_arr, S, I)
        pieces.append(piece)

    # 双路径一致与阈值精度断言
    dt_rel_diff = abs(sim['dt'] - arc['dt']) / arc['dt']
    j_rel_diff = abs(sim['J'] - arc['J']) / arc['J']
    assert dt_rel_diff < 1e-9, (r, dt_rel_diff)
    assert j_rel_diff < 1e-9, (r, j_rel_diff)
    assert sim['plateau_abs_dev'] < 1e-6, (r, sim['plateau_abs_dev'])
    assert abs(sim['exit_S_error']) < 1e-6, (r, sim['exit_S_error'])
    assert sim['mass_residual_persons'] < 1e-9, (r, sim['mass_residual_persons'])
    assert not sim['post_upcross_eta'], (r, sim['post_upcross_eta'])

    summary = dict(
        r=float(r),
        t1=float(sim['t1']),
        t2=float(sim['t2']),
        dt=float(sim['dt']),
        t_end=float(sim['t_end']),
        q_only_duration=float(q_only_duration),
        S_star=float(pol.start['S_star']),
        S_star_over_Sc=float(pol.z_star),
        I_peak_routine=float(pol.start['I_peak']),
        J=float(sim['J']),
        total_infections_to_clearance=float(sim['total_infections_to_clearance']),
        arc_Sq_new=float(sim['arc_Sq_new']),
        plateau_abs_dev=float(sim['plateau_abs_dev']),
        plateau_rel_dev=float(sim['plateau_rel_dev']),
        exit_S_error=float(sim['exit_S_error']),
        exit_I_error=float(sim['exit_I_error']),
        mass_residual_persons=float(sim['mass_residual_persons']),
        dt_sim_vs_state_rel=float(dt_rel_diff),
        J_sim_vs_state_rel=float(j_rel_diff),
        breakpoints=[
            dict(
                z=float(bp['z']),
                continuous=bool(bp['continuous']),
                c_left=float(P.c0 * bp['x_left']),
                c_right=float(P.c0 * bp['x_right']),
            )
            for bp in (pol.structure['breakpoints'] if pol.structure else [])
        ],
    )
    return dict(summary=summary, pieces=pieces, control=control_pieces)


def draw_piecewise_curves(ax, pieces, xcol, ycol, color, lw=LW_MAIN, zorder=3.0):
    """分段绘制曲线；相邻控制段之间若有跳变，用同色细点线连接。"""
    for p in pieces:
        ax.plot(p[xcol], p[ycol], color=color, lw=lw, zorder=zorder)
    if ycol in (2, 3):
        for a, b in zip(pieces[:-1], pieces[1:]):
            if abs(a[ycol][-1] - b[ycol][0]) > 1e-4:
                ax.plot(
                    [b[xcol][0], b[xcol][0]],
                    [a[ycol][-1], b[ycol][0]],
                    color=color,
                    lw=LW_VLINE,
                    ls=':',
                    zorder=zorder - 0.005,
                )


def draw_control_time(ax, P, items, col, tmax):
    """绘制 c(t) 或 q(t)：
    - 启动前 (t < t1) 与退出后 (t >= min t2) 均用黑色实线表示常规控制（与 (c)(d) 启动前统一）；
    - 阈值控制期内用对应权重颜色实线，启动与内部跳变处用同色细竖点线连接；
    - 各权重退出时刻 t2 在常规控制线上以同色实心圆点标出。
    """
    base = P.c0 if col == 2 else P.q0
    p0 = items[0]['pieces'][0]
    ax.plot(p0[1], p0[col], color=INK, lw=LW_MAIN, zorder=4.5)
    t2_min = min(it['summary']['t2'] for it in items)
    ax.plot([t2_min, tmax], [base, base], color=INK, lw=LW_MAIN, zorder=1.8)

    for idx, it in enumerate(items):
        s = it['summary']
        z = 2.0 + 0.05 * idx
        color = COLORS[s['r']]
        draw_piecewise_curves(ax, it['control'], 1, col, color, lw=LW_MAIN, zorder=z)
        first = it['control'][0]
        if abs(first[col][0] - base) > 1e-4:
            ax.plot(
                [s['t1'], s['t1']],
                [base, first[col][0]],
                color=color,
                lw=LW_VLINE,
                ls=':',
                zorder=z - 0.005,
            )
        ax.plot(
            s['t2'],
            base,
            marker='o',
            ms=3.8,
            mfc=color,
            mec='white',
            mew=0.35,
            zorder=6.0 + 0.01 * idx,
        )


def draw_hline(ax, y, text, x, va='bottom', ha='right', color=INK, ls='-.', dy=2.5):
    ax.axhline(y, color=color, lw=LW_REF, ls=ls, zorder=0.8, alpha=1.0 if color == RED else 0.78)
    ax.annotate(
        text,
        (x, y),
        xytext=(0, dy if va == 'bottom' else -dy),
        textcoords='offset points',
        fontsize=NOTE_PT,
        color=color,
        ha=ha,
        va=va,
    )


def draw_vline(ax, x):
    ax.axvline(x, color=GRAY, lw=LW_VLINE, ls=(0, (1.2, 2.0)), zorder=0.6)


def draw_phase_panel(ax, P, items):
    """(e) 完整模型数值 (S, I) 相图 + 常规轨迹全貌小插图。"""
    S_rt, I_rt = routine_orbit(P)
    S_star = items[0]['summary']['S_star']

    ax.plot(S_rt, I_rt, color=INK, lw=LW_REF, ls='-.', alpha=0.78, zorder=1.0)
    ax.axhline(P.eta, color=RED, lw=LW_REF, ls='--', zorder=1.2)
    draw_vline(ax, P.S_c)
    draw_vline(ax, S_star)

    lw_orb = 2.3
    seg_pt = 9.0
    for k, it in enumerate(items):
        S = np.concatenate([p[4] for p in it['pieces']])
        I = np.concatenate([p[5] for p in it['pieces']])
        ax.plot(
            S,
            I,
            color=COLORS[it['summary']['r']],
            lw=lw_orb,
            zorder=3.0,
            ls=(-k * seg_pt / lw_orb, (seg_pt / lw_orb, 4.0 * seg_pt / lw_orb)),
            dash_capstyle='butt',
            dash_joinstyle='miter',
        )

    ax.set_xlim(0, 790)
    ax.set_ylim(0, 50)
    ax.set_xlabel('$S$')
    ax.set_ylabel('$I$')

    ax.text(P.S_c + 7, 1.5, '$S_c$', fontsize=NOTE_PT, ha='left', va='bottom', color=INK)
    ax.text(S_star - 7, 1.5, r'$S^{\ast}$', fontsize=NOTE_PT, ha='right', va='bottom', color=INK)
    ax.text(778, P.eta + 1.2, r'$\eta$', fontsize=NOTE_PT, color=RED, ha='right', va='bottom')

    ins = ax.inset_axes([0.315, 0.175, 0.445, 0.495])
    ins.set_facecolor('white')
    ins.add_patch(Rectangle((0, 0), 790, 50, facecolor='#eef0f4', edgecolor='none', zorder=0.2))
    ins.plot(S_rt, I_rt, color=INK, lw=0.85, ls='-.', alpha=0.82, zorder=1.5)
    ins.axhline(P.eta, color=RED, lw=0.8, ls='--', zorder=1.6)
    lw_ins = 1.35
    seg_ins = 5.0
    for k, it in enumerate(items):
        S = np.concatenate([p[4] for p in it['pieces']])
        I = np.concatenate([p[5] for p in it['pieces']])
        ins.plot(
            S,
            I,
            color=COLORS[it['summary']['r']],
            lw=lw_ins,
            zorder=2.5,
            ls=(-k * seg_ins / lw_ins, (seg_ins / lw_ins, 4.0 * seg_ins / lw_ins)),
            dash_capstyle='butt',
            dash_joinstyle='miter',
        )
    ins.set_xlim(0, 790)
    ins.set_ylim(0, 335)
    ins.set_xticks([0, 200, 400, 600])
    ins.set_yticks([0, 100, 200, 300])
    ins.tick_params(labelsize=7.5, length=2.4, width=0.55, direction='in', top=True, right=True, pad=2.0)
    for sp in ins.spines.values():
        sp.set_linewidth(0.55)
    ins.set_xlabel('$S$', fontsize=8.0, labelpad=1.0)
    ins.set_ylabel('$I$', fontsize=8.0, labelpad=1.5)


def draw_s6(P, items):
    w_in = B.TW
    h_in = 166.0 * B.MM

    fig = plt.figure(figsize=(w_in, h_in))
    gs = fig.add_gridspec(
        3,
        2,
        left=0.088,
        right=0.985,
        top=0.968,
        bottom=0.065,
        hspace=0.40,
        wspace=0.26,
        height_ratios=[1.0, 1.0, 1.20],
    )

    ax_c = fig.add_subplot(gs[0, 0])
    ax_q = fig.add_subplot(gs[0, 1])
    ax_s = fig.add_subplot(gs[1, 0])
    ax_i = fig.add_subplot(gs[1, 1])
    ax_p = fig.add_subplot(gs[2, :])

    t1 = items[0]['summary']['t1']
    tmax_cq = 30.0
    tmax_si = 54.0

    draw_control_time(ax_c, P, items, 2, tmax_cq)
    draw_control_time(ax_q, P, items, 3, tmax_cq)

    for ax, col in ((ax_s, 4), (ax_i, 5)):
        for idx, it in enumerate(reversed(items)):
            draw_piecewise_curves(
                ax,
                it['pieces'][1:],
                1,
                col,
                COLORS[it['summary']['r']],
                lw=LW_MAIN,
                zorder=2.0 + 0.05 * idx,
            )
        p0 = items[0]['pieces'][0]
        ax.plot(p0[1], p0[col], color=INK, lw=LW_MAIN, zorder=5.0)

    for ax, lab, yl, tmax in (
        (ax_c, '(a)', '$c(t)$', tmax_cq),
        (ax_q, '(b)', '$q(t)$', tmax_cq),
        (ax_s, '(c)', '$S(t)$', tmax_si),
        (ax_i, '(d)', '$I(t)$', tmax_si),
    ):
        draw_vline(ax, t1)
        ax.set_xlim(0.0, tmax)
        ax.set_xlabel('$t$ (days)')
        ax.set_ylabel(yl)
        ax.set_title(lab)

    draw_hline(ax_c, P.c0, '$c_0$', 29.5, va='top', dy=2.5)
    draw_hline(ax_q, P.q0, '$q_0$', 29.5, va='bottom', dy=2.2)
    draw_hline(ax_s, P.S_c, '$S_c$', 52.8, va='bottom', color=RED, ls='--', dy=2.2)
    draw_hline(ax_i, P.eta, r'$\eta$', 52.8, va='bottom', color=RED, ls='--', dy=2.2)

    ax_c.set_ylim(2.2, 10.8)
    ax_q.set_ylim(-0.04, 0.84)
    ax_s.set_ylim(0, 830)
    ax_i.set_ylim(0, 44.5)

    ax_c.annotate('$t_1$', (t1, 2.2), xytext=(-2.5, 2.5), textcoords='offset points', fontsize=NOTE_PT, ha='right', va='bottom', color=INK)
    ax_q.annotate('$t_1$', (t1, P.q0), xytext=(-2.5, 3.0), textcoords='offset points', fontsize=NOTE_PT, ha='right', va='bottom', color=INK)
    ax_s.annotate('$t_1$', (t1, 0.0), xytext=(3.0, 2.5), textcoords='offset points', fontsize=NOTE_PT, ha='left', va='bottom', color=INK)
    ax_i.annotate('$t_1$', (t1, 0.0), xytext=(3.0, 2.5), textcoords='offset points', fontsize=NOTE_PT, ha='left', va='bottom', color=INK)

    draw_phase_panel(ax_p, P, items)
    ax_p.set_title('(e)')

    handles = [
        Line2D([], [], color=COLORS[it['summary']['r']], lw=LW_MAIN + 0.15, label=f"$r={it['summary']['r']:g}$")
        for it in items
    ] + [
        Line2D([], [], color=INK, lw=LW_REF, ls='-.', alpha=0.82, label='Baseline control')
    ]
    ax_q.legend(
        handles=handles,
        loc='upper right',
        ncol=2,
        handlelength=1.6,
        columnspacing=0.9,
        handletextpad=0.45,
        labelspacing=0.28,
        borderpad=0.4,
        borderaxespad=0.5,
    )

    fig.align_ylabels([ax_c, ax_s, ax_p])
    fig.align_ylabels([ax_q, ax_i])

    for txt in fig.findobj(plt.Text):
        s = txt.get_text()
        if '^*' in s:
            txt.set_text(s.replace('^*', r'^{\ast}'))

    return fig


def main():
    P = PR.BASE
    items = [sample_run(P, r) for r in REP_R]

    B.apply_style()
    B.FIG = ROOT / 'paper/figures/new4br'
    B.PREVIEW = ROOT / 'paper/tmp/new4br'
    rc = dict(F2.RC)
    rc.update({
        'xtick.direction': 'in',
        'ytick.direction': 'in',
        'xtick.top': True,
        'ytick.right': True,
        'legend.frameon': True,
        'legend.fancybox': False,
        'legend.edgecolor': 'k',
        'legend.framealpha': 1.0,
        'patch.linewidth': F2.STYLE['lw_axes'],
        'lines.solid_capstyle': 'butt',
    })
    with plt.rc_context(rc):
        fig = draw_s6(P, items)
        out = B.save(fig, 'S6_weight_trajectories')

    receipt = dict(
        script='nr_audit/plot_new4br_s6_trajectories.py',
        authorization=AUTH,
        case='base',
        representative_r=list(REP_R),
        parameters=dict(
            N=P.N, S0=P.S0, I0=P.I0, beta=P.beta, gamma=P.gamma,
            delta_q=P.delta_q, c0=P.c0, q0=P.q0, eta=P.eta,
            S_c=P.S_c, S_bar=P.S_bar,
        ),
        output=out,
        trajectories=[it['summary'] for it in items],
        max_diagnostics=dict(
            plateau_abs_dev=max(it['summary']['plateau_abs_dev'] for it in items),
            exit_S_error_abs=max(abs(it['summary']['exit_S_error']) for it in items),
            mass_residual_persons=max(it['summary']['mass_residual_persons'] for it in items),
            dt_sim_vs_state_rel=max(it['summary']['dt_sim_vs_state_rel'] for it in items),
            J_sim_vs_state_rel=max(it['summary']['J_sim_vs_state_rel'] for it in items),
        ),
    )
    dump('new4br_s6_trajectories.json', receipt)
    print(json.dumps(receipt['output'], ensure_ascii=False, indent=2))
    print(json.dumps(receipt['max_diagnostics'], ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
