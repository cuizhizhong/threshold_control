"""图 6（fig:xian:observed-fit）微调右边距，避免 (b) 右下角 Jan 17 末位数字被右边界裁切。

数据、版面尺寸与样式同 plot_new4bj_figures.fig6（只读），仅将 subplots_adjust 的 right 由 0.985 调为 0.965。
不求解模型，不重新拟合。

运行（仓库根目录）：python -X utf8 nr_audit/plot_new4bo_fig6.py
输出 paper/figures/new4bo/xian_observed_fit.pdf、paper/tmp/new4bo/*.png（预览，不入库）与 nr_audit/results/new4bo_fig6.json。
原图 paper/figures/new4bj/xian_observed_fit.pdf 与收据只读保留。
"""
import json

from matplotlib.lines import Line2D

import plot_new4bj_figures as B
from audit_common import ROOT, RESULTS, dump

P, F2, plt = B.P, B.F2, B.plt
OLD_FIG = ROOT / 'paper/figures/new4bj/xian_observed_fit.pdf'
AUTH = '作者 2026-11-30 要求：修复图 6(b) 右下角 Jan 17 轻微裁切（微调 subplots_adjust right=0.965）'


def main():
    B.apply_style()
    B.FIG, B.PREVIEW = ROOT / 'paper/figures/new4bo', ROOT / 'paper/tmp/new4bo'
    old_p = json.loads((RESULTS / 'new4p_figures.json').read_text(encoding='utf-8'))['checks']['xian_observed_fit']
    with plt.rc_context(F2.RC):
        fig, checks = P.observed_fit()
        assert json.loads(json.dumps(checks)) == old_p
        fig.set_size_inches(B.TW, 64 * B.MM)
        fig.subplots_adjust(left=.075, right=.965, bottom=.17, top=.91, wspace=.2)
        for ax in fig.axes:
            for c in ax.collections:
                c.set_sizes([14])
                c.set_linewidth(.6)
        leg = fig.axes[1].get_legend()
        handles = [Line2D([], [], ls='none', marker='o', ms=4, mfc='none', mec=P.BLACK, mew=.6, label='Observed data'),
                   Line2D([], [], color=P.GREEN, lw=F2.STYLE['lw_main'], label='Model (fitted $I_0$, TDINN control)')]
        leg.remove()
        fig.axes[1].set_ylim(fig.axes[1].get_ylim()[0], 170)
        F2.frame_legend(fig.axes[1].legend(handles=handles, loc='upper right'))
        B.polish(fig)
        out = B.save(fig, 'xian_observed_fit')
    dump('new4bo_fig6.json', dict(
        script='nr_audit/plot_new4bo_fig6.py', authorization=AUTH,
        reuses='plot_new4bj_figures.fig6 的数据、版面与样式',
        superseded=dict(path=OLD_FIG.relative_to(ROOT).as_posix(), sha256=P.sha(OLD_FIG)),
        output=out, checks_equal_new4p=True,
        changes=['subplots_adjust right 由 0.985 调为 0.965，消除 (b) 右下角 Jan 17 右侧轻微裁切'],
        scientific_activity=dict(ode_solves=0, optimization_solves=0, fits=0)))
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
