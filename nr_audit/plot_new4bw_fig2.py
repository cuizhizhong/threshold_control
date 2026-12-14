"""NEW-4bw：将正文图 2（fig:scenario1:single-sim）由 3×2 精简重绘为 2×2。

保留 I(t)、S(t)、S_q(t)、q(t) 四个核心子图，删去第 3 节正文未讨论的 I_q(t) 与恒定水平线 c(t)≡10；
统一采用“蓝色实线 = 仅隔离控制、黑色点划线 = 常规控制”，在 S_q(t) 子图补齐常规控制对照曲线，
并将横轴由 [0, 60] d 收紧至 [0, 35] d（清零时间 t_end ≈ 33.77 d）以更清晰地展示阈值控制期。

沿用 plot_new4bj_figures 的公共样式（Times New Roman／STIX，纸面字号 9–10 pt，版心宽 1:1 入稿）
及同一基准参数与高精度三段积分算法；历史图件 paper/figures/new4bj/Fig2.pdf 与其收据只读保留。

运行（仓库根目录）：
    $env:PYTHONUTF8='1'; $env:PYTHONIOENCODING='utf-8'
    E:/anaconda/envs/thesis/python.exe -B nr_audit/plot_new4bw_fig2.py
输出 paper/figures/new4bw/Fig2.pdf、paper/tmp/new4bw/Fig2.png（预览）与
nr_audit/results/new4bw_fig2.json。
"""
import json
import math

import numpy as np
import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.integrate import quad, solve_ivp
from scipy.special import lambertw

import plot_new4bj_figures as B
import plot_xian_fig2_style as F2
from audit_common import ROOT, dump

OLD_FIG = ROOT / 'paper/figures/new4bj/Fig2.pdf'
AUTH = 'NEW-4bw：作者 2026-12-14 决定将正文图 2 精简为 2×2（保留 I, S, S_q, q，删去 I_q 与水平线 c）'


def compute_trajectories():
    """在基准参数下高精度计算仅隔离控制与常规控制轨迹（含 S_q 常规对照）。"""
    gamma, c0, q0, N, beta = 0.3504, 10.0, 0.01526, 763.0, 0.155
    eta, delta = 0.05 * N, gamma
    S0, I0 = 762.0, 1.0
    H = beta + q0 * (1.0 - beta)
    b1, b2 = c0 * H / N, beta * c0 * (1.0 - q0) / N
    a, rho1 = b2 / b1, gamma / b1
    Sc = gamma / b2
    I_of_S = lambda S: I0 - a * (S - S0) + rho1 * np.log(S / S0)
    K = a * S0 + I0 - eta
    z = -(S0 / Sc) * math.exp(-K / rho1)
    S_star = float((-Sc * lambertw(z, -1)).real)
    assert Sc < S_star < S0
    t1 = quad(lambda S: 1.0 / (b1 * S * I_of_S(S)), S_star, S0, epsabs=1e-13, epsrel=1e-13, limit=200)[0]
    S_bar = gamma * N * (1.0 - beta) / (beta * c0)
    t2 = t1 + N / (c0 * eta) * math.log((S_star - S_bar) / (Sc - S_bar))
    qc = lambda t: 1.0 - 1.0 / ((q0 / (1.0 - q0) + beta) * np.exp(c0 * eta * (t2 - t) / N) + 1.0 - beta)

    def rhs(q_fn):
        return lambda t, Y: [
            -c0 * (beta + (1.0 - beta) * q_fn(t)) * Y[0] * Y[1] / N,
            beta * c0 * (1.0 - q_fn(t)) * Y[0] * Y[1] / N - gamma * Y[1],
            (1.0 - beta) * c0 * q_fn(t) * Y[0] * Y[1] / N,
            beta * c0 * q_fn(t) * Y[0] * Y[1] / N - delta * Y[3],
        ]

    const = lambda t: q0
    opt = dict(method='DOP853', rtol=1e-11, atol=1e-12, dense_output=True)
    t_max = 35.0
    segs = []
    y = [S0, I0, 0.0, 0.0]
    for (ta, tb), q_fn in (((0.0, t1), const), ((t1, t2), qc), ((t2, t_max), const)):
        sol = solve_ivp(rhs(q_fn), (ta, tb), y, **opt)
        tt = np.linspace(ta, tb, max(240, int(80 * (tb - ta))))
        segs.append((tt, sol.sol(tt), np.full_like(tt, q0) if q_fn is const else qc(tt)))
        y = sol.y[:, -1]
    t = np.concatenate([s[0] for s in segs])
    Y = np.concatenate([s[1] for s in segs], axis=1)
    q = np.concatenate([s[2] for s in segs])

    base_sol = solve_ivp(rhs(const), (0.0, t_max), [S0, I0, 0.0, 0.0], **opt)
    tb = np.linspace(0.0, t_max, 2400)
    Yb = base_sol.sol(tb)

    ctrl = (t >= t1) & (t <= t2)
    checks = dict(
        S_star=S_star, Sc=Sc, t1=t1, t2=t2, dt=t2 - t1, q1=float(qc(t1)),
        I_peak_base=float(Yb[1].max()),
        I_dev_on_arc=float(np.abs(Y[1][ctrl] / eta - 1.0).max()),
        S_t2=float(segs[1][1][0, -1]),
        Sq_end_ctrl=float(Y[2, -1]),
        Sq_end_base=float(Yb[2, -1]),
        S_end_ctrl=float(Y[0, -1]),
        t_max=t_max,
    )
    for key, ref, tol in (('t1', 3.175, 5e-4), ('q1', 0.7565, 5e-5), ('dt', 5.903, 5e-4), ('I_peak_base', 300.4, 0.05)):
        assert abs(checks[key] - ref) <= tol, (key, checks[key], ref)
    assert checks['I_dev_on_arc'] < 1e-6 and abs(checks['S_t2'] / Sc - 1.0) < 1e-6
    return dict(
        t=t, S=Y[0], I=Y[1], Sq=Y[2], q=q,
        tb=tb, Sb=Yb[0], Ib=Yb[1], Sqb=Yb[2],
        eta=eta, Sc=Sc, N=N, q0=q0, t1=t1, t2=t2, t_max=t_max,
        idx1=int(np.searchsorted(t, t1)), idx2=int(np.searchsorted(t, t2)),
    ), checks


