"""NEW-4bj：全套图件统一为 Times New Roman／STIX，并按纸面尺寸统一字号与线宽。

纸面字号（插图按 1:1 宽度入稿）：刻度与图例 9 pt，轴标签、子图标题与色柱标签 10 pt，图内标注 8.5 pt。
各图沿用原绘图函数与已登记数据：先把公共样式（plot_xian_fig2_style 的 STYLE、RC，各入口共用同一对象）
就地改为本轮取值，再调用原函数，必要时在保存前调整版面、标题与图例。不重算相图背景、优化或拟合。

图 2 原由 code/scenario1_q_control_with_quarantine_panels.m（MATLAB）生成，未存轨迹数据。这里把该脚本的
计算逐步移植为 Python（Lambert W 求 S*、积分求 t1、闭式 t2、时间开环 q_c(t)、三段积分），只用于重画，
并与正文数值（t1≈3.175、q1≈0.7565、Δt≈5.903、常规峰值≈300.4）对照。

运行（仓库根目录）：python -X utf8 nr_audit/plot_new4bj_figures.py [图名 ...]
输出 paper/figures/new4bj/*.pdf，PNG 预览写 paper/tmp/new4bj/，收据写 nr_audit/results/new4bj_figures.json。
"""
import hashlib
import json
import math
import re
import sys

import numpy as np
import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import QuadMesh
from matplotlib.lines import Line2D
from scipy.integrate import quad, solve_ivp
from scipy.special import lambertw

import plot_xian_fig2_style as F2
import plot_new4p_figures as P
import preview_style_common as PC
from audit_common import ROOT, RESULTS, dump

FIG = ROOT / 'paper/figures/new4bj'
PREVIEW = ROOT / 'paper/tmp/new4bj'
AUTH = 'AGENTS.md N64（NEW-4bj）：作者 2026-11-19 授权全套图件统一字体、字号与线宽'
MM = F2.MM
TW = F2.TEXT_WIDTH_PT / 72.0

STYLE_FINAL = dict(tick=9.0, label=10.0, title=10.0, legend=9.0, note=8.5,
                   lw_main=1.4, lw_ref=1.0, lw_vline=0.8, lw_axes=0.65, ref_alpha=0.75)
RC_FINAL = {
    'font.family': 'serif', 'font.serif': ['Times New Roman'], 'mathtext.fontset': 'stix',
    'axes.formatter.use_mathtext': True, 'pdf.fonttype': 42, 'ps.fonttype': 42,
    'font.size': STYLE_FINAL['tick'], 'axes.labelsize': STYLE_FINAL['label'],
    'axes.titlesize': STYLE_FINAL['title'], 'xtick.labelsize': STYLE_FINAL['tick'],
    'ytick.labelsize': STYLE_FINAL['tick'], 'legend.fontsize': STYLE_FINAL['legend'],
    'legend.title_fontsize': STYLE_FINAL['legend'],
    'axes.linewidth': STYLE_FINAL['lw_axes'], 'axes.titlepad': 4.0, 'axes.labelpad': 3.0,
    'xtick.major.size': 3.5, 'ytick.major.size': 3.5, 'xtick.minor.size': 2.0, 'ytick.minor.size': 2.0,
    'xtick.major.width': STYLE_FINAL['lw_axes'], 'ytick.major.width': STYLE_FINAL['lw_axes'],
    'xtick.minor.width': 0.45, 'ytick.minor.width': 0.45, 'xtick.major.pad': 3.0, 'ytick.major.pad': 3.0,
    'legend.borderpad': 0.4, 'legend.handlelength': 2.0, 'legend.labelspacing': 0.3,
    'legend.handletextpad': 0.5, 'legend.borderaxespad': 0.5, 'legend.columnspacing': 1.2,
}


def apply_style():
    """就地改写公共样式；各旧入口通过 F2.STYLE / F2.RC 的同一对象取值。"""
    F2.STYLE.update(STYLE_FINAL)
    F2.RC.update(RC_FINAL)
    F2.STRATEGIES['常规控制']['label'] = 'Baseline control'
    assert P.STYLE is F2.STYLE and PC.STYLE is F2.STYLE and PC.RC is F2.RC


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def text_sha(path):
    return hashlib.sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest()


def fonts_of(pdf):
    return sorted(set(f.decode() for f in re.findall(rb'/BaseFont\s*/([A-Za-z0-9+\-]+)', pdf.read_bytes())))


def text_sizes(fig):
    """保存前各可见文字的字号（pt），按 1:1 入稿即纸面字号。"""
    out = {}
    for t in fig.findobj(matplotlib.text.Text):
        if t.get_visible() and t.get_text().strip():
            out.setdefault(f'{t.get_fontsize():g}', 0)
            out[f'{t.get_fontsize():g}'] += 1
    return out


def save(fig, name):
    FIG.mkdir(parents=True, exist_ok=True)
    PREVIEW.mkdir(parents=True, exist_ok=True)
    sizes = text_sizes(fig)
    pdf = FIG / f'{name}.pdf'
    fig.savefig(pdf, dpi=600, metadata={'CreationDate': None, 'ModDate': None})
    fig.savefig(PREVIEW / f'{name}.png', dpi=220)
    w, h = (float(v / MM) for v in fig.get_size_inches())
    plt.close(fig)
    fonts = fonts_of(pdf)
    assert all(re.search(r'Times|STIX', f, re.I) for f in fonts), fonts
    return dict(pdf=pdf.relative_to(ROOT).as_posix(), sha256=sha(pdf), size_mm=[w, h], fonts=fonts,
                text_sizes_pt=sizes)


