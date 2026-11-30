"""NEW-4bp：总累计感染记号由 I_{t_{cum}} 统一改为 I_{cum}，复用既有数据与样式重绘 5 幅受影响图件。

涉及图件（原 figures/new4bj/ 文件与收据只读保留）：
- 正文图 3（threshold_tradeoff）：横轴 $I_{t_{\\rm cum}}$ → $I_{\\rm cum}$
- 正文图 8（xian_strategy_process）：(d) 纵轴 $I_{t_{\\rm cum}}(t)$ → $I_{\\rm cum}(t)$
- 补充图 S1（S1）：(f) 纵轴 $I_{t_{\\rm cum}}$ → $I_{\\rm cum}$
- 补充图 S2（S2）：(f) 纵轴 $I_{t_{\\rm cum}}$ → $I_{\\rm cum}$
- 补充图 S4（S4）：(d) 色标标签 $I_{t_{\\rm cum}}$ → $I_{\\rm cum}$

不重算任何模型轨迹、优化、拟合或相图网格。
运行（仓库根目录）：E:/anaconda/envs/thesis/python.exe -X utf8 nr_audit/plot_new4bp_icum.py
"""
import json

import plot_new4bj_figures as B
from audit_common import ROOT, dump

AUTH = '作者 2026-11-30 决定（方案 B + I_cum）：全文只保留总累计感染记号 I_cum，删去未再引用的分项符号并同步重绘 5 幅图件'

LABEL_MAP = {
    'threshold_tradeoff': (r'$I_{t_{\rm cum}}$', r'$I_{\rm cum}$', 2),
    'xian_strategy_process': (r'$I_{t_{\rm cum}}(t)$', r'$I_{\rm cum}(t)$', 1),
    'S1': (r'$I_{t_{\rm cum}}$', r'$I_{\rm cum}$', 1),
    'S2': (r'$I_{t_{\rm cum}}$', r'$I_{\rm cum}$', 1),
    'S4': (r'$I_{t_{\rm cum}}$', r'$I_{\rm cum}$', 1),
}

BUILDERS = {
    'threshold_tradeoff': B.fig3,
    'xian_strategy_process': B.fig8,
    'S1': lambda: B.s12('S1', 'c0_sensitivity_selected_eta', False),
    'S2': lambda: B.s12('S2', 'eta_sensitivity_selected_c0', True),
    'S4': B.s4,
}


def main():
    B.apply_style()
    B.FIG = ROOT / 'paper/figures/new4bp'
    B.PREVIEW = ROOT / 'paper/tmp/new4bp'
    orig_save = B.save
    relabeled = {}

    def wrapped_save(fig, name):
        old_txt, new_txt, expected_hits = LABEL_MAP[name]
        hits = B.relabel(fig, old_txt, new_txt)
        assert hits == expected_hits, f'{name}: expected {expected_hits} hits for {old_txt}, got {hits}'
        relabeled[name] = dict(old=old_txt, new=new_txt, hits=hits)
        return orig_save(fig, name)

    B.save = wrapped_save
    figures = {}
    try:
        for name, fn in BUILDERS.items():
            old_pdf = ROOT / f'paper/figures/new4bj/{name}.pdf'
            res = fn()
            res['superseded'] = dict(path=old_pdf.relative_to(ROOT).as_posix(), sha256=B.sha(old_pdf))
            res['relabeled'] = relabeled[name]
            figures[name] = res
    finally:
        B.save = orig_save

    receipt = dict(
        script='nr_audit/plot_new4bp_icum.py',
        authorization=AUTH,
        reuses='plot_new4bj_figures 的数据缓存、版面与样式',
        figures=figures,
        scientific_activity=dict(ode_solves=0, optimization_solves=0, fits=0),
    )
    dump('new4bp_icum.json', receipt)
    summary = {k: dict(pdf=v['output']['pdf'], sha256=v['output']['sha256'][:12], relabeled=v['relabeled'])
               for k, v in figures.items()}
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
