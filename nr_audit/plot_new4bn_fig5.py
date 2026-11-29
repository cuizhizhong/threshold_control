"""NEW-4bn：正文图 5（fig:joint:phase）改 (a) 的纵轴刻度、去掉水平权重线，(b)(c) 纵轴补 (S)、星号改用数学星号。

数据、相图缓存与版面同 plot_new4bj_figures.fig5（只读，缓存按收据核对 SHA-256），只改画法：
(a) 刻度改为 1、2、4、8、16（仍为对数轴），不画各权重的水平虚线，先定坐标轴再标等高线（数字旁的缺口按对数轴留）；
(b)(c) 纵轴写成 c_c^*(S)、q_c^*(S)，星号用数学星号。不求解模型，不重算相图。

运行（仓库根目录）：python -X utf8 nr_audit/plot_new4bn_fig5.py
输出 paper/figures/new4bn/Main6.pdf、paper/tmp/new4bn/*.png（预览，不入库）与 nr_audit/results/new4bn_fig5.json。
原图 paper/figures/new4bj/Main6.pdf 与收据只读保留。
"""
import json

import plot_new4bj_figures as B
from audit_common import ROOT, RESULTS, dump

P, F2, plt = B.P, B.F2, B.plt
OLD_FIG = ROOT / 'paper/figures/new4bj/Main6.pdf'
INPUTS = [RESULTS / n for n in ('new4d_figure7.json', 'new4d_figure7.npz', 'new4d_figure7_render.json')]
INPUTS.append(P.JX / 'input_manifest.json')
TICKS = [1, 2, 4, 8, 16]
AUTH = '作者 2026-11-24 要求：图 5(a) 改纵轴刻度、去掉水平权重线，(b)(c) 纵轴补 (S)、星号改用数学星号（paper/revision_notes/NEW_4bn_fig5.md）'


def draw():
    data, arrays, render = P.load_phase()
    par = json.loads((P.JX / 'input_manifest.json').read_text(encoding='utf-8'))['cases']['baseline']['parameters']
    c = data['cases']['base']
    fig, ax_a, cax, ax_b, ax_c = B.phase_layout()
    ax_a.set(yscale='log', xlim=(1, c['z_star']), ylim=(.92, 20))
    ax_a.autoscale(False)
    pc, chk = P.phase_panel(ax_a, data, arrays, 'base', [])
    P.colorbar(fig, pc, cax)
    xs = [arrays[f'profile_{k}_x'] for k in range(len(P.REP))]
    jumps = [next(p['jumps'] for p in render['profile_jumps'] if p['r'] == rv) for rv in P.REP]
    B.profiles_panels(ax_b, ax_c, arrays['profile_z'], xs, jumps, P.REP, par['q0'], par['c0'], c['z_star'], c['z_sw'],
                      (2.5, 10.4), (-.02, 1.2), .02, -.15)
    B.finish_phase(fig, ax_a, cax, ax_b, ax_c)
    ax_a.set_yticks(TICKS, [str(t) for t in TICKS])
    ax_a.minorticks_off()
    ax_b.set_ylabel(r'$c_c^{\ast}(S)$')
    ax_c.set_ylabel(r'$q_c^{\ast}(S)$')
    return fig, chk


def main():
    B.apply_style()
    B.FIG, B.PREVIEW = ROOT / 'paper/figures/new4bn', ROOT / 'paper/tmp/new4bn'
    old = json.loads((RESULTS / 'new4bj_figures.json').read_text(encoding='utf-8'))['figures']['Main6']
    with plt.rc_context(F2.RC):
        fig, chk = draw()
        assert json.loads(json.dumps(chk)) == old['checks']          # 数据与边界同 NEW-4bj 的图 5
        out = B.save(fig, 'Main6')
    dump('new4bn_fig5.json', dict(
        script='nr_audit/plot_new4bn_fig5.py', authorization=AUTH, reuses='plot_new4bj_figures.fig5 的数据、版面与样式',
        inputs_sha256={p.relative_to(ROOT).as_posix(): P.sha(p) for p in INPUTS},
        superseded=dict(path=OLD_FIG.relative_to(ROOT).as_posix(), sha256=P.sha(OLD_FIG)),
        output=out, checks_equal_new4bj=True,
        changes=['(a) 刻度 1、2、4、8、16', '(a) 不画各权重的水平虚线', '(a) 先定坐标轴再标等高线', '(b)(c) 纵轴写出自变量 S，星号用数学星号'],
        scientific_activity=dict(ode_solves=0, optimization_solves=0, fits=0)))
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