# ---------------------------------------------------------------- 图 2
def fig2_trajectories():
    """code/scenario1_q_control_with_quarantine_panels.m 第 1–5 节的逐步移植。"""
    gamma, c0, q0, N, beta = 0.3504, 10.0, 0.01526, 763.0, 0.155
    eta, delta = 0.05 * N, gamma
    S0, I0 = 762.0, 1.0
    H = beta + q0 * (1 - beta)
    b1, b2 = c0 * H / N, beta * c0 * (1 - q0) / N
    a, rho1 = b2 / b1, gamma / b1
    Sc = gamma / b2
    I_of_S = lambda S: I0 - a * (S - S0) + rho1 * np.log(S / S0)
    K = a * S0 + I0 - eta
    z = -(S0 / Sc) * math.exp(-K / rho1)
    S_star = float((-Sc * lambertw(z, -1)).real)
    assert Sc <= S_star <= S0
    t1 = quad(lambda S: 1 / (b1 * S * I_of_S(S)), S_star, S0, epsabs=1e-13, epsrel=1e-13, limit=200)[0]
    S_bar = gamma * N * (1 - beta) / (beta * c0)
    t2 = t1 + N / (c0 * eta) * math.log((S_star - S_bar) / (Sc - S_bar))
    qc = lambda t: 1 - 1 / ((q0 / (1 - q0) + beta) * np.exp(c0 * eta * (t2 - t) / N) + 1 - beta)

    def rhs(q):
        return lambda t, Y: [-c0 * (beta + (1 - beta) * q(t)) * Y[0] * Y[1] / N,
                             beta * c0 * (1 - q(t)) * Y[0] * Y[1] / N - gamma * Y[1],
                             (1 - beta) * c0 * q(t) * Y[0] * Y[1] / N,
                             beta * c0 * q(t) * Y[0] * Y[1] / N - delta * Y[3]]
    const = lambda t: q0
    opt = dict(method='DOP853', rtol=1e-11, atol=1e-12, dense_output=True)
    t_end = t2 + 50
    segs = []
    y = [S0, I0, 0.0, 0.0]
    for (ta, tb), q in (((0, t1), const), ((t1, t2), qc), ((t2, t_end), const)):
        sol = solve_ivp(rhs(q), (ta, tb), y, **opt)
        tt = np.linspace(ta, tb, max(200, int(60 * (tb - ta))))
        segs.append((tt, sol.sol(tt), np.full_like(tt, q0) if q is const else qc(tt)))
        y = sol.y[:, -1]
    t = np.concatenate([s[0] for s in segs])
    Y = np.concatenate([s[1] for s in segs], axis=1)
    q = np.concatenate([s[2] for s in segs])
    base = solve_ivp(lambda t, Y: rhs(const)(t, [Y[0], Y[1], 0, 0])[:2], (0, t_end), [S0, I0], **opt)
    tb = np.linspace(0, t_end, 3000)
    Sb, Ib = base.sol(tb)
    ctrl = (t >= t1) & (t <= t2)
    checks = dict(S_star=S_star, Sc=Sc, t1=t1, t2=t2, dt=t2 - t1, q1=float(qc(t1)), I_peak_base=float(Ib.max()),
                  I_dev_on_arc=float(np.abs(Y[1][ctrl] / eta - 1).max()), S_t2=float(segs[1][1][0, -1]),
                  Sq_end=float(Y[2, -1]), Iq_peak=float(Y[3].max()), S_end=float(Y[0, -1]))
    # 与正文数值对照（正文取 4 位有效数字）
    for key, ref, tol in (('t1', 3.175, 5e-4), ('q1', 0.7565, 5e-5), ('dt', 5.903, 5e-4), ('I_peak_base', 300.4, 0.05)):
        assert abs(checks[key] - ref) <= tol, (key, checks[key], ref)
    assert checks['I_dev_on_arc'] < 1e-6 and abs(checks['S_t2'] / Sc - 1) < 1e-6
    return dict(t=t, S=Y[0], I=Y[1], Sq=Y[2], Iq=Y[3], q=q, tb=tb, Sb=Sb, Ib=Ib, eta=eta, Sc=Sc, N=N, c0=c0,
                t1=t1, t2=t2, t_end=t_end, idx1=int(np.searchsorted(t, t1)), idx2=int(np.searchsorted(t, t2))), checks


