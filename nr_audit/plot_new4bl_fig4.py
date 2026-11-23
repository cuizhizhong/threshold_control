"""NEW-4bl（N66）：正文图 4（fig:joint:compare）的 (c) 由 (I+I_q)/eta 换成非隔离感染者人数 I(t)。

沿用 plot_new4s_figures.joint_compare 与 NEW-4bj 的样式、版面和同一组既有轨迹（只读，按 NEW-4at 收据核对 SHA-256），
只清空 (c) 后用同一轨迹的 I 列重画，参照线由 1 改为阈值 eta；(a)(b)(d) 与图例不变。不求解模型。

运行（仓库根目录）：python -X utf8 nr_audit/plot_new4bl_fig4.py
输出 paper/figures/new4bl/joint_compare_baseline.pdf、paper/tmp/new4bl/*.png（预览，不入库）与
nr_audit/results/new4bl_fig4.json。原图 paper/figures/new4bj/joint_compare_baseline.pdf 与收据只读保留。
"""
import json

import pandas as pd
import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt

import plot_new4bj_figures as B
import plot_new4s_figures as S4
import plot_xian_fig2_style as F2
from audit_common import ROOT, RESULTS, dump

OLD_FIG = ROOT / 'paper/figures/new4bj/joint_compare_baseline.pdf'
AUTH = 'AGENTS.md N66（NEW-4bl）：作者 2026-11-23 决定图 4(c) 换成 I(t)'


def draw_infected(ax, tr, comp, eta, tmax):
    ax.clear()
    rec = {}
    for key, st in S4.LAWS.items():
        g = tr[tr.strategy == key].sort_values('t', kind='stable')
        ax.plot(g.t, g.I, color=st['color'], ls=st['ls'], lw=st['lw'])
        on, after = g[g.phase == 'control'], g[g.phase == 'after']
        rec[key] = dict(points=int(len(g)), I_max=float(g.I.max()),
                        max_dev_on_threshold=float((on.I - eta).abs().max()),
                        duration=float(on.t.max() - on.t.min()), duration_table=float(comp.loc[key, 'duration']),
                        max_increase_after_exit=float(after.I.diff().max()))
    ax.axhline(eta, color=F2.RED, lw=F2.STYLE['lw_ref'], ls='--', alpha=F2.STYLE['ref_alpha'], zorder=1)
    ax.text(tmax * .985, eta, r'$\eta$', ha='right', va='bottom', fontsize=F2.STYLE['note'], color=F2.RED)
    ax.set_xlim(0, tmax)
    ax.set_ylim(0, 1.18 * eta)
    ax.set_xlabel(r'$t$')
    ax.set_ylabel(r'$I(t)$')
    ax.set_title('(c)')
    return rec


def main():
    B.apply_style()
    B.FIG, B.PREVIEW = ROOT / 'paper/figures/new4bl', ROOT / 'paper/tmp/new4bl'
    old = json.loads((RESULTS / 'new4at_fig4.json').read_text(encoding='utf-8'))
    inputs = {f'{S4.JX.relative_to(ROOT).as_posix()}/{n}': S4.sha(S4.JX / n) for n in S4.INPUTS}
    assert inputs == old['inputs_sha256']
    S4.LAWS.pop('alpha_0.5', None)
    tr = pd.read_csv(S4.JX / 'trajectories_baseline.csv')
    comp = pd.read_csv(S4.JX / 'compare_baseline.csv').set_index('strategy')
    with plt.rc_context(F2.RC):
        fig, checks = S4.joint_compare()
        assert json.loads(json.dumps(checks)) == old['checks']
        panel = draw_infected(fig.axes[2], tr, comp, checks['eta'], checks['tmax'])
        fig.set_size_inches(B.TW, 112 * B.MM)
        fig.subplots_adjust(left=.08, right=.985, bottom=.08, top=.95, wspace=.24, hspace=.36)
        B.polish(fig)
        for ax in fig.axes:
            for t in ax.texts:
                t.set_fontsize(F2.STYLE['note'])
            if ax.get_xlabel() == r'$t$':
                ax.set_xlabel(r'$t$ (days)')
        out = B.save(fig, 'joint_compare_baseline')
    for k, v in panel.items():                # I 不超过阈值，控制期内停在阈值，退出后不再上升，时长与表 1 的来源一致
        assert v['I_max'] <= checks['eta'] * (1 + 1e-9) and v['max_dev_on_threshold'] < 1e-6, (k, v)
        assert abs(v['duration'] - v['duration_table']) < 1e-6 and v['max_increase_after_exit'] <= 1e-9, (k, v)
    dump('new4bl_fig4.json', dict(
        script='nr_audit/plot_new4bl_fig4.py', authorization=AUTH,
        reuses='plot_new4s_figures.joint_compare；样式与版面同 plot_new4bj_figures.fig4',
        inputs_sha256=inputs, superseded=dict(path=OLD_FIG.relative_to(ROOT).as_posix(), sha256=S4.sha(OLD_FIG)),
        output=out, panel_c=panel, eta=checks['eta'], checks_equal_new4at=True,
        scientific_activity=dict(ode_solves=0, optimization_solves=0, fits=0)))
    print(json.dumps(dict(output=out, panel_c=panel), ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