def main():
    B.apply_style()
    d, checks = compute_trajectories()
    S = F2.STYLE
    BLUE, BLACK, RED = F2.BLUE, F2.BLACK, F2.RED
    ref = dict(color=RED, ls='--', lw=S['lw_ref'], alpha=S['ref_alpha'])
    base = dict(color=BLACK, ls='-.', lw=S['lw_ref'])

    with plt.rc_context(F2.RC):
        fig, axs = plt.subplots(2, 2, figsize=(B.TW, 108 * B.MM), sharex=True)
        fig.subplots_adjust(left=.085, right=.985, bottom=.095, top=.945, wspace=.24, hspace=.26)
        (aI, aS), (aSq, aq) = axs
        t = d['t']

        # (a) I(t)
        aI.plot(d['tb'], d['Ib'], **base, label='Baseline control')
        aI.plot(t, d['I'], color=BLUE, lw=S['lw_main'], label='Quarantine-only control')
        aI.axhline(d['eta'], **ref, label=r'$\eta$')
        aI.set_ylim(0, 1.15 * max(d['Ib'].max(), d['I'].max()))
        F2.frame_legend(aI.legend(loc='upper right'))

        # (b) S(t)
        aS.plot(d['tb'], d['Sb'], **base)
        aS.plot(t, d['S'], color=BLUE, lw=S['lw_main'])
        aS.axhline(d['Sc'], **ref, label=r'$S_c$')
        aS.plot(t[d['idx1']], d['S'][d['idx1']], 'o', ms=4.5, color=BLACK, zorder=5, label=r'$t_1$')
        aS.plot(t[d['idx2']], d['S'][d['idx2']], 's', ms=4.2, color=BLACK, zorder=5, label=r'$t_2$')
        aS.set_ylim(0, 1.05 * d['N'])
        F2.frame_legend(aS.legend(loc='upper right'))

        # (c) S_q(t)
        aSq.plot(d['tb'], d['Sqb'], **base)
        aSq.plot(t, d['Sq'], color=BLUE, lw=S['lw_main'])
        aSq.set_ylim(0, 1.16 * d['Sq'].max())

        # (d) q(t)
        aq.plot([0.0, d['t_max']], [d['q0'], d['q0']], **base)
        aq.plot(t, d['q'], color=BLUE, lw=S['lw_main'])
        aq.set_ylim(-0.04, 0.88)

        panels = (
            (aI, '(a)', r'$I(t)$'),
            (aS, '(b)', r'$S(t)$'),
            (aSq, '(c)', r'$S_q(t)$'),
            (aq, '(d)', r'$q(t)$'),
        )
        for ax, tag, ylab in panels:
            ax.set_xlim(0.0, d['t_max'])
            ax.set_xticks(range(0, 36, 5))
            ax.set_title(tag)
            ax.set_ylabel(ylab)
            ax.axvline(d['t1'], color=BLACK, lw=S['lw_vline'], ls=':', alpha=S['ref_alpha'], zorder=1)
            ax.axvline(d['t2'], color=BLACK, lw=S['lw_vline'], ls=':', alpha=S['ref_alpha'], zorder=1)
            ax.tick_params(direction='in', top=True, right=True)

        # 在底部两图中标注 t_1, t_2（避开曲线）
        tr_sq = matplotlib.transforms.blended_transform_factory(aSq.transData, aSq.transAxes)
        aSq.text(d['t1'] - 0.45, 0.88, r'$t_1$', transform=tr_sq, fontsize=S['note'], ha='right', va='top')
        aSq.text(d['t2'] + 0.45, 0.25, r'$t_2$', transform=tr_sq, fontsize=S['note'], ha='left', va='bottom')

        tr_q = matplotlib.transforms.blended_transform_factory(aq.transData, aq.transAxes)
        aq.text(d['t1'] - 0.45, 0.86, r'$t_1$', transform=tr_q, fontsize=S['note'], ha='right', va='top')
        aq.text(d['t2'] + 0.45, 0.14, r'$t_2$', transform=tr_q, fontsize=S['note'], ha='left', va='bottom')

        for ax in (aSq, aq):
            ax.set_xlabel(r'$t$ (days)')

        out = B.save(
            fig, 'Fig2',
            figure_dir=ROOT / 'paper/figures/new4bw',
            preview_dir=ROOT / 'paper/tmp/new4bw',
        )

    rec = dict(
        script='nr_audit/plot_new4bw_fig2.py',
        authorization=AUTH,
        layout='2x2 (I, S, S_q, q)',
        superseded=dict(path=OLD_FIG.relative_to(ROOT).as_posix(), sha256=B.sha(OLD_FIG)),
        checks=checks,
        output=out,
    )
    dump('new4bw_fig2.json', rec)
    print(json.dumps(rec, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