def fig2():
    d, checks = fig2_trajectories()
    S = F2.STYLE
    BLUE, BLACK, RED = F2.BLUE, F2.BLACK, F2.RED
    GREEN, PURPLE, MAGENTA = (0.0, 0.55, 0.08), (0.43, 0.0, 0.62), (1.0, 0.0, 1.0)   # 原 MATLAB 图的配色
    ref = dict(color=RED, ls='--', lw=S['lw_ref'], alpha=S['ref_alpha'])
    base = dict(color=BLACK, ls='-.', lw=S['lw_ref'])
    with plt.rc_context(F2.RC):
        fig, axs = plt.subplots(3, 2, figsize=(TW, 150 * MM), sharex=True)
        fig.subplots_adjust(left=.085, right=.985, bottom=.075, top=.965, wspace=.24, hspace=.34)
        (aI, aSq), (aS, aIq), (aq, ac) = axs
        t = d['t']
        aI.plot(d['tb'], d['Ib'], **base, label=r'Baseline control')
        aI.plot(t, d['I'], color=BLUE, lw=S['lw_main'], label='Quarantine-only control')
        aI.axhline(d['eta'], **ref, label=r'$\eta$')
        aI.set_ylim(0, 1.15 * max(d['Ib'].max(), d['I'].max()))
        aSq.plot(t, d['Sq'], color=GREEN, lw=S['lw_main'])
        aSq.set_ylim(0, 1.2 * d['Sq'].max())
        aS.plot(d['tb'], d['Sb'], **base)
        aS.plot(t, d['S'], color=BLUE, lw=S['lw_main'])
        aS.axhline(d['Sc'], **ref, label=r'$S_c$')
        aS.plot(t[d['idx1']], d['S'][d['idx1']], 'o', ms=4.5, color=BLACK, zorder=5, label=r'$t_1$')
        aS.plot(t[d['idx2']], d['S'][d['idx2']], 's', ms=4.2, color=BLACK, zorder=5, label=r'$t_2$')
        aS.set_ylim(0, 1.05 * d['N'])
        aIq.plot(t, d['Iq'], color=PURPLE, lw=S['lw_main'])
        aIq.set_ylim(0, 1.2 * d['Iq'].max())
        aq.plot(t, d['q'], color=MAGENTA, lw=S['lw_main'])
        aq.set_ylim(-.05, .9)
        ac.plot([0, d['t_end']], [d['c0']] * 2, color=BLUE, lw=S['lw_main'])
        ac.set_ylim(0, 12)
        ac.set_yticks(range(0, 13, 2))
        panels = ((aI, '(a)', r'$I(t)$'), (aSq, '(b)', r'$S_q(t)$'), (aS, '(c)', r'$S(t)$'),
                  (aIq, '(d)', r'$I_q(t)$'), (aq, '(e)', r'$q(t)$'), (ac, '(f)', r'$c(t)$'))
        for ax, tag, ylab in panels:
            ax.set_xlim(0, 60)
            ax.set_title(tag)
            ax.set_ylabel(ylab)
            ax.axvline(d['t1'], color=BLACK, lw=S['lw_vline'], ls=':', alpha=S['ref_alpha'], zorder=1)
            ax.axvline(d['t2'], color=BLACK, lw=S['lw_vline'], ls=':', alpha=S['ref_alpha'], zorder=1)
        for ax, y in ((aSq, .04), (aIq, .04), (ac, .04), (aq, .10)):
            tr = matplotlib.transforms.blended_transform_factory(ax.transData, ax.transAxes)
            ax.text(d['t1'] + .6, y, r'$t_1$', transform=tr, fontsize=S['note'], va='bottom')
            ax.text(d['t2'] + .6, y, r'$t_2$', transform=tr, fontsize=S['note'], va='bottom')
        for ax in (aq, ac):
            ax.set_xlabel(r'$t$ (days)')
        F2.frame_legend(aI.legend(loc='upper right'))
        F2.frame_legend(aS.legend(loc='upper right', ncol=1))
        out = save(fig, 'Fig2')
    return dict(checks=checks, source='code/scenario1_q_control_with_quarantine_panels.m（移植）',
                source_sha256=text_sha(ROOT / 'code/scenario1_q_control_with_quarantine_panels.m'), output=out)


# ---------------------------------------------------------------- 图 5、图 7（权重相图与剖面）
S_LABEL = r'$S/S_c$'          # 作者 2026-11-22 要求去掉 (← time)，方向由图注说明


def s_increasing(*axes):
    """作者 2026-11-19 要求：S/S_c 横轴改为自左向右增大（与图 1(b) 一致），随时间推进 S 从右向左减小。"""
    for ax in axes:
        lo, hi = sorted(ax.get_xlim())
        ax.set_xlim(lo, hi)
        if ax.get_xlabel():
            ax.set_xlabel(S_LABEL)


def finish_phase(fig, ax_a, cax, ax_b, ax_c):
    """NEW-4t 接收版的相图画法：parula、红色点划等高线、黑色数字、色柱不画辅助横线；标题只留编号。"""
    mesh = next(c for c in ax_a.collections if isinstance(c, QuadMesh))
    mesh.set_cmap(PC.palette())
    for c in ax_a.collections:
        if c is not mesh and hasattr(c, 'levels'):
            c.set_edgecolor(P.RED)
            c.set_linestyle('-.')
            c.set_linewidth(.7)
    for t in ax_a.texts:
        if t.get_text() in {f'0.{k}' for k in range(1, 10)}:
            t.set_color(P.BLACK)
            t.set_path_effects([])
            t.set_fontsize(F2.STYLE['note'])
    for line in list(cax.lines):
        line.remove()
    cax.yaxis.label.set_size(F2.STYLE['label'])
    s_increasing(ax_a, ax_c)
    ax_a.set_title('(a)')
    ax_b.set_title('(b)')
    ax_c.set_title('(c)')


def phase_layout():
    fig = plt.figure(figsize=(TW, 96 * MM))
    outer = fig.add_gridspec(1, 2, width_ratios=[1.12, 1], left=.075, right=.985, bottom=.115, top=.945, wspace=.32)
    left = outer[0].subgridspec(1, 2, width_ratios=[1, .045], wspace=.06)
    right = outer[1].subgridspec(2, 1, hspace=.3)
    ax_a, cax = fig.add_subplot(left[0]), fig.add_subplot(left[1])
    ax_b = fig.add_subplot(right[0])
    ax_c = fig.add_subplot(right[1], sharex=ax_b)
    return fig, ax_a, cax, ax_b, ax_c


