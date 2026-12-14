"""NEW-4bf（N60）：附录 A、B 措辞一轮，11 处写准与 6 处合并重复；陈述、证明逻辑、标签与数字不变。"""
from conftest import SRC

ROOT = SRC.ROOT
# NEW-4au 追加第 16 节（N49）：第 4、5 章、附录 A.6–A.10 与补充权重结构一节的证明精简
AU16 = '## 16 ' in (ROOT / 'paper/revision_notes/NEW_4au_ch4.md').read_text(encoding='utf-8')
AU16_GONE = {'$f$ 在允许区域上连续。', '得到相应的允许控制，其成本达到上述下界', '长度为正的区间', '两种单控制对应的 $f(S,c)$ 均严格大于该状态上的最小值', '因此两者的最优取值均随 $r$ 不增'}
# NEW-4au 追加第 13 节（N49）：A.6 证明重写，不再用“速度界”
AU13 = '## 13 ' in (ROOT / 'paper/revision_notes/NEW_4au_ch4.md').read_text(encoding='utf-8')
# NEW-4au 追加第 14 节（N49）：A.6 证明压缩
AU14 = '## 14 ' in (ROOT / 'paper/revision_notes/NEW_4au_ch4.md').read_text(encoding='utf-8')
BW = (SRC.HERE / 'results/new4bw_fig2.json').exists()
BW_GONE = {'另外两个偏导数为', '上述积分的闭式表达式见附录'}


def text(rel):
    return (ROOT / rel).read_text(encoding='utf-8')


def test_appendix_terms():
    a = text('paper/appendices/A_proofs_sensitivity.tex')
    if (ROOT / 'paper/revision_notes/NEW_4bm_proofs.md').exists():   # NEW-4bm（N67）：定理 4.1、5.1 的证明移到正文
        a += text('paper/sections/04_joint_control.tex') + text('paper/sections/05_quadratic_cost.tex')
    b = text('paper/appendices/B_control_cost.tex')
    for s in ('$S_q$ 的流入项 $(1-\\beta)cqSI/N$ 与初值均非负', '另外两个偏导数为',
              '上述积分的闭式表达式见附录',
              *(('把零测集映为零测集，从而与它们复合保持可测性与几乎处处相等。', r"$t'(S)=\frac{1}{\dot S(t(S))}$", '由 (ii)，两个方向互逆。',
                 '反之，设 $c_c$ 可测并满足式\\eqref{eq:joint:contact-range}，以式\\eqref{eq:joint:time}定义 $S(t)$') if AU14 else
                ('(i) 的另一方向要用到式', '与它们复合保持可测性和几乎处处相等', '右端满足式\\eqref{eq:proof:Sdot-bounds}',
                 '(i) 的另一方向。设 $c_c$ 可测并满足式\\eqref{eq:joint:contact-range}') if AU13 else
                ('先由速度界建立时间控制与状态反馈函数的对应，再求时间积分公式和退出时的控制极限',
                 '阈值控制期内几乎处处有 $q<1$ 和', '与 $S(t)$ 或 $t(S)$ 复合均保持可测性',
                 '式\\eqref{eq:joint:Sdot}满足 (i) 中的速度界', '反过来，给定满足式\\eqref{eq:joint:contact-range}的可测函数 $c_c$')),
              '$f$ 在允许区域上连续。', '得到相应的允许控制，其成本达到上述下界', '长度为正的区间',
              '两种单控制对应的 $f(S,c)$ 均严格大于该状态上的最小值',
              '再由定理~\\ref{thm:joint:representation}(i)的一一对应，成本最优控制在几乎处处相等的意义下唯一，即得 (i)(ii)。',
              '因此两者的最优取值均随 $r$ 不增', '$p_1$、$p_2$ 均属于两个状态的允许区间'):
        assert s in a or (AU16 and s in AU16_GONE) or (BW and s in BW_GONE), s
    for gone in ('只有流入，流入', '完整表达', '初等表达', '可测对应', '两个方向的复合', '再证 (i) 的反方向',
                 '连续有限', '产生可行时间控制', '正长度区间', '成本密度', '即得逐状态结论', '在两个状态上都允许'):
        assert gone not in a, gone
    # (ii) 不再第二次列出速度界
    assert a.count('c_0(S^*-\\bar S)') == 0 and a.count('\\frac{\\eta c_0}{N}(S^*-\\bar S)') == 1
    assert '仅隔离控制下 $J$ 的积分表达式见式\\eqref{eq:cost:state}。' in b
    assert '下降速度恒为' not in b and r'故 $dt=-\frac{N\,dS}{c_0\eta(S_c-\bar S)}$' in b
