"""NEW-4bk（N65）：第 5 章再审；陈述重排、逐状态最小点的用词与附录同步；参数与数字不变。"""
import sympy as sp

from conftest import SRC

ROOT = SRC.ROOT


def text(rel):
    return (ROOT / rel).read_text(encoding='utf-8')


def stmt(ch5, label):
    end = '\\end{theorem}' if label.startswith('thm') else '\\end{proposition}'
    i = ch5.index('\\label{' + label + '}')
    return ch5[i:ch5.index(end, i)]


def test_ch5_statements():
    ch5 = text('paper/sections/05_quadratic_cost.tex')
    merged = '## 5 ' in text('paper/revision_notes/NEW_4bm_proofs.md')   # NEW-4bm 追加：定理 5.1 两条合一
    assert stmt(ch5, 'thm:joint:cost-minimum').count('\\item') == (0 if merged else 2)
    cs = stmt(ch5, 'thm:joint:cost-structure')
    assert '成本最优控制唯一' in cs and '几乎处处' not in cs
    gs = stmt(ch5, 'prop:joint:global-structure')
    assert '几乎所有' not in gs and '不退化为两种单控制' in gs
    assert '成本严格小于两种单控制的成本' in ch5
    if not (ROOT / 'nr_audit/results/new4bq_phase_uc.json').exists():
        term = stmt(ch5, 'prop:joint:terminal-allocation')
        assert '\\item' not in term and 'eq:joint:terminal-ratio' in term and 'eq:joint:terminal-interior' not in ch5
    else:
        assert 'prop:joint:terminal-allocation' not in ch5 and 'eq:joint:terminal-ratio' not in ch5
    assert '每个状态上 $f(S,\\cdot)$ 的最小点与 $\\eta$ 无关' in stmt(ch5, 'prop:joint:minimum-threshold')
    wm = stmt(ch5, 'prop:joint:weight-monotone')
    assert wm.count('\\item') == 2 and '设条件\\eqref{eq:model:trigger}成立' in wm
    assert '$J_{\\min}/J[c_0]$' not in wm and '固定 $r$ 时' in wm


def test_term_and_sync():
    files = ('paper/sections/05_quadratic_cost.tex', 'paper/sections/06_numerics.tex',
             'paper/appendices/A_proofs_sensitivity.tex', 'paper/supplement_sections/S8_numerics.tex')
    assert all('逐状态最小化选择' not in text(f) for f in files)
    assert 'prop:joint:weight-monotone}(iii)' not in text('paper/sections/06_numerics.tex')
    a = text('paper/appendices/A_proofs_sensitivity.tex')
    if (ROOT / 'paper/revision_notes/NEW_4bm_proofs.md').exists():   # NEW-4bm（N67）：定理 4.1、5.1 的证明移到正文
        a += text('paper/sections/04_joint_control.tex') + text('paper/sections/05_quadratic_cost.tex')
    assert '下半连续' in a and '\\lim_{r\\to0^{+}}J_{\\min}/w_c=0' not in a and 'terminal-interior' not in a


def test_source_note():
    """随本轮一并提交的第 3 章改动：基准参数只写取自 Zhou 等。"""
    assert '图3的示例' not in text('paper/sections/03_single_control.tex')
    assert '图 3 的示例' not in text('paper/supplement_sections/S2_single_control.tex')


def test_endpoint_derivatives():
    """命题 5.3(i)(ii) 证明中两个端点处的导数表达式。"""
    c, S, Sc, Sb, c0, wc, wq = sp.symbols('c S S_c Sbar c0 w_c w_q', positive=True)
    n = wc * (1 - c / c0) ** 2 + wq * (1 - c0 * Sc / (c * S)) ** 2
    e = sp.diff(n, c) * (c * S - c0 * Sb) - S * n
    left = e.subs(c, c0 * Sc / S)
    assert sp.simplify(left + 2 * wc * (1 - Sc / S) * (Sc - Sb) + S * wc * (1 - Sc / S) ** 2) == 0
    right = e.subs(c, c0)
    assert sp.simplify(right + wq / S * (1 - Sc / S) * (S ** 2 - 3 * Sc * S + 2 * Sc * Sb)) == 0