def profiles_panels(ax_b, ax_c, zp, xs, jumps_list, rep, q0, c0, z_star, z_sw, ylim_b, ylim_c, q0_dy, c0_dy):
    """(b) 画接触率 c_c^* = c0·x（作者 2026-11-19 要求不归一化），(c) 画隔离比例 q_c^*。"""
    q = lambda x, z: 1 - (1 - q0) / (x * z)
    for rv, col, x, jumps in zip(rep, P.REP_COLORS, xs, jumps_list):
        cuts = [int(np.searchsorted(zp, j['z'])) for j in jumps]
        for ax, yv in ((ax_b, c0 * x), (ax_c, q(x, zp))):
            for m, (a, e) in enumerate(zip([0] + cuts, cuts + [zp.size])):
                ax.plot(zp[a:e], yv[a:e], color=col, lw=1.3, label=f'$r={rv:g}$' if m == 0 else None)
        for j in jumps:
            ax_b.plot([j['z']] * 2, [c0 * j['x_left'], c0 * j['x_right']], color=col, lw=F2.STYLE['lw_vline'], ls=':')
            ax_c.plot([j['z']] * 2, [q(j['x_left'], j['z']), q(j['x_right'], j['z'])], color=col,
                      lw=F2.STYLE['lw_vline'], ls=':')
    for ax, ylabel in ((ax_b, r'$c_c^*$'), (ax_c, r'$q_c^*$')):
        ax.set_xlim(z_star, 1)
        ax.axvline(z_sw, color=P.GRAY, ls='--', lw=F2.STYLE['lw_vline'])
        ax.set_ylabel(ylabel)
    ax_b.tick_params(labelbottom=False)
    ax_c.set_xlabel(r'$S/S_c$ (time $\rightarrow$)')
    ax_b.set_ylim(*ylim_b)
    ax_c.set_ylim(*ylim_c)
    ax_b.axhline(c0, color=P.BLACK, lw=F2.STYLE['lw_vline'], ls='-.', alpha=F2.STYLE['ref_alpha'], zorder=0)
    ax_b.text(z_star - .05, c0 + c0_dy, r'$c_0$', fontsize=F2.STYLE['note'], ha='right', va='bottom' if c0_dy > 0 else 'top')
    ax_c.axhline(q0, color=P.BLACK, lw=F2.STYLE['lw_vline'], ls='-.', alpha=F2.STYLE['ref_alpha'])
    ax_c.text(z_star - .05, q0 + q0_dy, r'$q_0$', fontsize=F2.STYLE['note'], ha='right', va='bottom' if q0_dy > 0 else 'top')
    F2.frame_legend(ax_c.legend(loc='upper left', ncol=3, handlelength=1.5, columnspacing=.9))   # 上方留白放图例，不压曲线


def fig5():
    data, arrays, render = P.load_phase()
    q0 = json.loads((P.JX / 'input_manifest.json').read_text(encoding='utf-8'))['cases']['baseline']['parameters']['q0']
    c = data['cases']['base']
    with plt.rc_context(F2.RC):
        fig, ax_a, cax, ax_b, ax_c = phase_layout()
        pc, chk = P.phase_panel(ax_a, data, arrays, 'base',
                                [(rv, col, (0, (3, 1.6))) for rv, col in zip(P.REP, P.REP_COLORS)])
        P.colorbar(fig, pc, cax)
        zp = arrays['profile_z']
        xs = [arrays[f'profile_{k}_x'] for k in range(len(P.REP))]
        jumps = [next(p['jumps'] for p in render['profile_jumps'] if p['r'] == rv) for rv in P.REP]
        c0 = json.loads((P.JX / 'input_manifest.json').read_text(encoding='utf-8'))['cases']['baseline']['parameters']['c0']
        profiles_panels(ax_b, ax_c, zp, xs, jumps, P.REP, q0, c0, c['z_star'], c['z_sw'], (2.5, 10.4), (-.02, 1.2),
                        .02, -.15)
        finish_phase(fig, ax_a, cax, ax_b, ax_c)
        out = save(fig, 'Main6')
    return dict(checks=chk, output=out)


def fig7():
    import plot_new4ap_fig8 as A
    import params as PR
    inputs = A.check_inputs()
    w3 = json.loads((A.W3 / 'xian_theta001.json').read_text(encoding='utf-8'))
    case = w3['phase']['case']
    X = PR.CASES['xian']
    with np.load(A.W3 / 'xian_phase.npz') as d:
        arrays = {k: d[k] for k in d.files}
    zp, xs, jumps = A.profiles(case, X.q0)
    with np.load(A.NPZ_OUT) as d:          # 与 NEW-4ap 入稿时存下的剖面逐点相同
        assert np.array_equal(d['profile_z'], zp)
        for k, x in enumerate(xs):
            assert np.array_equal(d[f'profile_{k}_x'], x)
    with plt.rc_context(F2.RC):
        fig, ax_a, cax, ax_b, ax_c = phase_layout()
        pc, chk = P.phase_panel(ax_a, dict(cases=dict(xian=case)), arrays, 'xian',
                                [(rv, col, (0, (3, 1.6))) for rv, col in zip(A.REP, P.REP_COLORS)])
        P.colorbar(fig, pc, cax)
        profiles_panels(ax_b, ax_c, zp, xs, jumps, A.REP, X.q0, X.c0, case['z_star'], case['z_sw'],
                        (.2 * X.c0, 1.04 * X.c0), (X.q0 - .09, 1.15), -.008, -.15 * X.c0 / 10)
        ax_b.set_yticks([4, 6, 8, 10, 12])
        finish_phase(fig, ax_a, cax, ax_b, ax_c)
        out = save(fig, 'Main8')
    return dict(inputs=inputs, checks=chk, output=out)


