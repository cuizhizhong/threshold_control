"""NEW-4bn：正文图 7（fig:xian:joint）改成与图 5 相同的画法（见 plot_new4bn_fig5.py）。

数据、相图缓存、剖面与版面同 plot_new4bj_figures.fig7（只读，按登记校验；剖面与 NEW-4ap 入稿时存下的逐点相同），只改画法：
(a) 刻度 1、2、4、8、16，不画各权重的水平虚线，先定坐标轴再标等高线；(b)(c) 纵轴写成 c_c^*(S)、q_c^*(S)，星号用数学星号。

运行（仓库根目录）：python -X utf8 nr_audit/plot_new4bn_fig7.py
输出 paper/figures/new4bn/Main8.pdf、paper/tmp/new4bn/*.png（预览，不入库）与 nr_audit/results/new4bn_fig7.json。
原图 paper/figures/new4bj/Main8.pdf 与收据只读保留。
"""
import json

import numpy as np

import params as PR
import plot_new4ap_fig8 as A
import plot_new4bj_figures as B
from audit_common import ROOT, RESULTS, dump
from plot_new4bn_fig5 import TICKS

P, F2, plt = B.P, B.F2, B.plt
OLD_FIG = ROOT / 'paper/figures/new4bj/Main8.pdf'
AUTH = '作者 2026-11-24 要求：图 7 改成与图 5 相同的画法（paper/revision_notes/NEW_4bn_fig5.md）'


def draw(case, arrays):
    X = PR.CASES['xian']
    zp, xs, jumps = A.profiles(case, X.q0)
    with np.load(A.NPZ_OUT) as d:
        assert np.array_equal(d['profile_z'], zp)
        assert all(np.array_equal(d[f'profile_{k}_x'], x) for k, x in enumerate(xs))
    fig, ax_a, cax, ax_b, ax_c = B.phase_layout()
    ax_a.set(yscale='log', xlim=(1, case['z_star']), ylim=(.92, 20))
    ax_a.autoscale(False)
    pc, chk = P.phase_panel(ax_a, dict(cases=dict(xian=case)), arrays, 'xian', [])
    P.colorbar(fig, pc, cax)
    B.profiles_panels(ax_b, ax_c, zp, xs, jumps, A.REP, X.q0, X.c0, case['z_star'], case['z_sw'],
                      (.2 * X.c0, 1.04 * X.c0), (X.q0 - .09, 1.15), -.008, -.15 * X.c0 / 10)
    ax_b.set_yticks([4, 6, 8, 10, 12])
    B.finish_phase(fig, ax_a, cax, ax_b, ax_c)
    ax_a.set_yticks(TICKS, [str(t) for t in TICKS])
    ax_a.minorticks_off()
    ax_b.set_ylabel(r'$c_c^{\ast}(S)$')
    ax_c.set_ylabel(r'$q_c^{\ast}(S)$')
    return fig, chk


def main():
    B.apply_style()
    B.FIG, B.PREVIEW = ROOT / 'paper/figures/new4bn', ROOT / 'paper/tmp/new4bn'
    old = json.loads((RESULTS / 'new4bj_figures.json').read_text(encoding='utf-8'))['figures']['Main8']
    inputs = A.check_inputs()
    inputs_sha = {k: v['sha256'] for k, v in inputs.items()}
    inputs_sha[A.NPZ_OUT.relative_to(ROOT).as_posix()] = P.sha(A.NPZ_OUT)
    case = json.loads((A.W3 / 'xian_theta001.json').read_text(encoding='utf-8'))['phase']['case']
    with np.load(A.W3 / 'xian_phase.npz') as d:
        arrays = {k: d[k] for k in d.files}
    with plt.rc_context(F2.RC):
        fig, chk = draw(case, arrays)
        assert json.loads(json.dumps(chk)) == old['checks']          # 数据与边界同 NEW-4bj 的图 7
        out = B.save(fig, 'Main8')
    dump('new4bn_fig7.json', dict(
        script='nr_audit/plot_new4bn_fig7.py', authorization=AUTH, reuses='plot_new4bj_figures.fig7 的数据、版面与样式',
        inputs_sha256=inputs_sha, representative_r=list(A.REP),
        superseded=dict(path=OLD_FIG.relative_to(ROOT).as_posix(), sha256=P.sha(OLD_FIG)),
        output=out, checks_equal_new4bj=True, profiles_equal_new4ap=True,
        changes=['(a) 刻度 1、2、4、8、16', '(a) 不画各权重的水平虚线', '(a) 先定坐标轴再标等高线',
                 '(b)(c) 纵轴写出自变量 S，星号用数学星号'],
        scientific_activity=dict(ode_solves=0, phase_background_solves=0, fits=0,
                                 note='五条剖面按原入口逐状态重求并与 NEW-4ap 存档逐点相同；相图背景只读')))
    print(json.dumps(out, ensure_ascii=False, indent=1), A.REP)


if __name__ == '__main__':
    main()
