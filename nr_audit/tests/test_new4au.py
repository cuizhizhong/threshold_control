"""NEW-4au（N49）：第 4 章再审后，术语统一为“状态反馈函数”，允许区间在第 4.1 节定义，推论 cor:joint:whole-epidemic 前有引导句。"""
import json
import re

from conftest import SRC

ROOT = SRC.ROOT
RES = SRC.HERE / 'results'


def text(rel):
    return (ROOT / rel).read_text(encoding='utf-8')


def current_text():
    scope = json.loads((RES / 'new4at_scope.json').read_text(encoding='utf-8'))
    # NEW-4av（N50）：第 9 章并入第 8 章，09_conclusion.tex 删去
    return ''.join(text(f) for fs in scope['current_inputs'].values() for f in fs
                   if f != 'paper/sections/09_conclusion.tex' or (ROOT / f).exists())


def test_state_feedback_term_unified():
    cur = current_text()
    assert '状态函数' not in cur
    assert re.findall(r'状态反馈(?!函数)', cur) == []
    ch4 = text('paper/sections/04_joint_control.tex')
    assert '称 $c_c$、$q_c$ 为接触率与隔离比例的状态反馈函数' in ch4


def test_admissible_interval_defined_once_in_ch4():
    ch4 = text('paper/sections/04_joint_control.tex')
    ch5 = text('paper/sections/05_quadratic_cost.tex')
    # NEW-4bk 追加第 4 节（N65）：定义处写明是接触率的允许区间
    bk4 = (ROOT / 'paper/revision_notes/NEW_4bk_ch5.md').exists() and '## 4 ' in text('paper/revision_notes/NEW_4bk_ch5.md')
    defn = r'称 $[\frac{c_0S_c}{S},c_0]$ 为状态 $S$ 上' + ('接触率的允许区间，简称允许区间' if bk4 else '的允许区间')
    assert defn in ch4 and defn not in ch5
    # 定义出现在定理 thm:joint:representation 之后、第一次使用之前
    assert ch4.index(r'\end{theorem}') < ch4.index(defn)
    assert '允许区间（第~\\ref{sec:joint:state}~节）' in ch5


def test_start_exit_corollary():
    """追加第 19 节：定理 4.1(iii) 与启动时的间断合成推论 cor:joint:start-exit，紧接定理之后。"""
    ch4 = text('paper/sections/04_joint_control.tex')
    thm = ch4[ch4.index(r'\label{thm:joint:representation}'):ch4.index(r'\end{theorem}')]
    assert thm.count(r'\item') == 2 and '连续' not in thm
    cor = ch4[ch4.index(r'\label{cor:joint:start-exit}'):ch4.index(r'\end{corollaryn}')]
    assert ch4.index(r'\end{theorem}') < ch4.index(r'\label{cor:joint:start-exit}') < ch4.index(r'\label{thm:joint:comparison}')
    assert '至少有一个在 $t_1$ 处间断，二者都在 $t_2$ 处连续' in cor
    assert 'q_1' not in cor                               # 单控制的上界不写进推论
    assert 'thm:joint:representation}(iii)' not in current_text()


def test_ch4_statements_and_corollary_lead():
    ch4 = text('paper/sections/04_joint_control.tex')
    thm = ch4[ch4.index(r'\label{thm:joint:comparison}'):]
    assert thm.startswith(r'\label{thm:joint:comparison}' + '\n设条件\\eqref{eq:model:trigger}成立')
    cor = ch4[ch4.index(r'\label{cor:joint:whole-epidemic}'):]
    # 追加第 22 节：上标只标在控制上
    au22 = '推论 4.4（陈述变化，作者决定）' in text('paper/revision_notes/NEW_4au_ch4.md')
    assert ('$c_c^{(1)}$、$c_c^{(2)}$ 是 $\\mathcal A(\\eta)$ 中控制的状态反馈函数' if au22
            else '$\\mathcal A(\\eta)$ 中两个控制的各量分别记上标 (1)、(2)') in cor
    assert '两个允许控制' not in ch4
    lead = '下面的推论说明这两段对各控制相同，整个疫情的差别就是阈值控制期的差别。'
    assert ch4.index(lead) < ch4.index(r'\label{cor:joint:whole-epidemic}')
    # NEW-4bw：删去第 4.2 节末尾未再提及的凸组合构造句
    if (RES / 'new4bw_fig2.json').exists():
        assert '凸组合' not in ch4
        return
    # 章末凸组合一句写出表达式；追加第 22 节：同时写明是接触率的凸组合；NEW-4bm 第 6 节：补 (S)
    bm6 = (ROOT / 'paper/revision_notes/NEW_4bm_proofs.md').exists() and '## 6 ' in text('paper/revision_notes/NEW_4bm_proofs.md')
    expr = (r'$c_c(S)' if bm6 else r'$c_c') + r'=\alpha c_0+(1-\alpha)\frac{c_0S_c}{S}$'
    assert ('取两种单控制接触率的凸组合 ' + expr if au22 else expr) in ch4
    assert ch4.count('凸组合') == (1 if au22 else 0)