# ---------------------------------------------------------------- 图 8（西安全过程）
def fig8():
    import plot_new4w_figures as W
    captured = {}

    def hook(fig, name):
        assert name == 'xian_strategy_process'
        axes = fig.axes
        fig.set_size_inches(TW, 150 * MM)
        gs = axes[0].get_subplotspec().get_gridspec()
        gs.update(left=.085, right=.985, bottom=.065, top=.965, wspace=.26, hspace=.42)
        leg = axes[0].get_legend()
        handles, labels = leg.legend_handles, [t.get_text() for t in leg.get_texts()]
        leg.remove()
        # 图例放在 (a) 右上角：阈值线以上、t > 120 d 一段没有曲线；(a) 纵轴上端放宽到 2e7 留出图例位置
        axes[0].set_ylim(axes[0].get_ylim()[0], 2e7)
        axes[1].set_yticks([4, 6, 8, 10, 12])
        F2.frame_legend(axes[0].legend(handles, labels, loc='upper right', ncol=3, frameon=True,
                                       borderaxespad=.4, columnspacing=1.2, handlelength=2.2))
        for ax, tag in zip(axes, 'abcde'):
            ax.set_title(f'({tag})')
        for ax in axes[3:]:
            ax.set_xlabel(r'$t$ (days)')
        for t in axes[2].texts:            # (c) 中 t1、t2 标注移到上方，避开启动后的曲线
            if t.get_text() in (r'$t_1$', r'$t_2$'):
                t.set_y(.86)
        captured['output'] = save(fig, 'xian_strategy_process')
        return captured['output']['sha256']

    W.save = hook
    w3 = json.loads((W.W3 / 'xian_theta001.json').read_text(encoding='utf-8'))
    inputs = {p.relative_to(ROOT).as_posix(): dict(sha256=sha(p), content_sha256=text_sha(p)) for p in W.INPUTS}
    # 按最近一次登记校验：xian_theta001.json 在 W4 写图后又补过字段，以 NEW-4ap 收据为准，其余以 W4 收据为准
    reg = json.loads((W.W3 / 'figures.json').read_text(encoding='utf-8'))['inputs']
    reg.update(json.loads((RESULTS / 'new4ap_fig8.json').read_text(encoding='utf-8'))['inputs'])
    for k, v in inputs.items():
        assert v['sha256'] == reg[k]['sha256'] or v['content_sha256'] == reg[k]['content_sha256'], f'输入身份不符：{k}'
    chk = W.strategy_process(w3)
    return dict(inputs=inputs, checks=chk, output=captured['output'])


def polish(fig):
    """原入口中写死的刻度长度、线宽统一为本轮取值（不改刻度位置与文字）。"""
    for ax in fig.axes:
        ax.tick_params(which='major', length=3.5, width=F2.STYLE['lw_axes'], labelsize=F2.STYLE['tick'], pad=3.0)
        ax.tick_params(which='minor', length=2.0, width=.45)
        for sp in ax.spines.values():
            sp.set_linewidth(F2.STYLE['lw_axes'])
        if ax.get_legend() is not None:
            for t in ax.get_legend().get_texts():
                t.set_fontsize(F2.STYLE['legend'])
            ax.get_legend().get_frame().set_linewidth(F2.STYLE['lw_axes'])
        ax.xaxis.label.set_size(F2.STYLE['label'])
        ax.yaxis.label.set_size(F2.STYLE['label'])
        ax.title.set_size(F2.STYLE['title'])


def relabel(fig, old, new):
    hits = [t for t in fig.findobj(matplotlib.text.Text) if t.get_text() == old]
    assert hits, f'图中没有 {old}'
    for t in hits:
        t.set_text(new)
    return len(hits)


def capture(module, expected, post):
    """把原入口的 save 换成本轮保存：post(fig) 在保存前调整版面。"""
    box = {}
    original = module.save

    def hook(fig, name, *args, **kw):
        assert name == expected, name
        post(fig)
        box['output'] = save(fig, expected)
        if args:
            box['source_checks_keys'] = sorted(args[0]) if isinstance(args[0], dict) else None
        return box['output']['sha256']
    module.save = hook
    return box, lambda: setattr(module, 'save', original)


