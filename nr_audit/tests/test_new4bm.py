"""NEW-4bm（N67）：附录 A 并成三节，定理 4.1、5.1 的证明移到正文，五次多项式 Phi 入第 5.1 节。"""
import re

import sympy as sp

from conftest import SRC

ROOT = SRC.ROOT


def text(rel):
    return (ROOT / rel).read_text(encoding='utf-8')


def test_structure():
    a = text('paper/appendices/A_proofs_sensitivity.tex')
    assert re.findall(r'\\subsection\{(.*?)\}', a) == ['模型与阈值策略', '仅隔离控制', '成本最优控制']
    expected_labs = ['sec:proof:model-positive', 'sec:proof:threshold-rationale', 'sec:proof:post-dynamics',
                     'sec:proof:start-sensitivity', 'sec:proof:threshold-tradeoff', 'sec:proof:cost-structure',
                     'sec:proof:weight-monotone']
    if not (ROOT / 'nr_audit/results/new4bq_phase_uc.json').exists():
        expected_labs.append('sec:proof:terminal-allocation')
    for lab in expected_labs:
        assert a.count('\\label{' + lab + '}') == 1, lab
    c4, c5 = text('paper/sections/04_joint_control.tex'), text('paper/sections/05_quadratic_cost.tex')
    for t, lab in ((c4, 'thm:joint:representation'), (c5, 'thm:joint:cost-minimum')):
        rest = t[t.index('\\label{' + lab + '}'):]
        assert rest[rest.index('\\end{theorem}') + len('\\end{theorem}'):].lstrip().startswith('\\begin{proof}')
    assert '\\label{eq:joint:stationary}' in c5 and 'eq:joint:stationary' not in a
    assert '正文式\\eqref{eq:joint:stationary}' in text('paper/supplement_sections/S8_numerics.tex')


def test_phi():
    """Phi 是 f_c 的正倍数；两个端点的值是命题 5.3(i)(ii) 证明中的两式。"""
    c, S, Sc, Sb, c0, wc, wq = sp.symbols('c S S_c Sbar c0 w_c w_q', positive=True)
    f = (wc * (1 - c / c0) ** 2 + wq * (1 - c0 * Sc / (c * S)) ** 2) / (c * S - c0 * Sb)
    phi = (wc * c ** 3 / c0 ** 2 * (c - c0) * (c + c0 - 2 * c0 * Sb / S)
           + wq * (c - c0 * Sc / S) * (-c ** 2 + 3 * c0 * Sc / S * c - 2 * c0 ** 2 * Sb * Sc / S ** 2))
    assert sp.simplify(sp.diff(f, c) * c ** 3 * (c * S - c0 * Sb) ** 2 / S - phi) == 0
    assert sp.Poly(sp.expand(phi), c).degree() == 5
    left = phi.subs(c, c0 * Sc / S)
    assert sp.simplify(left + wc * c0 ** 3 * Sc ** 3 / S ** 5 * (S - Sc) * (S + Sc - 2 * Sb)) == 0
    right = phi.subs(c, c0)
    assert sp.simplify(right + wq * c0 ** 3 / S ** 2 * (1 - Sc / S) * (S ** 2 - 3 * Sc * S + 2 * Sc * Sb)) == 0