# ---------------------------------------------------------------- 图 1(b)
def fig1():
    import shutil
    import subprocess
    import plot_fig1_combined as G
    TWp = F2.TEXT_WIDTH_PT
    w_left, w_right = .50 * TWp, .48 * TWp
    height = w_left / G.FIG1_ASPECT
    pad_b, pad_t = 27.0, 2.0
    h_right = height + pad_b + pad_t
    build = ROOT / 'paper/tmp/new4bj/fig1'
    build.mkdir(parents=True, exist_ok=True)
    S = F2.STYLE
    with plt.rc_context(F2.RC):
        plt.rcParams.update({'xtick.top': False, 'ytick.right': False})
        fig = plt.figure(figsize=(w_right / 72, h_right / 72))
        left, right = 20 / w_right, 1 - 3 / w_right
        bottom, top = pad_b / h_right, 1 - pad_t / h_right
        ax = fig.add_axes([left, bottom, right - left, top - bottom])
        blue, black, red = F2.BLUE, F2.BLACK, F2.RED
        SC, S_STAR, S0, ETA = G.SC, G.S_STAR, G.S0, G.ETA
        pre = lambda s: G.orbit(s, S_STAR, ETA)
        post = lambda s: G.orbit(s, SC, ETA)
        s_dash = np.linspace(S_STAR, 0.02, 800)
        i_dash = pre(s_dash)
        ax.plot(s_dash[i_dash >= 0], i_dash[i_dash >= 0], color=black, ls='-.', lw=S['lw_ref'], zorder=2)
        ax.axhline(ETA, color=red, ls='--', lw=S['lw_ref'], alpha=S['ref_alpha'], zorder=1)
        for s in (S_STAR, SC):
            ax.axvline(s, color=black, ls=':', lw=S['lw_vline'], alpha=S['ref_alpha'], zorder=1)
        s_pre, s_post = np.linspace(S0, S_STAR, 200), np.linspace(SC, 0.02, 600)
        i_post = post(s_post)
        kw = dict(color=blue, lw=S['lw_main'], solid_capstyle='round', zorder=4)
        ax.plot(s_pre, pre(s_pre), **kw)
        ax.plot([S_STAR, SC], [ETA, ETA], **kw)
        ax.plot(s_post[i_post >= 0], i_post[i_post >= 0], **kw)
        ax.plot([S0, S_STAR, SC], [pre(S0), ETA, ETA], 'o', ms=3.6, color=blue, mec='white', mew=.5, zorder=7)
        from matplotlib.patches import FancyArrowPatch
        for a, b, f in ((2.56, 2.40, pre), (1.68, 1.52, lambda s: ETA + 0 * s), (.76, .66, post)):
            ax.add_patch(FancyArrowPatch((a, f(a)), (b, f(b)), arrowstyle='-|>,head_length=0.7,head_width=0.35',
                                         mutation_scale=9, color=blue, lw=.6, zorder=6))
        x_right, ytop = S0 + .16, 1.0
        note = S['note']
        for x, txt in (((x_right + S_STAR) / 2, 'Baseline\ncontrol'), ((S_STAR + SC) / 2, 'Threshold-\ncontrol phase'),
                       (SC / 2, 'Baseline\ncontrol')):
            ax.text(x, ytop - .03, txt, ha='center', va='top', fontsize=note, linespacing=1.05)
        ax.text((S_STAR + SC) / 2, ETA - .04, r'$R_e=1$', ha='center', va='top', fontsize=note, color=blue)
        tr = matplotlib.transforms.blended_transform_factory(ax.transData, ax.transAxes)
        for s, lab in ((S_STAR, r'$t_1$'), (SC, r'$t_2$')):
            ax.text(s + .03, .04, lab, transform=tr, ha='left', va='bottom', fontsize=note)
        ax.set_xlim(0, x_right)
        ax.set_ylim(0, ytop)
        ax.set_xticks([S0, S_STAR, SC], [r'$S_0$', r'$S^*$', r'$S_c$'])
        ax.set_yticks([ETA], [r'$\eta$'])
        ax.set_xlabel(r'$S$')
        ax.set_ylabel(r'$I$', rotation=0, labelpad=3, va='center')
        panel = build / 'fig1b_panel.pdf'
        sizes = text_sizes(fig)
        fig.savefig(panel, metadata={'CreationDate': None, 'ModDate': None})
        center = (left + right) / 2
        plt.close(fig)
    fig1_sha = sha(G.FIG1)
    tex = r"""\documentclass[border=0.5pt]{standalone}
\usepackage{fontspec}\setmainfont{Times New Roman}
\usepackage{graphicx,tikz}
\begin{document}
\fontsize{10}{12}\selectfont
\begin{tikzpicture}[inner sep=0pt]
\node[anchor=south west] at (0,%(yl).3fpt) {\includegraphics[width=%(wl).3fpt,trim=%(trim)s,clip]{%(fig1)s}};
\node[anchor=south west] at (%(xr).3fpt,0) {\includegraphics[width=%(wr).3fpt]{fig1b_panel.pdf}};
\node[anchor=base] at (%(xa).3fpt,%(yt).3fpt) {(a)};
\node[anchor=base] at (%(xb).3fpt,%(yt).3fpt) {(b)};
\end{tikzpicture}
\end{document}
""" % dict(wl=w_left, wr=w_right, xr=TWp - w_right, fig1=G.FIG1.as_posix(), xa=w_left / 2,
           xb=TWp - w_right + center * w_right, yl=pad_b, yt=h_right + 3.0,
           trim=' '.join(f'{v}bp' for v in G.FIG1_TRIM))
    (build / 'fig1.tex').write_text(tex, encoding='utf-8', newline='\n')
    subprocess.run(['xelatex', '-interaction=nonstopmode', '-halt-on-error', 'fig1.tex'], cwd=build, check=True,
                   stdout=subprocess.DEVNULL)
    FIG.mkdir(parents=True, exist_ok=True)
    out = FIG / 'Fig1_combined.pdf'
    shutil.copyfile(build / 'fig1.pdf', out)
    subprocess.run(['pdftoppm', '-r', '220', '-png', '-singlefile', str(out), str(PREVIEW / 'Fig1_combined')], check=True)
    assert sha(G.FIG1) == fig1_sha
    listing = subprocess.run(['pdffonts', str(out)], check=True, capture_output=True, text=True).stdout
    fonts = sorted({ln.split()[0] for ln in listing.splitlines()[2:] if ln.strip()})
    return dict(inputs={'paper/figures/Fig1.pdf': fig1_sha}, schematic=dict(S_c=G.SC, S_star=G.S_STAR, S0=G.S0, eta=G.ETA),
                output=dict(pdf=out.relative_to(ROOT).as_posix(), sha256=sha(out), fonts=fonts,
                            panel_b_text_sizes_pt=sizes, note='(a) 为 Fig1.pdf 原样裁边引用，文字不在本轮范围'))


# ---------------------------------------------------------------- 图 3、图 4、图 6
def fig3():
    import plot_new4r_tradeoff as R
    old = json.loads((RESULTS / 'new4r_tradeoff.json').read_text(encoding='utf-8'))
    inputs = {f'{R.SRC.relative_to(ROOT).as_posix()}/{n}': sha(R.SRC / n) for n in R.INPUTS}
    assert inputs == old['inputs_sha256']
    with plt.rc_context(F2.RC):
        fig, checks = R.threshold_tradeoff()
        assert json.loads(json.dumps(checks)) == old['checks']
        fig.set_size_inches(TW, 66 * MM)
        fig.subplots_adjust(left=.075, right=.985, bottom=.16, top=.91, wspace=.24)
        for ax in fig.axes:
            for ln in ax.lines:
                if ln.get_marker() not in (None, 'None', ''):
                    ln.set_markersize(5.0)
                    ln.set_markeredgewidth(.5)
        leg = fig.axes[1].get_legend()
        for h in leg.legend_handles:
            h.set_markersize(5.0)
        polish(fig)
        out = save(fig, 'threshold_tradeoff')
    return dict(inputs=inputs, checks_equal_new4r=True, output=out)


def fig4():
    import plot_new4s_figures as S4
    old = json.loads((RESULTS / 'new4at_fig4.json').read_text(encoding='utf-8'))
    inputs = {f'{S4.JX.relative_to(ROOT).as_posix()}/{n}': S4.sha(S4.JX / n) for n in S4.INPUTS}
    assert inputs == old['inputs_sha256']
    S4.LAWS.pop('alpha_0.5', None)
    with plt.rc_context(F2.RC):
        fig, checks = S4.joint_compare()
        assert json.loads(json.dumps(checks)) == old['checks']
        fig.set_size_inches(TW, 112 * MM)
        fig.subplots_adjust(left=.08, right=.985, bottom=.08, top=.95, wspace=.24, hspace=.36)
        polish(fig)
        for ax in fig.axes:
            for t in ax.texts:
                t.set_fontsize(F2.STYLE['note'])
            if ax.get_xlabel() == r'$t$':
                ax.set_xlabel(r'$t$ (days)')
        out = save(fig, 'joint_compare_baseline')
    return dict(inputs=inputs, checks_equal_new4at=True, output=out)


def fig6():
    old = json.loads((RESULTS / 'new4p_figures.json').read_text(encoding='utf-8'))['checks']['xian_observed_fit']
    with plt.rc_context(F2.RC):
        fig, checks = P.observed_fit()
        assert json.loads(json.dumps(checks)) == old
        fig.set_size_inches(TW, 64 * MM)
        fig.subplots_adjust(left=.075, right=.985, bottom=.17, top=.91, wspace=.2)
        for ax in fig.axes:
            for c in ax.collections:
                c.set_sizes([14])
                c.set_linewidth(.6)
        leg = fig.axes[1].get_legend()
        handles = [Line2D([], [], ls='none', marker='o', ms=4, mfc='none', mec=P.BLACK, mew=.6, label='Observed data'),
                   Line2D([], [], color=P.GREEN, lw=F2.STYLE['lw_main'], label='Model (fitted $I_0$, TDINN control)')]
        leg.remove()
        # (b) 纵轴上端放宽到 170，图例落在观测峰值之上，不压数据（刻度位置不变）
        fig.axes[1].set_ylim(fig.axes[1].get_ylim()[0], 170)
        F2.frame_legend(fig.axes[1].legend(handles=handles, loc='upper right'))
        polish(fig)
        out = save(fig, 'xian_observed_fit')
    return dict(checks_equal_new4p=True, output=out)


# ---------------------------------------------------------------- 补充图
def s12(number, name, by_eta):
    import preview_style_curves as SC

    def post(fig):
        relabel(fig, r'$q_{\max}$', r'$q_1$')       # NEW-4al 的记号
        fig.set_size_inches(TW, 112 * MM)
        fig.subplots_adjust(left=.075, right=.985, bottom=.095, top=.95, wspace=.36, hspace=.42)
        polish(fig)
    box, restore = capture(SC, number, post)
    try:
        with plt.rc_context(F2.RC):
            SC.metric_summaries(name, number, by_eta)
    finally:
        restore()
    return dict(source='preview_style_curves.metric_summaries（原 MATLAB 几何，逐数组核对）', output=box['output'])


def s3():
    import preview_style_curves as SC

    def post(fig):
        fig.set_size_inches(TW, 74 * MM)
        fig.subplots_adjust(left=.075, right=.985, bottom=.15, top=.92, wspace=.22)
        for ax in fig.axes:
            for ln in ax.lines:
                if ln.get_marker() in ('^', 'o'):
                    ln.set_markersize(ln.get_markersize() * 1.3)
                elif ln.get_marker() == '|':
                    ln.set_markersize(8)
            ax.set_xlabel(r'$t$ (days)')
        polish(fig)
    box, restore = capture(SC, 'S3', post)
    try:
        with plt.rc_context(F2.RC):
            SC.quarantine_trajectories()
    finally:
        restore()
    return dict(source='preview_style_curves.quarantine_trajectories', output=box['output'])


def s4():
    import preview_style_heatmaps as H
    orig_grid = H.four_panel_grid

    def grid(height_mm, grouped=False):
        fig, axes, cbaxes = orig_grid(height_mm, grouped)
        fig.set_size_inches(TW, 128 * MM)
        return fig, axes, cbaxes

    def post(fig):
        gs = fig.axes[0].get_subplotspec().get_gridspec().get_topmost_subplotspec().get_gridspec()
        gs.update(left=.075, right=.93, bottom=.08, top=.95, wspace=.42, hspace=.3)
        polish(fig)
        for ax in fig.axes:
            for t in ax.texts:
                t.set_fontsize(F2.STYLE['note'])
            ax.title.set_size(F2.STYLE['label'])
        H.tighten_colorbars(fig, list(zip(fig.axes[0::2], fig.axes[1::2])))
    orig_label = H.label_longest_contours

    def label(ax, contours, x_span, y_span, fmt='%g'):
        """(c) 中 180 与 120 的数字在字号放大后相叠：180 改标在该等值线上更靠上的一点，其余同原函数。"""
        if 180 not in list(contours.levels):
            return orig_label(ax, contours, x_span, y_span, fmt)
        k = list(contours.levels).index(180)
        segs = [s for s in contours.allsegs[k] if len(s) >= 2]
        longest = max(segs, key=lambda s: np.hypot(np.diff(s[:, 0]) / x_span, np.diff(s[:, 1]) / y_span).sum())
        pick = longest[np.argmin(np.abs(longest[:, 1] - 9.0))]
        orig_label(ax, contours, x_span, y_span, fmt)
        for t in list(ax.texts):
            if t.get_text() == '180':
                t.set_position((max(pick[0], .2 + .02 * x_span), 9.0))
    H.four_panel_grid = grid
    H.label_longest_contours = label
    box, restore = capture(H, 'S4', post)
    try:
        H.preview_s4()
    finally:
        restore()
        H.four_panel_grid = orig_grid
        H.label_longest_contours = orig_label
    return dict(source='preview_style_heatmaps.preview_s4（已登记缓存，不重算边界）', output=box['output'])


def s5():
    import preview_style_heatmaps as H

    def post(fig):
        relabel(fig, r'$r_{\rm cont}$', r'$r_*$')     # NEW-4bi 的记号
        fig.set_size_inches(TW, 88 * MM)
        ax_a, ax_b, cax = fig.axes[:3]
        # 版面直接给定：两幅面板等宽，色柱紧贴 (b)，间隙比例同 tighten_colorbars；图例移到图下方，不压边界与标记
        left, right, bottom, top, gap_ab, cw = .075, .945, .27, .93, .075, .018
        w = (right - left - gap_ab - cw - .03 * .5) / 2
        ax_a.set_position([left, bottom, w, top - bottom])
        ax_b.set_position([left + w + gap_ab, bottom, w, top - bottom])
        cg = w * .06 * (1 + .045) / 2
        cax.set_position([left + 2 * w + gap_ab + cg, bottom, cw, top - bottom])
        leg = ax_b.get_legend()
        handles, labels = leg.legend_handles, [t.get_text() for t in leg.get_texts()]
        leg.remove()
        for h in handles:
            if hasattr(h, 'set_markersize') and h.get_marker() not in (None, 'None', ''):
                h.set_markersize(5)
        F2.frame_legend(fig.legend(handles, labels, loc='lower center', ncol=3, bbox_to_anchor=(.5, .005),
                                   handlelength=1.8))
        s_increasing(ax_a, ax_b)
        polish(fig)
        for ax in fig.axes:
            for t in ax.texts:
                t.set_fontsize(F2.STYLE['note'])
    box, restore = capture(H, 'S6', post)
    try:
        H.preview_s6()
    finally:
        restore()
    return dict(source='preview_style_heatmaps.preview_s6（已登记缓存，不分类、不求解）', output=box['output'])


FIGURES = dict(Fig1_combined=fig1, Fig2=fig2, threshold_tradeoff=fig3, joint_compare_baseline=fig4, Main6=fig5,
               xian_observed_fit=fig6, Main8=fig7, xian_strategy_process=fig8,
               S1=lambda: s12('S1', 'c0_sensitivity_selected_eta', False),
               S2=lambda: s12('S2', 'eta_sensitivity_selected_c0', True), S3=s3, S4=s4, S6=s5)


def main():
    apply_style()
    names = sys.argv[1:] or list(FIGURES)
    path = RESULTS / 'new4bj_figures.json'
    old = json.loads(path.read_text(encoding='utf-8')).get('figures', {}) if path.exists() else {}
    for n in names:
        old[n] = FIGURES[n]()
        print(n, json.dumps(old[n]['output'], ensure_ascii=False)[:400])
    dump('new4bj_figures.json', dict(script='nr_audit/plot_new4bj_figures.py', authorization=AUTH,
                                     style=STYLE_FINAL, rc=RC_FINAL, figures=old))


if __name__ == '__main__':
    main()
